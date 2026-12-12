#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "cryptography>=42.0",
# ]
# ///
"""Authentic per-platform verifier and resolver for public Golden Breeze releases.

Runtime requirements:
  - Python 3.12+
  - cryptography (Ed25519 signature verification; RFC 8032)

Usage from repository root:
  python tools/showcase_release.py --output PATH

Reads only public GitHub Releases metadata and small verification artifacts from
nikolaykazakovvs-ux/golden-breeze-releases (never downloads large .exe / .dmg
installers, never uses /releases/latest, never forwards tokens off api.github.com).
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import ssl
import sys
import tempfile
from typing import Any, Mapping, Protocol, Sequence, TypeGuard
import urllib.error
from urllib.parse import quote, urljoin, urlsplit
import urllib.request

try:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except ImportError as _import_exc:  # pragma: no cover - surfaced clearly at runtime
    raise SystemExit(
        "Missing required dependency 'cryptography' for Ed25519 verification. "
        "Install with: python -m pip install cryptography"
    ) from _import_exc

DEPENDENCIES: tuple[str, ...] = ("cryptography",)

PUBLIC_REPO = "nikolaykazakovvs-ux/golden-breeze-releases"
EXPECTED_CHANNEL = "stable"
EXPECTED_FLAVOR = "product"
PLATFORM_ORDER: tuple[str, ...] = ("win-x64", "mac-arm64", "mac-x64")
MAC_PLATFORMS: frozenset[str] = frozenset({"mac-arm64", "mac-x64"})

# Open product verification public key(s) (raw 32-byte Ed25519, base64).
# Pinned product key_id: 1a4f9a19b48427c1.
PRODUCT_PUBLIC_KEYS_B64: tuple[str, ...] = (
    "cxNllos61f2SupjkS2rA3cw46otidrkchgMJ5H/hpBM=",
)

SIG_SCHEMA = 2
SIG_ALG = "ed25519"
MAX_SIGNATURES = 8
FIRST_INSTALL_SIG_KIND = "first-install"
FIRST_INSTALL_DOMAIN = "GBFIRST1\n"
MAC_UPDATE_SIG_KIND = "mac-update"
MAC_UPDATE_DOMAIN = "GBMAC1\n"

DEFAULT_PER_PAGE = 20
MAX_PAGINATION_ATTEMPTS = 3
MAX_RELEASE_LIST_BYTES = 4 * 1024 * 1024  # 4 MiB ceiling per API list page
MAX_SMALL_ASSET_BYTES = 64 * 1024  # 64 KiB ceiling per small manifest / checksum / sig
DEFAULT_HTTP_TIMEOUT_SECONDS = 20.0

API_HOST = "api.github.com"
DOWNLOAD_HOST = "github.com"
ALLOWED_REDIRECT_HOSTS: frozenset[str] = frozenset(
    {
        API_HOST,
        DOWNLOAD_HOST,
        "objects.githubusercontent.com",
        "release-assets.githubusercontent.com",
    }
)

_REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_TAG_RE = re.compile(r"^v(?P<version>\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?)$")
_ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
_HEX64_LOWER_RE = re.compile(r"^[0-9a-f]{64}$")
_HEX40_LOWER_RE = re.compile(r"^[0-9a-f]{40}$")
_HEX40_ANY_RE = re.compile(r"^[0-9a-f]{40}$")
_LOWER_TOKEN_RE = re.compile(r"^[a-z]{1,32}$")
_DIGEST_RE = re.compile(r"^sha256:(?P<sha256>[0-9a-f]{64})$")
_PROVENANCE_MARKER_RE = re.compile(r"gb-distribution-provenance:")
_PROVENANCE_V1_RE = re.compile(
    r"<!--\s*gb-distribution-provenance:v1\s+(?P<json>\{.*?\})\s*-->",
    re.DOTALL,
)
_CHECKSUM_LINE_RE = re.compile(
    r"^(?P<sha256>[0-9a-fA-F]{64})(?:  | \*)(?P<name>[^\r\n/\\]+)$"
)
_LINK_NEXT_RE = re.compile(r'<([^>]+)>\s*;\s*rel="next"')


class ShowcaseReleaseError(Exception):
    """Base error for all release verification and resolution failures."""


class NetworkFetchError(ShowcaseReleaseError):
    """Network, transport, timeout, or non-200 HTTP failure."""


class UntrustedOriginError(ShowcaseReleaseError):
    """Missing/invalid provenance, untrusted signing key, wrong channel/flavor, or bad host."""


class ReleaseContradictionError(ShowcaseReleaseError):
    """Internal inconsistency across release metadata, provenance, manifests, or checksums."""


class AssetTamperError(ReleaseContradictionError):
    """Mismatch in file size, SHA-256, SHA-512, or Ed25519 signature indicating substitution."""


class MutableReleaseListError(ShowcaseReleaseError):
    """Paginated release list mutated repeatedly and failed to produce a consistent snapshot."""


@dataclass(frozen=True, slots=True)
class ReleasePage:
    """One page of releases returned by the GitHub Releases list endpoint."""

    releases: list[dict[str, Any]]
    has_next: bool


@dataclass(frozen=True, slots=True)
class VerifiedPlatformRelease:
    """Authenticated release record for a single platform."""

    platform: str
    tag: str
    filename: str
    size: int
    sha256: str
    published_at: str

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "tag": self.tag,
            "filename": self.filename,
            "size": self.size,
            "sha256": self.sha256,
            "published_at": self.published_at,
        }


class ReleaseTransport(Protocol):
    """Read-only transport interface for release metadata pages and small assets."""

    def fetch_releases_page(self, repo: str, *, per_page: int, page: int) -> ReleasePage:
        ...

    def fetch_small_asset(self, url: str, *, max_bytes: int) -> bytes:
        ...


def _is_strict_int(value: Any) -> TypeGuard[int]:
    return isinstance(value, int) and not isinstance(value, bool)


def _decode_base64_exact(value: Any, *, expected_len: int | None, context: str) -> bytes:
    if not isinstance(value, str) or not value:
        raise ReleaseContradictionError(f"{context}: expected non-empty base64 string")
    try:
        raw = base64.b64decode(value, validate=True)
    except Exception as exc:
        raise ReleaseContradictionError(f"{context}: invalid base64 encoding") from exc
    if expected_len is not None and len(raw) != expected_len:
        raise ReleaseContradictionError(
            f"{context}: expected {expected_len} decoded bytes, got {len(raw)}"
        )
    return raw


def key_id_of_public_key_b64(public_key_b64: str) -> str:
    """Compute canonical 16-hex-digit key_id = sha256(raw_32_byte_pubkey)[:16]."""
    raw = _decode_base64_exact(public_key_b64, expected_len=32, context="Ed25519 public key")
    return hashlib.sha256(raw).hexdigest()[:16]


def _loads_strict_json(raw: bytes | str, *, context: str) -> Any:
    if isinstance(raw, bytes):
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ReleaseContradictionError(f"{context}: invalid UTF-8") from exc
    else:
        text = raw

    def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, val in pairs:
            if key in result:
                raise ReleaseContradictionError(f"{context}: duplicate JSON key {key!r}")
            result[key] = val
        return result

    try:
        return json.loads(text, object_pairs_hook=_reject_duplicate_keys)
    except ReleaseContradictionError:
        raise
    except json.JSONDecodeError as exc:
        raise ReleaseContradictionError(f"{context}: invalid JSON ({exc.msg})") from exc


def _parse_iso_utc(timestamp: Any, *, context: str) -> datetime:
    if not isinstance(timestamp, str) or not _ISO_UTC_RE.fullmatch(timestamp):
        raise ReleaseContradictionError(
            f"{context}: expected ISO-8601 UTC timestamp YYYY-MM-DDTHH:MM:SSZ, got {timestamp!r}"
        )
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ReleaseContradictionError(f"{context}: invalid timestamp {timestamp!r}") from exc


def platform_file_kit(platform: str, version: str) -> frozenset[str]:
    """Return the exact allowed file set on a GitHub release for one platform and version."""
    if platform == "win-x64":
        exe = f"GoldenBreeze-FirstInstall-{version}.exe"
        return frozenset(
            {
                exe,
                f"{exe}.sha256",
                "build-manifest.json",
                "first-install.json",
                "first-install.json.sig",
            }
        )
    if platform in MAC_PLATFORMS:
        dmg = f"GoldenBreeze-FirstInstall-{version}-{platform}.dmg"
        return frozenset(
            {
                dmg,
                f"{dmg}.sha256",
                f"build-manifest-{platform}.json",
                f"mac-update-{platform}.json",
                f"mac-update-{platform}.json.sig",
                f"SHA256SUMS-{platform}",
            }
        )
    raise ReleaseContradictionError(f"Unsupported platform {platform!r}")


def platform_installer_name(platform: str, version: str) -> str:
    if platform == "win-x64":
        return f"GoldenBreeze-FirstInstall-{version}.exe"
    if platform in MAC_PLATFORMS:
        return f"GoldenBreeze-FirstInstall-{version}-{platform}.dmg"
    raise ReleaseContradictionError(f"Unsupported platform {platform!r}")


def build_ed25519_signed_message(
    manifest_bytes: bytes,
    *,
    channel: str,
    flavor: str,
    kind: str,
    platform: str | None = None,
) -> bytes:
    """Construct canonical domain-separated message signed by Golden Breeze Ed25519 manifests."""
    if not _LOWER_TOKEN_RE.fullmatch(channel):
        raise ReleaseContradictionError(f"Invalid signature channel token {channel!r}")
    if not _LOWER_TOKEN_RE.fullmatch(flavor):
        raise ReleaseContradictionError(f"Invalid signature flavor token {flavor!r}")

    if kind == FIRST_INSTALL_SIG_KIND:
        if platform is not None:
            raise ReleaseContradictionError("first-install signature must not specify platform")
        header = f"{FIRST_INSTALL_DOMAIN}{channel}\n{flavor}\n"
    elif kind == MAC_UPDATE_SIG_KIND:
        if platform not in MAC_PLATFORMS:
            raise ReleaseContradictionError(f"Invalid mac-update signature platform {platform!r}")
        header = f"{MAC_UPDATE_DOMAIN}{channel}\n{flavor}\n{platform}\n"
    else:
        raise ReleaseContradictionError(f"Unsupported signature kind {kind!r}")

    return header.encode("utf-8") + manifest_bytes


def verify_ed25519_manifest(
    manifest_bytes: bytes,
    sig_bytes: bytes,
    *,
    expected_kind: str,
    expected_channel: str = EXPECTED_CHANNEL,
    expected_flavor: str = EXPECTED_FLAVOR,
    expected_platform: str | None = None,
    trusted_public_keys_b64: Sequence[str] = PRODUCT_PUBLIC_KEYS_B64,
    context: str = "signature",
) -> str:
    """Verify a v2 Ed25519 signature document against trusted product public keys.

    Returns the verified 16-hex-character key_id, or raises UntrustedOriginError /
    AssetTamperError / ReleaseContradictionError.
    """
    if not trusted_public_keys_b64:
        raise UntrustedOriginError(f"{context}: no trusted public keys configured")

    sig_doc = _loads_strict_json(sig_bytes, context=context)
    if not isinstance(sig_doc, dict):
        raise ReleaseContradictionError(f"{context}: signature document must be a JSON object")
    if not _is_strict_int(sig_doc.get("schema")) or sig_doc["schema"] != SIG_SCHEMA:
        raise UntrustedOriginError(
            f"{context}: unsupported signature schema {sig_doc.get('schema')!r}"
        )
    if sig_doc.get("channel") != expected_channel:
        raise UntrustedOriginError(
            f"{context}: channel {sig_doc.get('channel')!r} != {expected_channel!r}"
        )
    if sig_doc.get("flavor") != expected_flavor:
        raise UntrustedOriginError(
            f"{context}: flavor {sig_doc.get('flavor')!r} != {expected_flavor!r}"
        )
    if sig_doc.get("kind") != expected_kind:
        raise UntrustedOriginError(
            f"{context}: kind {sig_doc.get('kind')!r} != {expected_kind!r}"
        )

    if expected_kind == MAC_UPDATE_SIG_KIND:
        if sig_doc.get("platform") != expected_platform:
            raise UntrustedOriginError(
                f"{context}: platform {sig_doc.get('platform')!r} != {expected_platform!r}"
            )
        allowed_keys = {"schema", "kind", "platform", "channel", "flavor", "sigs"}
    else:
        if "platform" in sig_doc:
            raise UntrustedOriginError(f"{context}: unexpected platform field on {expected_kind}")
        allowed_keys = {"schema", "kind", "channel", "flavor", "sigs"}

    extra_keys = set(sig_doc.keys()) - allowed_keys
    if extra_keys:
        raise ReleaseContradictionError(
            f"{context}: unexpected fields in signature document: {sorted(extra_keys)}"
        )

    sigs = sig_doc.get("sigs")
    if not isinstance(sigs, list) or not (1 <= len(sigs) <= MAX_SIGNATURES):
        raise ReleaseContradictionError(
            f"{context}: sigs must be a list of 1..{MAX_SIGNATURES} entries"
        )

    trusted_keys: dict[str, Ed25519PublicKey] = {}
    for pub_b64 in trusted_public_keys_b64:
        raw_pub = _decode_base64_exact(pub_b64, expected_len=32, context=f"{context} trusted key")
        kid = hashlib.sha256(raw_pub).hexdigest()[:16]
        trusted_keys[kid] = Ed25519PublicKey.from_public_bytes(raw_pub)

    message = build_ed25519_signed_message(
        manifest_bytes,
        channel=expected_channel,
        flavor=expected_flavor,
        kind=expected_kind,
        platform=expected_platform,
    )

    saw_trusted_key_id = False
    for idx, entry in enumerate(sigs):
        if not isinstance(entry, dict):
            raise ReleaseContradictionError(f"{context}: sigs[{idx}] must be an object")
        if entry.get("alg") != SIG_ALG:
            continue
        key_id = entry.get("key_id")
        if not isinstance(key_id, str) or not re.fullmatch(r"[0-9a-f]{16}", key_id):
            raise ReleaseContradictionError(f"{context}: sigs[{idx}] has invalid key_id")
        raw_sig = _decode_base64_exact(
            entry.get("sig"),
            expected_len=64,
            context=f"{context} sigs[{idx}].sig",
        )
        pub_key = trusted_keys.get(key_id)
        if pub_key is None:
            continue
        saw_trusted_key_id = True
        try:
            pub_key.verify(raw_sig, message)
            return key_id
        except InvalidSignature:
            continue

    if saw_trusted_key_id:
        raise AssetTamperError(
            f"{context}: Ed25519 signature verification failed for trusted product key"
        )
    raise UntrustedOriginError(
        f"{context}: manifest is not signed by any trusted product verification key"
    )


def _parse_checksum_lines(text: str, *, context: str) -> dict[str, str]:
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ReleaseContradictionError(f"{context}: empty checksum file")
    entries: dict[str, str] = {}
    for idx, line in enumerate(lines, start=1):
        match = _CHECKSUM_LINE_RE.fullmatch(line)
        if not match:
            raise ReleaseContradictionError(f"{context}: malformed checksum line {idx}")
        name = match.group("name")
        sha = match.group("sha256").lower()
        if name in entries:
            raise ReleaseContradictionError(f"{context}: duplicate checksum entry for {name!r}")
        entries[name] = sha
    return entries


class _SafeGitHubRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Restricts redirects to HTTPS GitHub hosts and strips credentials off api.github.com."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        resolved = urljoin(req.full_url, newurl)
        parsed = urlsplit(resolved)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or host not in ALLOWED_REDIRECT_HOSTS:
            raise UntrustedOriginError(
                f"Blocked HTTP redirect to untrusted target {parsed.scheme}://{host}"
            )
        if "/releases/latest" in parsed.path:
            raise ReleaseContradictionError("Forbidden redirect to /releases/latest")

        new_req = super().redirect_request(req, fp, code, msg, headers, resolved)
        if new_req is None:
            return None

        orig_host = (urlsplit(req.full_url).hostname or "").lower()
        if host != orig_host or host != API_HOST:
            for hdr_map in (new_req.headers, new_req.unredirected_hdrs):
                for key in list(hdr_map.keys()):
                    if key.lower() in {"authorization", "cookie", "proxy-authorization"}:
                        del hdr_map[key]
        return new_req


class GitHubPublicTransport:
    """HTTPS-only read-only client for nikolaykazakovvs-ux/golden-breeze-releases."""

    def __init__(
        self,
        *,
        allowed_repo: str = PUBLIC_REPO,
        api_token: str | None = None,
        timeout_seconds: float = DEFAULT_HTTP_TIMEOUT_SECONDS,
        opener: urllib.request.OpenerDirector | None = None,
    ) -> None:
        if not _REPO_SLUG_RE.fullmatch(allowed_repo):
            raise ValueError(f"Invalid repository slug {allowed_repo!r}")
        self._allowed_repo = allowed_repo
        self._api_token = api_token.strip() if isinstance(api_token, str) and api_token.strip() else None
        self._timeout = timeout_seconds
        if opener is not None:
            self._opener = opener
        else:
            ssl_ctx = ssl.create_default_context()
            self._opener = urllib.request.build_opener(
                urllib.request.HTTPSHandler(context=ssl_ctx),
                _SafeGitHubRedirectHandler(),
            )

    @classmethod
    def from_env(
        cls,
        *,
        allowed_repo: str = PUBLIC_REPO,
        timeout_seconds: float = DEFAULT_HTTP_TIMEOUT_SECONDS,
    ) -> GitHubPublicTransport:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
        return cls(
            allowed_repo=allowed_repo,
            api_token=token,
            timeout_seconds=timeout_seconds,
        )

    def _validate_request_url(self, url: str, *, kind: str) -> None:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https":
            raise UntrustedOriginError(f"{kind}: non-HTTPS URL forbidden: {parsed.scheme!r}")
        if "/releases/latest" in parsed.path:
            raise ReleaseContradictionError(f"{kind}: /releases/latest endpoint is forbidden")

        owner, repo_name = self._allowed_repo.split("/", 1)
        if kind == "api":
            expected_path = f"/repos/{owner}/{repo_name}/releases"
            if host != API_HOST or parsed.path != expected_path:
                raise UntrustedOriginError(
                    f"API request outside allowed public repository scope: https://{host}{parsed.path}"
                )
        elif kind == "asset":
            expected_prefix = f"/{owner}/{repo_name}/releases/download/"
            if host != DOWNLOAD_HOST or not parsed.path.startswith(expected_prefix):
                raise UntrustedOriginError(
                    f"Asset URL outside allowed public repository scope: https://{host}{parsed.path}"
                )
        else:
            raise ValueError(f"Unknown URL validation kind {kind!r}")

    def _get_bytes(
        self,
        url: str,
        *,
        kind: str,
        accept: str,
        max_bytes: int,
    ) -> tuple[bytes, Mapping[str, str]]:
        self._validate_request_url(url, kind=kind)
        headers: dict[str, str] = {
            "Accept": accept,
            "User-Agent": "golden-breeze-showcase-release/1.0",
        }
        req = urllib.request.Request(url, headers=headers, method="GET")
        if kind == "api":
            req.add_header("X-GitHub-Api-Version", "2022-11-28")
            # Send token ONLY to api.github.com as an unredirected header; never to third-party hosts.
            if self._api_token is not None:
                req.add_unredirected_header("Authorization", f"Bearer {self._api_token}")

        try:
            with self._opener.open(req, timeout=self._timeout) as resp:
                status = getattr(resp, "status", None) or resp.getcode()
                if status != 200:
                    raise NetworkFetchError(f"HTTP {status} when fetching {kind} URL {url}")
                final_url = resp.geturl()
                if final_url:
                    final_parsed = urlsplit(final_url)
                    final_host = (final_parsed.hostname or "").lower()
                    if final_parsed.scheme != "https" or final_host not in ALLOWED_REDIRECT_HOSTS:
                        raise UntrustedOriginError(
                            f"Response resolved to untrusted host {final_parsed.scheme}://{final_host}"
                        )
                data = resp.read(max_bytes + 1)
                if len(data) > max_bytes:
                    raise ReleaseContradictionError(
                        f"{kind} response exceeded {max_bytes} byte limit for {url}"
                    )
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                return data, resp_headers
        except ShowcaseReleaseError:
            raise
        except urllib.error.HTTPError as exc:
            raise NetworkFetchError(f"HTTP {exc.code} when fetching {url}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            reason = getattr(exc, "reason", exc)
            raise NetworkFetchError(f"Network error when fetching {url}: {reason}") from None

    def fetch_releases_page(self, repo: str, *, per_page: int, page: int) -> ReleasePage:
        if repo != self._allowed_repo:
            raise UntrustedOriginError(
                f"Repository {repo!r} does not match pinned public repository {self._allowed_repo!r}"
            )
        if per_page < 1 or per_page > 100 or page < 1:
            raise ValueError(f"Invalid pagination parameters per_page={per_page}, page={page}")
        url = f"https://{API_HOST}/repos/{repo}/releases?per_page={per_page}&page={page}"
        raw, headers = self._get_bytes(
            url,
            kind="api",
            accept="application/vnd.github+json",
            max_bytes=MAX_RELEASE_LIST_BYTES,
        )
        payload = _loads_strict_json(raw, context=f"releases page {page}")
        if not isinstance(payload, list):
            raise ReleaseContradictionError(f"releases page {page}: expected JSON array")
        for idx, item in enumerate(payload):
            if not isinstance(item, dict):
                raise ReleaseContradictionError(
                    f"releases page {page}: item {idx} is not a JSON object"
                )
        link_header = headers.get("link", "")
        if link_header:
            has_next = bool(_LINK_NEXT_RE.search(link_header))
        else:
            has_next = len(payload) == per_page
        return ReleasePage(releases=payload, has_next=has_next)

    def fetch_small_asset(self, url: str, *, max_bytes: int = MAX_SMALL_ASSET_BYTES) -> bytes:
        if max_bytes > MAX_SMALL_ASSET_BYTES:
            raise ValueError(f"max_bytes {max_bytes} exceeds MAX_SMALL_ASSET_BYTES")
        raw, _ = self._get_bytes(
            url,
            kind="asset",
            accept="application/octet-stream",
            max_bytes=max_bytes,
        )
        return raw


def _page_fingerprint(releases: Sequence[Mapping[str, Any]]) -> tuple[Any, ...]:
    """Build an immutable snapshot fingerprint for mutation detection across pages."""
    snap: list[Any] = []
    for rel in releases:
        assets = rel.get("assets")
        asset_sig: tuple[Any, ...] = ()
        if isinstance(assets, list):
            asset_sig = tuple(
                sorted(
                    (
                        a.get("name"),
                        a.get("size"),
                        a.get("digest"),
                        a.get("state"),
                    )
                    for a in assets
                    if isinstance(a, dict)
                )
            )
        snap.append(
            (
                rel.get("id"),
                rel.get("tag_name"),
                rel.get("draft"),
                rel.get("published_at"),
                rel.get("updated_at"),
                rel.get("body"),
                asset_sig,
            )
        )
    return tuple(snap)


def _extract_provenance(
    body: Any,
    *,
    tag_name: str,
    version: str,
) -> tuple[dict[str, Any], list[str]]:
    """Parse and validate gb-distribution-provenance:v1 from release body.

    Returns (provenance_dict, provenanced_platforms).
    """
    if not isinstance(body, str) or not body.strip():
        raise UntrustedOriginError(f"{tag_name}: missing release body / provenance")

    marker_hits = _PROVENANCE_MARKER_RE.findall(body)
    if len(marker_hits) == 0:
        raise UntrustedOriginError(f"{tag_name}: missing gb-distribution-provenance:v1")
    if len(marker_hits) > 1:
        raise ReleaseContradictionError(
            f"{tag_name}: multiple gb-distribution-provenance markers in release body"
        )

    match = _PROVENANCE_V1_RE.search(body)
    if not match:
        raise UntrustedOriginError(
            f"{tag_name}: malformed or unsupported gb-distribution-provenance block"
        )

    prov = _loads_strict_json(match.group("json"), context=f"{tag_name} provenance")
    if not isinstance(prov, dict):
        raise ReleaseContradictionError(f"{tag_name} provenance: expected JSON object")

    if not _is_strict_int(prov.get("schema")) or prov["schema"] != 1:
        raise UntrustedOriginError(
            f"{tag_name} provenance: unsupported schema {prov.get('schema')!r}"
        )
    if prov.get("tag") != tag_name:
        raise ReleaseContradictionError(
            f"{tag_name} provenance: tag {prov.get('tag')!r} != {tag_name!r}"
        )
    if prov.get("version") != version:
        raise ReleaseContradictionError(
            f"{tag_name} provenance: version {prov.get('version')!r} != {version!r}"
        )
    if prov.get("channel") != EXPECTED_CHANNEL:
        raise UntrustedOriginError(
            f"{tag_name} provenance: channel {prov.get('channel')!r} != {EXPECTED_CHANNEL!r}"
        )
    if prov.get("flavor") != EXPECTED_FLAVOR:
        raise UntrustedOriginError(
            f"{tag_name} provenance: flavor {prov.get('flavor')!r} != {EXPECTED_FLAVOR!r}"
        )

    source_sha = prov.get("source_sha")
    if not isinstance(source_sha, str) or not _HEX40_LOWER_RE.fullmatch(source_sha):
        raise UntrustedOriginError(f"{tag_name} provenance: invalid source_sha {source_sha!r}")

    source_repo = prov.get("source_repo")
    if not isinstance(source_repo, str) or not _REPO_SLUG_RE.fullmatch(source_repo):
        raise UntrustedOriginError(f"{tag_name} provenance: invalid source_repo")

    raw_platforms = prov.get("platforms")
    if raw_platforms is not None:
        if not isinstance(raw_platforms, list) or not raw_platforms:
            raise ReleaseContradictionError(
                f"{tag_name} provenance: platforms must be a non-empty list"
            )
        platforms: list[str] = []
        for plat in raw_platforms:
            if not isinstance(plat, str) or plat not in PLATFORM_ORDER:
                raise ReleaseContradictionError(
                    f"{tag_name} provenance: unknown platform {plat!r}"
                )
            if plat in platforms:
                raise ReleaseContradictionError(
                    f"{tag_name} provenance: duplicate platform {plat!r}"
                )
            platforms.append(plat)
    else:
        # Pre-v0.22 Windows-only provenance format (v0.11.0-alpha..v0.21.1-alpha FirstInstall;
        # pre-v0.11 legacy GoldenBreeze-Setup-*.exe carries no FirstInstall platforms).
        installer_field = prov.get("installer")
        if installer_field == f"GoldenBreeze-FirstInstall-{version}.exe":
            platforms = ["win-x64"]
        elif installer_field == f"GoldenBreeze-Setup-{version}.exe":
            platforms = []
        else:
            raise ReleaseContradictionError(
                f"{tag_name} provenance: missing platforms list and unrecognized installer {installer_field!r}"
            )

    files = prov.get("files")
    if not isinstance(files, dict) or not files:
        raise ReleaseContradictionError(f"{tag_name} provenance: files must be a non-empty object")
    for fname, meta in files.items():
        if not isinstance(fname, str) or not isinstance(meta, dict):
            raise ReleaseContradictionError(f"{tag_name} provenance: invalid entry in files")
        fsize = meta.get("size")
        fsha = meta.get("sha256")
        if not _is_strict_int(fsize) or fsize <= 0:
            raise ReleaseContradictionError(
                f"{tag_name} provenance: invalid size for {fname!r}: {fsize!r}"
            )
        if not isinstance(fsha, str) or not _HEX64_LOWER_RE.fullmatch(fsha):
            raise ReleaseContradictionError(
                f"{tag_name} provenance: invalid sha256 for {fname!r}: {fsha!r}"
            )

    if "win-x64" in platforms:
        if "installer" in prov and prov["installer"] != f"GoldenBreeze-FirstInstall-{version}.exe":
            raise ReleaseContradictionError(
                f"{tag_name} provenance: installer {prov['installer']!r} mismatches expected Windows FirstInstall"
            )
        if "installer_sha512_b64" in prov:
            _decode_base64_exact(
                prov["installer_sha512_b64"],
                expected_len=64,
                context=f"{tag_name} provenance installer_sha512_b64",
            )

    return prov, platforms


def _validate_release_assets_against_provenance(
    rel: Mapping[str, Any],
    *,
    repo: str,
    tag_name: str,
    version: str,
    prov: Mapping[str, Any],
    platforms: Sequence[str],
) -> dict[str, dict[str, Any]]:
    """Validate release asset list against provenance and incomplete platform addition rules.

    Returns mapping of provenanced asset name -> verified GitHub asset dict.
    """
    raw_assets = rel.get("assets")
    if not isinstance(raw_assets, list):
        raise ReleaseContradictionError(f"{tag_name}: assets must be a list")

    assets_by_name: dict[str, dict[str, Any]] = {}
    for idx, asset in enumerate(raw_assets):
        if not isinstance(asset, dict):
            raise ReleaseContradictionError(f"{tag_name}: assets[{idx}] is not an object")
        name = asset.get("name")
        if not isinstance(name, str) or not name or "/" in name or "\\" in name:
            raise ReleaseContradictionError(f"{tag_name}: invalid asset name {name!r}")
        if name in assets_by_name:
            raise ReleaseContradictionError(f"{tag_name}: duplicate asset {name!r}")
        assets_by_name[name] = asset

    if not platforms:
        # Retired pre-v0.11 Setup release: still verify asset/provenance consistency.
        prov_files: Mapping[str, Any] = prov["files"]
        if set(assets_by_name.keys()) != set(prov_files.keys()):
            raise ReleaseContradictionError(
                f"{tag_name}: asset set mismatches legacy provenance files"
            )
        return {}

    expected_prov_files: set[str] = set()
    for plat in platforms:
        expected_prov_files.update(platform_file_kit(plat, version))

    prov_files = prov["files"]
    prov_file_names = set(prov_files.keys())
    if prov_file_names != expected_prov_files:
        missing_in_prov = sorted(expected_prov_files - prov_file_names)
        extra_in_prov = sorted(prov_file_names - expected_prov_files)
        raise ReleaseContradictionError(
            f"{tag_name}: provenance files do not match declared platforms {list(platforms)} "
            f"(missing={missing_in_prov}, extra={extra_in_prov})"
        )

    missing_assets = sorted(expected_prov_files - set(assets_by_name.keys()))
    if missing_assets:
        raise ReleaseContradictionError(
            f"{tag_name}: missing required assets for provenanced platforms: {missing_assets}"
        )

    extra_assets = set(assets_by_name.keys()) - expected_prov_files
    if extra_assets:
        unprovenanced_allowed: set[str] = set()
        for candidate_plat in PLATFORM_ORDER:
            if candidate_plat not in platforms:
                unprovenanced_allowed.update(platform_file_kit(candidate_plat, version))
        rogue_assets = sorted(extra_assets - unprovenanced_allowed)
        if rogue_assets:
            raise ReleaseContradictionError(
                f"{tag_name}: unexpected unprovenanced assets outside incomplete platform kits: {rogue_assets}"
            )
        # Valid incomplete addition of an unannounced platform for this exact version: ignore extra_assets.

    verified_assets: dict[str, dict[str, Any]] = {}
    quoted_tag = quote(tag_name, safe="")
    for fname in sorted(expected_prov_files):
        asset = assets_by_name[fname]
        prov_entry = prov_files[fname]
        if asset.get("state") != "uploaded":
            raise ReleaseContradictionError(
                f"{tag_name}/{fname}: asset state is {asset.get('state')!r}, expected 'uploaded'"
            )
        size = asset.get("size")
        if not _is_strict_int(size) or size <= 0:
            raise ReleaseContradictionError(f"{tag_name}/{fname}: invalid asset size {size!r}")
        if size != prov_entry["size"]:
            raise AssetTamperError(
                f"{tag_name}/{fname}: GitHub asset size {size} != provenance size {prov_entry['size']}"
            )

        digest = asset.get("digest")
        if not isinstance(digest, str):
            raise ReleaseContradictionError(f"{tag_name}/{fname}: missing GitHub asset.digest")
        digest_match = _DIGEST_RE.fullmatch(digest)
        if not digest_match:
            raise ReleaseContradictionError(
                f"{tag_name}/{fname}: malformed GitHub asset.digest {digest!r}"
            )
        api_sha256 = digest_match.group("sha256")
        if api_sha256 != prov_entry["sha256"]:
            raise AssetTamperError(
                f"{tag_name}/{fname}: GitHub asset.digest {api_sha256} != provenance sha256 {prov_entry['sha256']}"
            )

        expected_url = (
            f"https://{DOWNLOAD_HOST}/{repo}/releases/download/{quoted_tag}/{quote(fname, safe='')}"
        )
        if asset.get("browser_download_url") != expected_url:
            raise UntrustedOriginError(
                f"{tag_name}/{fname}: unexpected browser_download_url {asset.get('browser_download_url')!r}"
            )
        verified_assets[fname] = asset

    return verified_assets


def _download_verified_small_file(
    transport: ReleaseTransport,
    *,
    cache: dict[tuple[str, str], bytes],
    tag_name: str,
    fname: str,
    asset: Mapping[str, Any],
    prov_entry: Mapping[str, Any],
) -> bytes:
    expected_size: int = prov_entry["size"]
    expected_sha256: str = prov_entry["sha256"]
    if expected_size > MAX_SMALL_ASSET_BYTES:
        raise ReleaseContradictionError(
            f"{tag_name}/{fname}: small file size {expected_size} exceeds limit {MAX_SMALL_ASSET_BYTES}"
        )
    url: str = asset["browser_download_url"]
    cache_key = (url, expected_sha256)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    raw = transport.fetch_small_asset(url, max_bytes=MAX_SMALL_ASSET_BYTES)
    if len(raw) != expected_size:
        raise AssetTamperError(
            f"{tag_name}/{fname}: downloaded size {len(raw)} != expected {expected_size}"
        )
    actual_sha256 = hashlib.sha256(raw).hexdigest()
    if actual_sha256 != expected_sha256:
        raise AssetTamperError(
            f"{tag_name}/{fname}: downloaded sha256 {actual_sha256} != expected {expected_sha256}"
        )
    cache[cache_key] = raw
    return raw


def _verify_windows_platform(
    transport: ReleaseTransport,
    *,
    cache: dict[tuple[str, str], bytes],
    tag_name: str,
    version: str,
    published_at: str,
    prov: Mapping[str, Any],
    verified_assets: Mapping[str, Mapping[str, Any]],
    trusted_public_keys_b64: Sequence[str],
) -> VerifiedPlatformRelease:
    installer_name = platform_installer_name("win-x64", version)
    prov_files: Mapping[str, Mapping[str, Any]] = prov["files"]
    installer_size: int = prov_files[installer_name]["size"]
    installer_sha256: str = prov_files[installer_name]["sha256"]
    source_sha: str = prov["source_sha"]

    sha_fname = f"{installer_name}.sha256"
    sha_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=sha_fname,
        asset=verified_assets[sha_fname],
        prov_entry=prov_files[sha_fname],
    )
    try:
        sha_text = sha_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseContradictionError(f"{tag_name}/{sha_fname}: invalid UTF-8") from exc
    sha_entries = _parse_checksum_lines(sha_text, context=f"{tag_name}/{sha_fname}")
    if set(sha_entries.keys()) != {installer_name}:
        raise ReleaseContradictionError(
            f"{tag_name}/{sha_fname}: expected single entry for {installer_name!r}, got {sorted(sha_entries.keys())}"
        )
    if sha_entries[installer_name] != installer_sha256:
        raise AssetTamperError(
            f"{tag_name}/{sha_fname}: checksum {sha_entries[installer_name]} != {installer_sha256}"
        )

    bm_fname = "build-manifest.json"
    bm_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=bm_fname,
        asset=verified_assets[bm_fname],
        prov_entry=prov_files[bm_fname],
    )
    bm = _loads_strict_json(bm_bytes, context=f"{tag_name}/{bm_fname}")
    if not isinstance(bm, dict):
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: expected JSON object")
    if bm.get("installer") != installer_name or bm.get("first_install") != installer_name:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: installer filename mismatch")
    if bm.get("sha256") != installer_sha256:
        raise AssetTamperError(f"{tag_name}/{bm_fname}: sha256 mismatch")
    if not _is_strict_int(bm.get("size_bytes")) or bm["size_bytes"] != installer_size:
        raise AssetTamperError(f"{tag_name}/{bm_fname}: size_bytes mismatch")
    if bm.get("channel") != EXPECTED_CHANNEL:
        raise UntrustedOriginError(f"{tag_name}/{bm_fname}: channel {bm.get('channel')!r} != 'stable'")
    if bm.get("flavor") != EXPECTED_FLAVOR:
        raise UntrustedOriginError(f"{tag_name}/{bm_fname}: flavor {bm.get('flavor')!r} != 'product'")
    if bm.get("revision") != source_sha:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: revision mismatch")
    for ver_field in ("product_version", "installer_version", "build_version"):
        if bm.get(ver_field) != version:
            raise ReleaseContradictionError(
                f"{tag_name}/{bm_fname}: {ver_field} {bm.get(ver_field)!r} != {version!r}"
            )
    if "platform" in bm and bm["platform"] != "win-x64":
        raise ReleaseContradictionError(
            f"{tag_name}/{bm_fname}: unexpected platform {bm['platform']!r}"
        )

    fi_fname = "first-install.json"
    sig_fname = "first-install.json.sig"
    fi_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=fi_fname,
        asset=verified_assets[fi_fname],
        prov_entry=prov_files[fi_fname],
    )
    sig_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=sig_fname,
        asset=verified_assets[sig_fname],
        prov_entry=prov_files[sig_fname],
    )
    verify_ed25519_manifest(
        fi_bytes,
        sig_bytes,
        expected_kind=FIRST_INSTALL_SIG_KIND,
        expected_channel=EXPECTED_CHANNEL,
        expected_flavor=EXPECTED_FLAVOR,
        expected_platform=None,
        trusted_public_keys_b64=trusted_public_keys_b64,
        context=f"{tag_name}/{sig_fname}",
    )

    fi = _loads_strict_json(fi_bytes, context=f"{tag_name}/{fi_fname}")
    if not isinstance(fi, dict):
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: expected JSON object")
    if not _is_strict_int(fi.get("schema")) or fi["schema"] != 1:
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: unsupported schema")
    if fi.get("kind") != "gb-first-install":
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: unexpected kind {fi.get('kind')!r}")
    if fi.get("channel") != EXPECTED_CHANNEL:
        raise UntrustedOriginError(f"{tag_name}/{fi_fname}: channel {fi.get('channel')!r} != 'stable'")
    if fi.get("flavor") != EXPECTED_FLAVOR:
        raise UntrustedOriginError(f"{tag_name}/{fi_fname}: flavor {fi.get('flavor')!r} != 'product'")
    if fi.get("version") != version:
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: version mismatch")
    if fi.get("revision") != source_sha:
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: revision mismatch")

    fi_asset = fi.get("asset")
    if not isinstance(fi_asset, dict):
        raise ReleaseContradictionError(f"{tag_name}/{fi_fname}: missing asset object")
    if fi_asset.get("name") != installer_name:
        raise AssetTamperError(f"{tag_name}/{fi_fname}: asset.name mismatch")
    if fi_asset.get("sha256") != installer_sha256:
        raise AssetTamperError(f"{tag_name}/{fi_fname}: asset.sha256 mismatch")
    if not _is_strict_int(fi_asset.get("size")) or fi_asset["size"] != installer_size:
        raise AssetTamperError(f"{tag_name}/{fi_fname}: asset.size mismatch")
    _decode_base64_exact(
        fi_asset.get("sha512"),
        expected_len=64,
        context=f"{tag_name}/{fi_fname} asset.sha512",
    )
    if "installer_sha512_b64" in prov and fi_asset["sha512"] != prov["installer_sha512_b64"]:
        raise AssetTamperError(
            f"{tag_name}/{fi_fname}: asset.sha512 mismatches provenance installer_sha512_b64"
        )

    return VerifiedPlatformRelease(
        platform="win-x64",
        tag=tag_name,
        filename=installer_name,
        size=installer_size,
        sha256=installer_sha256,
        published_at=published_at,
    )


def _verify_macos_platform(
    transport: ReleaseTransport,
    *,
    platform: str,
    cache: dict[tuple[str, str], bytes],
    tag_name: str,
    version: str,
    published_at: str,
    prov: Mapping[str, Any],
    verified_assets: Mapping[str, Mapping[str, Any]],
    trusted_public_keys_b64: Sequence[str],
) -> VerifiedPlatformRelease:
    installer_name = platform_installer_name(platform, version)
    prov_files: Mapping[str, Mapping[str, Any]] = prov["files"]
    installer_size: int = prov_files[installer_name]["size"]
    installer_sha256: str = prov_files[installer_name]["sha256"]
    source_sha: str = prov["source_sha"]
    expected_arch = "arm64" if platform == "mac-arm64" else "x64"

    sha_fname = f"{installer_name}.sha256"
    sums_fname = f"SHA256SUMS-{platform}"
    bm_fname = f"build-manifest-{platform}.json"
    mu_fname = f"mac-update-{platform}.json"
    sig_fname = f"mac-update-{platform}.json.sig"

    sha_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=sha_fname,
        asset=verified_assets[sha_fname],
        prov_entry=prov_files[sha_fname],
    )
    try:
        sha_text = sha_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseContradictionError(f"{tag_name}/{sha_fname}: invalid UTF-8") from exc
    sha_entries = _parse_checksum_lines(sha_text, context=f"{tag_name}/{sha_fname}")
    if set(sha_entries.keys()) != {installer_name}:
        raise ReleaseContradictionError(
            f"{tag_name}/{sha_fname}: expected single entry for {installer_name!r}"
        )
    if sha_entries[installer_name] != installer_sha256:
        raise AssetTamperError(f"{tag_name}/{sha_fname}: checksum mismatch")

    sums_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=sums_fname,
        asset=verified_assets[sums_fname],
        prov_entry=prov_files[sums_fname],
    )
    try:
        sums_text = sums_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseContradictionError(f"{tag_name}/{sums_fname}: invalid UTF-8") from exc
    sums_entries = _parse_checksum_lines(sums_text, context=f"{tag_name}/{sums_fname}")
    expected_sums_names = {installer_name, sha_fname, bm_fname, mu_fname}
    if set(sums_entries.keys()) != expected_sums_names:
        raise ReleaseContradictionError(
            f"{tag_name}/{sums_fname}: expected entries {sorted(expected_sums_names)}, "
            f"got {sorted(sums_entries.keys())}"
        )
    for item_name in sorted(expected_sums_names):
        if sums_entries[item_name] != prov_files[item_name]["sha256"]:
            raise AssetTamperError(
                f"{tag_name}/{sums_fname}: sha256 mismatch for {item_name!r}"
            )

    bm_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=bm_fname,
        asset=verified_assets[bm_fname],
        prov_entry=prov_files[bm_fname],
    )
    bm = _loads_strict_json(bm_bytes, context=f"{tag_name}/{bm_fname}")
    if not isinstance(bm, dict):
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: expected JSON object")
    if bm.get("installer") != installer_name or bm.get("first_install") != installer_name:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: installer filename mismatch")
    if bm.get("sha256") != installer_sha256:
        raise AssetTamperError(f"{tag_name}/{bm_fname}: sha256 mismatch")
    if not _is_strict_int(bm.get("size_bytes")) or bm["size_bytes"] != installer_size:
        raise AssetTamperError(f"{tag_name}/{bm_fname}: size_bytes mismatch")
    if bm.get("channel") != EXPECTED_CHANNEL:
        raise UntrustedOriginError(f"{tag_name}/{bm_fname}: channel {bm.get('channel')!r} != 'stable'")
    if bm.get("flavor") != EXPECTED_FLAVOR:
        raise UntrustedOriginError(f"{tag_name}/{bm_fname}: flavor {bm.get('flavor')!r} != 'product'")
    if bm.get("platform") != platform:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: platform mismatch")
    if bm.get("os") != "darwin" or bm.get("arch") != expected_arch:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: os/arch mismatch")
    if bm.get("revision") != source_sha:
        raise ReleaseContradictionError(f"{tag_name}/{bm_fname}: revision mismatch")
    for ver_field in ("product_version", "installer_version", "build_version"):
        if bm.get(ver_field) != version:
            raise ReleaseContradictionError(
                f"{tag_name}/{bm_fname}: {ver_field} {bm.get(ver_field)!r} != {version!r}"
            )

    mu_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=mu_fname,
        asset=verified_assets[mu_fname],
        prov_entry=prov_files[mu_fname],
    )
    sig_bytes = _download_verified_small_file(
        transport,
        cache=cache,
        tag_name=tag_name,
        fname=sig_fname,
        asset=verified_assets[sig_fname],
        prov_entry=prov_files[sig_fname],
    )
    verify_ed25519_manifest(
        mu_bytes,
        sig_bytes,
        expected_kind=MAC_UPDATE_SIG_KIND,
        expected_channel=EXPECTED_CHANNEL,
        expected_flavor=EXPECTED_FLAVOR,
        expected_platform=platform,
        trusted_public_keys_b64=trusted_public_keys_b64,
        context=f"{tag_name}/{sig_fname}",
    )

    mu = _loads_strict_json(mu_bytes, context=f"{tag_name}/{mu_fname}")
    if not isinstance(mu, dict):
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: expected JSON object")
    if not _is_strict_int(mu.get("schema")) or mu["schema"] != 1:
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: unsupported schema")
    if mu.get("kind") != "gb-mac-update":
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: unexpected kind {mu.get('kind')!r}")
    if mu.get("channel") != EXPECTED_CHANNEL:
        raise UntrustedOriginError(f"{tag_name}/{mu_fname}: channel {mu.get('channel')!r} != 'stable'")
    if mu.get("flavor") != EXPECTED_FLAVOR:
        raise UntrustedOriginError(f"{tag_name}/{mu_fname}: flavor {mu.get('flavor')!r} != 'product'")
    if mu.get("platform") != platform:
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: platform mismatch")
    if mu.get("version") != version:
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: version mismatch")
    if mu.get("revision") != source_sha:
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: revision mismatch")

    dmg_obj = mu.get("dmg")
    if not isinstance(dmg_obj, dict):
        raise ReleaseContradictionError(f"{tag_name}/{mu_fname}: missing dmg object")
    if dmg_obj.get("name") != installer_name:
        raise AssetTamperError(f"{tag_name}/{mu_fname}: dmg.name mismatch")
    if dmg_obj.get("sha256") != installer_sha256:
        raise AssetTamperError(f"{tag_name}/{mu_fname}: dmg.sha256 mismatch")
    if not _is_strict_int(dmg_obj.get("size")) or dmg_obj["size"] != installer_size:
        raise AssetTamperError(f"{tag_name}/{mu_fname}: dmg.size mismatch")
    _decode_base64_exact(
        dmg_obj.get("sha512"),
        expected_len=64,
        context=f"{tag_name}/{mu_fname} dmg.sha512",
    )

    bm_sig = bm.get("signature")
    mu_codesign = mu.get("codesign")
    if isinstance(bm_sig, dict) and isinstance(mu_codesign, dict):
        bm_cert = bm_sig.get("certificate_sha1")
        mu_cert = mu_codesign.get("certificate_sha1")
        if (
            not isinstance(bm_cert, str)
            or not _HEX40_ANY_RE.fullmatch(bm_cert)
            or bm_cert != mu_cert
        ):
            raise ReleaseContradictionError(
                f"{tag_name}/{mu_fname}: codesign certificate_sha1 mismatch with {bm_fname}"
            )
        if bm_sig.get("designated_requirement") != mu_codesign.get("designated_requirement"):
            raise ReleaseContradictionError(
                f"{tag_name}/{mu_fname}: codesign designated_requirement mismatch with {bm_fname}"
            )

    return VerifiedPlatformRelease(
        platform=platform,
        tag=tag_name,
        filename=installer_name,
        size=installer_size,
        sha256=installer_sha256,
        published_at=published_at,
    )


def resolve_showcase_releases(
    *,
    transport: ReleaseTransport | None = None,
    repo: str = PUBLIC_REPO,
    per_page: int = DEFAULT_PER_PAGE,
    max_pagination_attempts: int = MAX_PAGINATION_ATTEMPTS,
    trusted_public_keys_b64: Sequence[str] = PRODUCT_PUBLIC_KEYS_B64,
) -> dict[str, Any]:
    """Resolve and verify the latest public non-draft stable product release per platform."""
    active_transport = transport if transport is not None else GitHubPublicTransport.from_env(allowed_repo=repo)
    if max_pagination_attempts < 1:
        raise ValueError("max_pagination_attempts must be >= 1")

    small_asset_cache: dict[tuple[str, str], bytes] = {}

    for _attempt in range(1, max_pagination_attempts + 1):
        selected: dict[str, VerifiedPlatformRelease] = {}
        page_fingerprints: dict[int, tuple[Any, ...]] = {}
        seen_release_ids: set[int] = set()
        seen_tags: set[str] = set()
        last_published_dt: datetime | None = None
        mutation_detected = False
        page_num = 1

        while len(selected) < len(PLATFORM_ORDER):
            release_page = active_transport.fetch_releases_page(
                repo,
                per_page=per_page,
                page=page_num,
            )
            page_fingerprints[page_num] = _page_fingerprint(release_page.releases)
            if not release_page.releases:
                break

            page_ids: set[int] = set()
            page_tags: set[str] = set()
            non_draft_candidates: list[tuple[datetime, int, dict[str, Any]]] = []

            for idx, rel in enumerate(release_page.releases):
                draft_flag = rel.get("draft")
                if not isinstance(draft_flag, bool):
                    raise ReleaseContradictionError(
                        f"releases page {page_num} item {idx}: missing boolean 'draft' field"
                    )
                if draft_flag:
                    continue

                rel_id = rel.get("id")
                if not _is_strict_int(rel_id):
                    raise ReleaseContradictionError(
                        f"releases page {page_num} item {idx}: invalid release id {rel_id!r}"
                    )
                tag_name = rel.get("tag_name")
                if not isinstance(tag_name, str) or not _TAG_RE.fullmatch(tag_name):
                    raise ReleaseContradictionError(
                        f"releases page {page_num} item {idx}: invalid tag_name {tag_name!r}"
                    )

                if rel_id in page_ids or tag_name in page_tags:
                    raise ReleaseContradictionError(
                        f"releases page {page_num}: duplicate release {tag_name!r} (id={rel_id}) on same page"
                    )
                page_ids.add(rel_id)
                page_tags.add(tag_name)

                if rel_id in seen_release_ids or tag_name in seen_tags:
                    # Cross-page duplicate means a release was inserted on an earlier page mid-pagination.
                    mutation_detected = True
                    break

                pub_dt = _parse_iso_utc(
                    rel.get("published_at"),
                    context=f"{tag_name} published_at",
                )
                html_url = rel.get("html_url")
                if html_url is not None:
                    expected_html_url = (
                        f"https://{DOWNLOAD_HOST}/{repo}/releases/tag/{quote(tag_name, safe='')}"
                    )
                    if html_url != expected_html_url:
                        raise ReleaseContradictionError(
                            f"{tag_name}: unexpected html_url {html_url!r}"
                        )
                non_draft_candidates.append((pub_dt, idx, rel))

            if mutation_detected:
                break

            # Sort within page by published_at descending (preserving API order on exact ties).
            non_draft_candidates.sort(key=lambda item: (-item[0].timestamp(), item[1]))

            if (
                non_draft_candidates
                and last_published_dt is not None
                and non_draft_candidates[0][0] > last_published_dt
            ):
                # A newer published_at appeared on a subsequent page: list mutated during pagination.
                mutation_detected = True
                break

            for pub_dt, _idx, rel in non_draft_candidates:
                rel_id = rel["id"]
                tag_name = rel["tag_name"]
                seen_release_ids.add(rel_id)
                seen_tags.add(tag_name)
                last_published_dt = pub_dt

                tag_match = _TAG_RE.fullmatch(tag_name)
                assert tag_match is not None
                version = tag_match.group("version")
                published_at: str = rel["published_at"]

                prov, prov_platforms = _extract_provenance(
                    rel.get("body"),
                    tag_name=tag_name,
                    version=version,
                )
                verified_assets = _validate_release_assets_against_provenance(
                    rel,
                    repo=repo,
                    tag_name=tag_name,
                    version=version,
                    prov=prov,
                    platforms=prov_platforms,
                )

                needed_here = [p for p in PLATFORM_ORDER if p in prov_platforms and p not in selected]
                for plat in needed_here:
                    if plat == "win-x64":
                        selected[plat] = _verify_windows_platform(
                            active_transport,
                            cache=small_asset_cache,
                            tag_name=tag_name,
                            version=version,
                            published_at=published_at,
                            prov=prov,
                            verified_assets=verified_assets,
                            trusted_public_keys_b64=trusted_public_keys_b64,
                        )
                    else:
                        selected[plat] = _verify_macos_platform(
                            active_transport,
                            platform=plat,
                            cache=small_asset_cache,
                            tag_name=tag_name,
                            version=version,
                            published_at=published_at,
                            prov=prov,
                            verified_assets=verified_assets,
                            trusted_public_keys_b64=trusted_public_keys_b64,
                        )

                if len(selected) == len(PLATFORM_ORDER):
                    break

            if len(selected) == len(PLATFORM_ORDER) or not release_page.has_next:
                break
            page_num += 1

        # Whenever multiple pages were traversed, verify earlier pages did not mutate
        # (protects against deletion/insertion page-boundary shifts and concurrent edits).
        if not mutation_detected and len(page_fingerprints) > 1:
            for earlier_page in range(1, len(page_fingerprints)):
                recheck = active_transport.fetch_releases_page(
                    repo,
                    per_page=per_page,
                    page=earlier_page,
                )
                if _page_fingerprint(recheck.releases) != page_fingerprints[earlier_page]:
                    mutation_detected = True
                    break

        if not mutation_detected:
            return {
                "platforms": {
                    plat: selected[plat].to_public_dict()
                    for plat in PLATFORM_ORDER
                    if plat in selected
                }
            }

    raise MutableReleaseListError(
        f"Release list mutated across {max_pagination_attempts} consecutive pagination snapshots; "
        "stopping to prevent torn release resolution."
    )


def write_output_json(payload: Mapping[str, Any], output_arg: str) -> None:
    """Serialize payload as UTF-8 JSON and write atomically without leaving temp leftovers."""
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if output_arg == "-":
        sys.stdout.write(serialized)
        sys.stdout.flush()
        return

    output_path = Path(output_arg)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=output_path.parent,
            prefix=f".{output_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, output_path)
        tmp_path = None
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python tools/showcase_release.py",
        description=(
            "Verify public non-draft stable product Golden Breeze releases per platform "
            "and write authenticated platform metadata JSON."
        ),
    )
    parser.add_argument(
        "--output",
        required=True,
        metavar="PATH",
        help="Destination file path for verified platform release JSON (or '-' for stdout).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        payload = resolve_showcase_releases()
        write_output_json(payload, args.output)
        return 0
    except ShowcaseReleaseError as exc:
        sys.stderr.write(f"ERROR [{exc.__class__.__name__}]: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
