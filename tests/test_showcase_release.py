"""Offline diagnostic tests for tools/showcase_release.py.

Covers:
  - Pinned open product Ed25519 key and real production signature vectors
  - Split releases across platforms, alpha prereleases, draft skipping, and bounded pagination
  - Late platform additions and ignoring incomplete unprovenanced additions
  - Release withdrawal / rollback and broken provenanced asset detection
  - Untrusted origin rejection (missing provenance, foreign/acceptance key, wrong channel/flavor)
  - Asset tampering / substitution across API digests, manifests, checksums, and signatures
  - Mutable paginated list shifts (insertion, deletion, oscillation) and network fail-closed behavior
  - Transport security (no /releases/latest, no token forwarding to third-party hosts, size caps)
"""

from __future__ import annotations

import base64
import copy
import email.message
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from typing import Any, Callable
import unittest
from unittest import mock
import urllib.request

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import showcase_release as sr  # noqa: E402


# Public production vectors from published v0.26.1-alpha release on golden-breeze-releases.
PROD_FIRST_INSTALL_JSON = (
    b'{"asset":{"name":"GoldenBreeze-FirstInstall-0.26.1-alpha.exe",'
    b'"sha256":"d326a11aa557a63155936a98d80b4a0727ad1dec4124c28bca2f69ab94e22b8c",'
    b'"sha512":"EybXPuqYYDDP8bcmG9u8RrzQTBYe4oJ8GSeBFowcEZqQMVeClHo6PBQv+kQUZxWhvXB/RaRaow3bS0gzKjwPXA==",'
    b'"size":408945647},"channel":"stable","flavor":"product","kind":"gb-first-install",'
    b'"revision":"6d488a2280669321972e64c6f1f2cc19e1e8674c","schema":1,"version":"0.26.1-alpha"}'
    b'\r\n'
)
PROD_FIRST_INSTALL_SIG = (
    b'{"schema":2,"kind":"first-install","channel":"stable","flavor":"product",'
    b'"sigs":[{"alg":"ed25519","key_id":"1a4f9a19b48427c1",'
    b'"sig":"k9P2o4s5+FBnM0Eb/BUEGZRJlA+IKu8z/LuOmrbYnfJPFrNiICZE3UYvV4VC0TYq7MsyYdYFLK0LCw1mxdmwAw=="}]}'
    b'\n'
)
PROD_MAC_ARM64_JSON = (
    b'{"app_name":"Golden Breeze.app","bundle_id":"ai.goldenbreeze.desktop","channel":"stable",'
    b'"codesign":{"certificate_sha1":"e0b927a5c2f3723e2881d767899f2bf9c54a9b4e",'
    b'"designated_requirement":"identifier \\"ai.goldenbreeze.desktop\\" and certificate root = '
    b'H\\"e0b927a5c2f3723e2881d767899f2bf9c54a9b4e\\"","kind":"certificate"},'
    b'"dmg":{"name":"GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg",'
    b'"sha256":"115b7ef8949d05e93fb4fc07289bf22df7cf9b775ad81a01c8681be2fd4c7b94",'
    b'"sha512":"AwiStnunKS7skezBquxh22OttvWVff3j353OtBLvVpMTnPlzqn/FU3kwuhW8J+/1narzbgxtE7euhg+uSiXhIw==",'
    b'"size":614835011},"flavor":"product","kind":"gb-mac-update","minimum_os":"14.0",'
    b'"platform":"mac-arm64","revision":"6d488a2280669321972e64c6f1f2cc19e1e8674c",'
    b'"schema":1,"version":"0.26.1-alpha"}'
    b'\n'
)
PROD_MAC_ARM64_SIG = (
    b'{"schema":2,"kind":"mac-update","platform":"mac-arm64","channel":"stable","flavor":"product",'
    b'"sigs":[{"alg":"ed25519","key_id":"1a4f9a19b48427c1",'
    b'"sig":"ku9o2/1tsmIdzFngZt5AAJ3JTuS/i2msEILQGbqHS3aJV16vyC4FSmQIux++YLizIR5BAe0u6RlmxrAfO7cTAg=="}]}'
    b'\n'
)


def _generate_keypair() -> tuple[Ed25519PrivateKey, str, str]:
    priv = Ed25519PrivateKey.generate()
    raw_pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    pub_b64 = base64.b64encode(raw_pub).decode("ascii")
    key_id = hashlib.sha256(raw_pub).hexdigest()[:16]
    return priv, pub_b64, key_id


def _sign_manifest_bytes(
    manifest_bytes: bytes,
    priv_key: Ed25519PrivateKey,
    *,
    key_id: str,
    kind: str,
    channel: str = "stable",
    flavor: str = "product",
    platform: str | None = None,
) -> bytes:
    msg = sr.build_ed25519_signed_message(
        manifest_bytes,
        channel=channel,
        flavor=flavor,
        kind=kind,
        platform=platform,
    )
    sig_b64 = base64.b64encode(priv_key.sign(msg)).decode("ascii")
    doc: dict[str, Any] = {
        "schema": 2,
        "kind": kind,
        "channel": channel,
        "flavor": flavor,
        "sigs": [{"alg": "ed25519", "key_id": key_id, "sig": sig_b64}],
    }
    if platform is not None:
        doc["platform"] = platform
    return (json.dumps(doc, separators=(",", ":")) + "\n").encode("utf-8")


def _synthetic_hash(seed: str) -> tuple[str, str]:
    sha256_hex = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    sha512_b64 = base64.b64encode(hashlib.sha512(seed.encode("utf-8")).digest()).decode("ascii")
    return sha256_hex, sha512_b64


def build_synthetic_release(
    *,
    release_id: int,
    tag_name: str,
    published_at: str,
    platforms: list[str],
    priv_key: Ed25519PrivateKey,
    key_id: str,
    repo: str = sr.PUBLIC_REPO,
    draft: bool = False,
    prerelease: bool = True,
    channel: str = "stable",
    flavor: str = "product",
    updated_at: str | None = None,
    legacy_omit_platforms_field: bool = False,
) -> tuple[dict[str, Any], dict[str, bytes]]:
    """Construct a complete, cryptographically signed synthetic release and its small asset blobs."""
    version = tag_name.removeprefix("v")
    source_sha = hashlib.sha1(f"rev:{tag_name}".encode("utf-8")).hexdigest()
    cert_sha1 = "e0b927a5c2f3723e2881d767899f2bf9c54a9b4e"
    designated_req = (
        f'identifier "ai.goldenbreeze.desktop" and certificate root = H"{cert_sha1}"'
    )

    small_blobs: dict[str, bytes] = {}
    installer_meta: dict[str, tuple[int, str, str]] = {}

    if "win-x64" in platforms:
        exe_name = f"GoldenBreeze-FirstInstall-{version}.exe"
        exe_size = 409_000_000 + release_id
        exe_sha256, exe_sha512 = _synthetic_hash(f"{tag_name}:win-x64")
        installer_meta[exe_name] = (exe_size, exe_sha256, exe_sha512)

        small_blobs[f"{exe_name}.sha256"] = f"{exe_sha256}  {exe_name}\n".encode("utf-8")
        bm_win = {
            "installer": exe_name,
            "first_install": exe_name,
            "sha256": exe_sha256,
            "size_bytes": exe_size,
            "flavor": flavor,
            "revision": source_sha,
            "product_version": version,
            "installer_version": version,
            "build_version": version,
            "channel": channel,
        }
        small_blobs["build-manifest.json"] = json.dumps(bm_win, indent=2).encode("utf-8")
        fi_doc = {
            "asset": {
                "name": exe_name,
                "sha256": exe_sha256,
                "sha512": exe_sha512,
                "size": exe_size,
            },
            "channel": channel,
            "flavor": flavor,
            "kind": "gb-first-install",
            "revision": source_sha,
            "schema": 1,
            "version": version,
        }
        fi_bytes = json.dumps(fi_doc, separators=(",", ":")).encode("utf-8")
        small_blobs["first-install.json"] = fi_bytes
        small_blobs["first-install.json.sig"] = _sign_manifest_bytes(
            fi_bytes,
            priv_key,
            key_id=key_id,
            kind="first-install",
            channel=channel,
            flavor=flavor,
        )

    for mac_plat in ("mac-arm64", "mac-x64"):
        if mac_plat not in platforms:
            continue
        dmg_name = f"GoldenBreeze-FirstInstall-{version}-{mac_plat}.dmg"
        dmg_size = (615_000_000 if mac_plat == "mac-arm64" else 655_000_000) + release_id
        dmg_sha256, dmg_sha512 = _synthetic_hash(f"{tag_name}:{mac_plat}")
        installer_meta[dmg_name] = (dmg_size, dmg_sha256, dmg_sha512)

        sha_fname = f"{dmg_name}.sha256"
        bm_fname = f"build-manifest-{mac_plat}.json"
        mu_fname = f"mac-update-{mac_plat}.json"
        sig_fname = f"mac-update-{mac_plat}.json.sig"
        sums_fname = f"SHA256SUMS-{mac_plat}"

        small_blobs[sha_fname] = f"{dmg_sha256}  {dmg_name}\n".encode("utf-8")
        bm_mac = {
            "installer": dmg_name,
            "first_install": dmg_name,
            "sha256": dmg_sha256,
            "size_bytes": dmg_size,
            "flavor": flavor,
            "revision": source_sha,
            "product_version": version,
            "installer_version": version,
            "build_version": version,
            "channel": channel,
            "platform": mac_plat,
            "os": "darwin",
            "arch": "arm64" if mac_plat == "mac-arm64" else "x64",
            "minimum_os": "14.0",
            "signature": {
                "kind": "certificate",
                "certificate_sha1": cert_sha1,
                "designated_requirement": designated_req,
                "verified": True,
            },
        }
        small_blobs[bm_fname] = json.dumps(bm_mac, indent=2).encode("utf-8")
        mu_doc = {
            "app_name": "Golden Breeze.app",
            "bundle_id": "ai.goldenbreeze.desktop",
            "channel": channel,
            "codesign": {
                "certificate_sha1": cert_sha1,
                "designated_requirement": designated_req,
                "kind": "certificate",
            },
            "dmg": {
                "name": dmg_name,
                "sha256": dmg_sha256,
                "sha512": dmg_sha512,
                "size": dmg_size,
            },
            "flavor": flavor,
            "kind": "gb-mac-update",
            "minimum_os": "14.0",
            "platform": mac_plat,
            "revision": source_sha,
            "schema": 1,
            "version": version,
        }
        mu_bytes = json.dumps(mu_doc, separators=(",", ":")).encode("utf-8")
        small_blobs[mu_fname] = mu_bytes
        small_blobs[sig_fname] = _sign_manifest_bytes(
            mu_bytes,
            priv_key,
            key_id=key_id,
            kind="mac-update",
            channel=channel,
            flavor=flavor,
            platform=mac_plat,
        )
        sums_lines = [
            f"{dmg_sha256}  {dmg_name}",
            f"{hashlib.sha256(small_blobs[sha_fname]).hexdigest()}  {sha_fname}",
            f"{hashlib.sha256(small_blobs[bm_fname]).hexdigest()}  {bm_fname}",
            f"{hashlib.sha256(small_blobs[mu_fname]).hexdigest()}  {mu_fname}",
        ]
        small_blobs[sums_fname] = ("\n".join(sums_lines) + "\n").encode("utf-8")

    prov_files: dict[str, dict[str, Any]] = {}
    assets: list[dict[str, Any]] = []
    url_blobs: dict[str, bytes] = {}

    for installer_name, (inst_size, inst_sha, _inst_sha512) in sorted(installer_meta.items()):
        dl_url = f"https://github.com/{repo}/releases/download/{tag_name}/{installer_name}"
        prov_files[installer_name] = {"sha256": inst_sha, "size": inst_size}
        assets.append(
            {
                "name": installer_name,
                "state": "uploaded",
                "size": inst_size,
                "digest": f"sha256:{inst_sha}",
                "browser_download_url": dl_url,
            }
        )

    for fname, raw in sorted(small_blobs.items()):
        dl_url = f"https://github.com/{repo}/releases/download/{tag_name}/{fname}"
        sha = hashlib.sha256(raw).hexdigest()
        prov_files[fname] = {"sha256": sha, "size": len(raw)}
        assets.append(
            {
                "name": fname,
                "state": "uploaded",
                "size": len(raw),
                "digest": f"sha256:{sha}",
                "browser_download_url": dl_url,
            }
        )
        url_blobs[dl_url] = raw

    prov: dict[str, Any] = {
        "channel": channel,
        "files": prov_files,
        "flavor": flavor,
        "schema": 1,
        "source_repo": repo,
        "source_sha": source_sha,
        "tag": tag_name,
        "version": version,
    }
    if not legacy_omit_platforms_field:
        prov["platforms"] = list(platforms)
    if "win-x64" in platforms:
        exe_name = f"GoldenBreeze-FirstInstall-{version}.exe"
        prov["installer"] = exe_name
        prov["installer_sha512_b64"] = installer_meta[exe_name][2]

    body = (
        f"<!-- gb-distribution-provenance:v1 {json.dumps(prov, sort_keys=True)} -->\n\n"
        f"## [{version}]\n"
    )
    release_obj: dict[str, Any] = {
        "id": release_id,
        "tag_name": tag_name,
        "draft": draft,
        "prerelease": prerelease,
        "published_at": published_at,
        "updated_at": updated_at or published_at,
        "html_url": f"https://github.com/{repo}/releases/tag/{tag_name}",
        "assets": assets,
        "body": body,
    }
    return release_obj, url_blobs


class FakeReleaseTransport:
    """Offline in-memory transport recording page and small-asset fetches with optional mutation hooks."""

    def __init__(
        self,
        releases: list[dict[str, Any]],
        blobs: dict[str, bytes],
        *,
        on_before_page: Callable[[int, list[dict[str, Any]], int], None] | None = None,
    ) -> None:
        self.releases = releases
        self.blobs = dict(blobs)
        self._on_before_page = on_before_page
        self.pages_requested: list[int] = []
        self.assets_requested: list[str] = []
        self._page_call_count = 0

    def fetch_releases_page(self, repo: str, *, per_page: int, page: int) -> sr.ReleasePage:
        self._page_call_count += 1
        self.pages_requested.append(page)
        if self._on_before_page is not None:
            self._on_before_page(page, self.releases, self._page_call_count)
        start = (page - 1) * per_page
        end = start + per_page
        chunk = copy.deepcopy(self.releases[start:end])
        has_next = end < len(self.releases)
        return sr.ReleasePage(releases=chunk, has_next=has_next)

    def fetch_small_asset(self, url: str, *, max_bytes: int = sr.MAX_SMALL_ASSET_BYTES) -> bytes:
        self.assets_requested.append(url)
        if url.endswith((".exe", ".dmg")):
            raise AssertionError(f"Large installer must never be fetched: {url}")
        if url not in self.blobs:
            raise sr.NetworkFetchError(f"HTTP 404 for {url}")
        data = self.blobs[url]
        if len(data) > max_bytes:
            raise sr.ReleaseContradictionError(f"Asset exceeds max_bytes: {url}")
        return data


class ShowcaseReleaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.trusted_priv, self.trusted_pub_b64, self.trusted_key_id = _generate_keypair()
        self.foreign_priv, self.foreign_pub_b64, self.foreign_key_id = _generate_keypair()

    def test_pinned_product_key_verifies_real_production_vectors(self) -> None:
        self.assertEqual(len(sr.PRODUCT_PUBLIC_KEYS_B64), 1)
        self.assertEqual(
            sr.key_id_of_public_key_b64(sr.PRODUCT_PUBLIC_KEYS_B64[0]),
            "1a4f9a19b48427c1",
        )
        win_kid = sr.verify_ed25519_manifest(
            PROD_FIRST_INSTALL_JSON,
            PROD_FIRST_INSTALL_SIG,
            expected_kind="first-install",
        )
        self.assertEqual(win_kid, "1a4f9a19b48427c1")

        mac_kid = sr.verify_ed25519_manifest(
            PROD_MAC_ARM64_JSON,
            PROD_MAC_ARM64_SIG,
            expected_kind="mac-update",
            expected_platform="mac-arm64",
        )
        self.assertEqual(mac_kid, "1a4f9a19b48427c1")

        # Cross-platform replay (mac-arm64 sig claimed for mac-x64) must fail.
        with self.assertRaises(sr.UntrustedOriginError):
            sr.verify_ed25519_manifest(
                PROD_MAC_ARM64_JSON,
                PROD_MAC_ARM64_SIG,
                expected_kind="mac-update",
                expected_platform="mac-x64",
            )

        # Single-byte manifest tampering must fail signature verification.
        tampered = PROD_FIRST_INSTALL_JSON.replace(b"408945647", b"408945648")
        with self.assertRaises(sr.AssetTamperError):
            sr.verify_ed25519_manifest(
                tampered,
                PROD_FIRST_INSTALL_SIG,
                expected_kind="first-install",
            )

    def test_split_release_draft_skip_and_bounded_pagination(self) -> None:
        r_draft, b_draft = build_synthetic_release(
            release_id=400,
            tag_name="v0.28.0-alpha",
            published_at="2026-12-12T06:00:00Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
            draft=True,
        )
        r_arm, b_arm = build_synthetic_release(
            release_id=300,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["mac-arm64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_x64, b_x64 = build_synthetic_release(
            release_id=200,
            tag_name="v0.26.2-alpha",
            published_at="2026-12-10T12:00:00Z",
            platforms=["mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_win, b_win = build_synthetic_release(
            release_id=150,
            tag_name="v0.26.1-alpha",
            published_at="2026-12-09T19:55:34Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        # Older historical releases on page 2 and page 3 must never be traversed once all 3 are found.
        r_old_broken = {
            "id": 100,
            "tag_name": "v0.25.0-alpha",
            "draft": False,
            "prerelease": True,
            "published_at": "2026-12-01T00:00:00Z",
            "assets": [],
            "body": "no provenance on old unreached release",
        }
        r_page3 = copy.deepcopy(r_old_broken)
        r_page3["id"] = 50
        r_page3["tag_name"] = "v0.24.0-alpha"

        blobs = {**b_draft, **b_arm, **b_x64, **b_win}
        transport = FakeReleaseTransport(
            [r_draft, r_arm, r_x64, r_win, r_old_broken, r_page3],
            blobs,
        )
        result = sr.resolve_showcase_releases(
            transport=transport,
            per_page=3,
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )

        self.assertEqual(list(result.keys()), ["platforms"])
        self.assertEqual(
            list(result["platforms"].keys()),
            ["win-x64", "mac-arm64", "mac-x64"],
        )
        self.assertEqual(result["platforms"]["mac-arm64"]["tag"], "v0.27.0-alpha")
        self.assertEqual(
            result["platforms"]["mac-arm64"]["filename"],
            "GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg",
        )
        self.assertEqual(result["platforms"]["mac-x64"]["tag"], "v0.26.2-alpha")
        self.assertEqual(result["platforms"]["win-x64"]["tag"], "v0.26.1-alpha")
        self.assertEqual(
            result["platforms"]["win-x64"]["filename"],
            "GoldenBreeze-FirstInstall-0.26.1-alpha.exe",
        )

        # Page 3 was never requested (page 1, page 2, plus page 1 consistency recheck).
        self.assertNotIn(3, transport.pages_requested)
        # No large binaries or already-resolved macOS manifests from v0.26.1-alpha were fetched.
        self.assertFalse(
            any("v0.26.1-alpha/mac-update-" in u for u in transport.assets_requested)
        )

    def test_incomplete_addition_without_provenance_ignored_then_late_addition_promoted(self) -> None:
        r_27_mac, b_27_mac = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T14:00:00Z",
            platforms=["mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_26_all, b_26_all = build_synthetic_release(
            release_id=260,
            tag_name="v0.26.1-alpha",
            published_at="2026-12-09T19:55:34Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )

        # Attach an incomplete unprovenanced Windows addition (mid-upload .exe and manifest) onto v0.27.0-alpha.
        r_27_partial = copy.deepcopy(r_27_mac)
        r_27_partial["assets"].extend(
            [
                {
                    "name": "GoldenBreeze-FirstInstall-0.27.0-alpha.exe",
                    "state": "starter",
                    "size": 1024,
                    "digest": None,
                    "browser_download_url": (
                        f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
                        "v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha.exe"
                    ),
                },
                {
                    "name": "build-manifest.json",
                    "state": "uploaded",
                    "size": 512,
                    "digest": "sha256:" + ("a" * 64),
                    "browser_download_url": (
                        f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
                        "v0.27.0-alpha/build-manifest.json"
                    ),
                },
            ]
        )

        transport_mid = FakeReleaseTransport(
            [r_27_partial, r_26_all],
            {**b_27_mac, **b_26_all},
        )
        mid_res = sr.resolve_showcase_releases(
            transport=transport_mid,
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(mid_res["platforms"]["win-x64"]["tag"], "v0.26.1-alpha")
        self.assertEqual(mid_res["platforms"]["mac-arm64"]["tag"], "v0.27.0-alpha")
        self.assertEqual(mid_res["platforms"]["mac-x64"]["tag"], "v0.27.0-alpha")
        # Single-page resolution must take exactly 1 release list API call.
        self.assertEqual(transport_mid.pages_requested, [1])

        # Once late addition finishes and provenance names win-x64 (same published_at), win-x64 promotes.
        r_27_full, b_27_full = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T14:00:00Z",
            updated_at="2026-12-11T16:15:01Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        transport_done = FakeReleaseTransport(
            [r_27_full, r_26_all],
            {**b_27_full, **b_26_all},
        )
        done_res = sr.resolve_showcase_releases(
            transport=transport_done,
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(done_res["platforms"]["win-x64"]["tag"], "v0.27.0-alpha")

        # Rogue unprovenanced asset outside allowed platform kits must stop immediately.
        r_27_rogue = copy.deepcopy(r_27_mac)
        r_27_rogue["assets"].append(
            {
                "name": "GoldenBreeze-FirstInstall-0.26.1-alpha.exe",
                "state": "uploaded",
                "size": 100,
                "digest": "sha256:" + ("b" * 64),
                "browser_download_url": (
                    f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
                    "v0.27.0-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha.exe"
                ),
            }
        )
        with self.assertRaises(sr.ReleaseContradictionError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_27_rogue, r_26_all], {**b_27_mac, **b_26_all}),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

    def test_release_withdrawal_rollback_and_broken_provenanced_removal(self) -> None:
        r_271_win, b_271_win = build_synthetic_release(
            release_id=350,
            tag_name="v0.27.1-alpha",
            published_at="2026-12-12T01:00:00Z",
            platforms=["win-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_270_all, b_270_all = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["win-x64", "mac-arm64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        blobs = {**b_271_win, **b_270_all}

        # Before withdrawal: win-x64 is on v0.27.1-alpha, mac-arm64 on v0.27.0-alpha, mac-x64 absent.
        before = sr.resolve_showcase_releases(
            transport=FakeReleaseTransport([r_271_win, r_270_all], blobs),
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(before["platforms"]["win-x64"]["tag"], "v0.27.1-alpha")
        self.assertEqual(before["platforms"]["mac-arm64"]["tag"], "v0.27.0-alpha")
        self.assertNotIn("mac-x64", before["platforms"])

        # After v0.27.1-alpha is withdrawn (deleted), win-x64 rolls back to v0.27.0-alpha.
        after_delete = sr.resolve_showcase_releases(
            transport=FakeReleaseTransport([r_270_all], blobs),
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(after_delete["platforms"]["win-x64"]["tag"], "v0.27.0-alpha")

        # Converting a withdrawn release back to draft=True also rolls back cleanly.
        r_271_draft = copy.deepcopy(r_271_win)
        r_271_draft["draft"] = True
        after_draft = sr.resolve_showcase_releases(
            transport=FakeReleaseTransport([r_271_draft, r_270_all], blobs),
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(after_draft["platforms"]["win-x64"]["tag"], "v0.27.0-alpha")

        # Broken modification: deleting an installer asset while provenance still claims win-x64 must fail closed.
        r_broken = copy.deepcopy(r_270_all)
        r_broken["assets"] = [
            a for a in r_broken["assets"] if not a["name"].endswith(".exe")
        ]
        with self.assertRaises(sr.ReleaseContradictionError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_broken], blobs),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

    def test_untrusted_origin_rejected(self) -> None:
        r_good, b_good = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )

        # 1. Missing provenance block on non-draft release.
        r_no_prov = copy.deepcopy(r_good)
        r_no_prov["body"] = "## [0.27.0-alpha]\nManual upload without provenance"
        with self.assertRaises(sr.UntrustedOriginError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_no_prov], b_good),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        # 2. Signed with foreign / acceptance Ed25519 key instead of pinned product key.
        r_foreign_key, b_foreign_key = build_synthetic_release(
            release_id=311,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["win-x64"],
            priv_key=self.foreign_priv,
            key_id=self.foreign_key_id,
        )
        with self.assertRaises(sr.UntrustedOriginError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_foreign_key], b_foreign_key),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        # 3. Non-product flavor ('acceptance') or non-stable channel ('internal').
        r_accept, b_accept = build_synthetic_release(
            release_id=312,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["win-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
            flavor="acceptance",
        )
        with self.assertRaises(sr.UntrustedOriginError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_accept], b_accept),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        r_internal, b_internal = build_synthetic_release(
            release_id=313,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["mac-arm64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
            channel="internal",
        )
        with self.assertRaises(sr.UntrustedOriginError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_internal], b_internal),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

    def test_asset_substitution_and_tampering_rejected(self) -> None:
        r_good, b_good = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )

        # 1. Substituted .exe digest on GitHub asset vs provenance.
        r_bad_digest = copy.deepcopy(r_good)
        for asset in r_bad_digest["assets"]:
            if asset["name"].endswith(".exe"):
                asset["digest"] = "sha256:" + ("f" * 64)
        with self.assertRaises(sr.AssetTamperError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_bad_digest], b_good),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        # 2. Substituted bytes served for small file in transit (mismatching asset.digest).
        fi_url = (
            f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
            "v0.27.0-alpha/first-install.json"
        )
        b_transit_tamper = dict(b_good)
        b_transit_tamper[fi_url] = b_good[fi_url].replace(b'"schema":1', b'"schema": 1')
        with self.assertRaises(sr.AssetTamperError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_good], b_transit_tamper),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        # 3. Coordinated tamper of provenance + asset.digest + manifests + checksums WITHOUT private key.
        r_coord = copy.deepcopy(r_good)
        b_coord = dict(b_good)
        fake_exe_sha = "1" * 64
        new_fi_bytes = json.loads(b_coord[fi_url].decode("utf-8"))
        new_fi_bytes["asset"]["sha256"] = fake_exe_sha
        tampered_fi_raw = json.dumps(new_fi_bytes, separators=(",", ":")).encode("utf-8")
        tampered_fi_sha = hashlib.sha256(tampered_fi_raw).hexdigest()
        b_coord[fi_url] = tampered_fi_raw

        sha_url = (
            f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
            "v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha.exe.sha256"
        )
        tampered_sha_raw = f"{fake_exe_sha}  GoldenBreeze-FirstInstall-0.27.0-alpha.exe\n".encode("utf-8")
        b_coord[sha_url] = tampered_sha_raw

        bm_url = (
            f"https://github.com/{sr.PUBLIC_REPO}/releases/download/"
            "v0.27.0-alpha/build-manifest.json"
        )
        bm_doc = json.loads(b_coord[bm_url].decode("utf-8"))
        bm_doc["sha256"] = fake_exe_sha
        tampered_bm_raw = json.dumps(bm_doc, indent=2).encode("utf-8")
        b_coord[bm_url] = tampered_bm_raw

        # Update provenance and GitHub asset metadata to match tampered blobs, keeping original .sig!
        marker_start = r_coord["body"].index("{")
        marker_end = r_coord["body"].rindex("}") + 1
        prov_doc = json.loads(r_coord["body"][marker_start:marker_end])
        prov_doc["files"]["GoldenBreeze-FirstInstall-0.27.0-alpha.exe"]["sha256"] = fake_exe_sha
        prov_doc["files"]["first-install.json"] = {
            "sha256": tampered_fi_sha,
            "size": len(tampered_fi_raw),
        }
        prov_doc["files"]["GoldenBreeze-FirstInstall-0.27.0-alpha.exe.sha256"] = {
            "sha256": hashlib.sha256(tampered_sha_raw).hexdigest(),
            "size": len(tampered_sha_raw),
        }
        prov_doc["files"]["build-manifest.json"] = {
            "sha256": hashlib.sha256(tampered_bm_raw).hexdigest(),
            "size": len(tampered_bm_raw),
        }
        r_coord["body"] = f"<!-- gb-distribution-provenance:v1 {json.dumps(prov_doc)} -->\n"
        for asset in r_coord["assets"]:
            entry = prov_doc["files"][asset["name"]]
            asset["sha256_check"] = entry["sha256"]
            asset["digest"] = f"sha256:{entry['sha256']}"
            asset["size"] = entry["size"]

        with self.assertRaises(sr.AssetTamperError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_coord], b_coord),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

        # 4. Duplicate JSON key smuggling in provenance is rejected.
        r_dup_json = copy.deepcopy(r_good)
        r_dup_json["body"] = (
            '<!-- gb-distribution-provenance:v1 {"channel":"internal","channel":"stable"} -->'
        )
        with self.assertRaises(sr.ReleaseContradictionError):
            sr.resolve_showcase_releases(
                transport=FakeReleaseTransport([r_dup_json], b_good),
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

    def test_mutable_pagination_handles_deletion_shift_insertion_and_oscillation(self) -> None:
        r_270_mac, b_270_mac = build_synthetic_release(
            release_id=310,
            tag_name="v0.27.0-alpha",
            published_at="2026-12-11T16:15:01Z",
            platforms=["mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_261_win, b_261_win = build_synthetic_release(
            release_id=261,
            tag_name="v0.26.1-alpha",
            published_at="2026-12-10T10:00:00Z",
            platforms=["win-x64", "mac-arm64", "mac-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        r_252_win, b_252_win = build_synthetic_release(
            release_id=252,
            tag_name="v0.25.2-alpha",
            published_at="2026-12-09T00:07:39Z",
            platforms=["win-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        blobs = {**b_270_mac, **b_261_win, **b_252_win}

        # Case A: v0.27.0-alpha is withdrawn right between page 1 and page 2 (per_page=1),
        # shifting v0.26.1-alpha onto page 1 and v0.25.2-alpha onto page 2!
        deleted_once = False

        def _delete_page1_before_page2(
            page: int,
            live_list: list[dict[str, Any]],
            _calls: int,
        ) -> None:
            nonlocal deleted_once
            if page == 2 and not deleted_once:
                deleted_once = True
                live_list.pop(0)  # Withdraw v0.27.0-alpha mid-pagination

        transport_del = FakeReleaseTransport(
            [r_270_mac, r_261_win, r_252_win],
            blobs,
            on_before_page=_delete_page1_before_page2,
        )
        res_del = sr.resolve_showcase_releases(
            transport=transport_del,
            per_page=1,
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        # Must neither retain withdrawn v0.27.0-alpha nor skip shifted v0.26.1-alpha!
        for plat in ("win-x64", "mac-arm64", "mac-x64"):
            self.assertEqual(res_del["platforms"][plat]["tag"], "v0.26.1-alpha")

        # Case B: Brand-new v0.27.1-alpha inserted at top of page 1 while paginating to page 2.
        r_271_win, b_271_win = build_synthetic_release(
            release_id=399,
            tag_name="v0.27.1-alpha",
            published_at="2026-12-12T03:00:00Z",
            platforms=["win-x64"],
            priv_key=self.trusted_priv,
            key_id=self.trusted_key_id,
        )
        inserted_once = False

        def _insert_page1_before_page2(
            page: int,
            live_list: list[dict[str, Any]],
            _calls: int,
        ) -> None:
            nonlocal inserted_once
            if page == 2 and not inserted_once:
                inserted_once = True
                live_list.insert(0, r_271_win)

        transport_ins = FakeReleaseTransport(
            [r_270_mac, r_261_win],
            {**blobs, **b_271_win},
            on_before_page=_insert_page1_before_page2,
        )
        res_ins = sr.resolve_showcase_releases(
            transport=transport_ins,
            per_page=1,
            trusted_public_keys_b64=(self.trusted_pub_b64,),
        )
        self.assertEqual(res_ins["platforms"]["win-x64"]["tag"], "v0.27.1-alpha")
        self.assertEqual(res_ins["platforms"]["mac-arm64"]["tag"], "v0.27.0-alpha")

        # Case C: Continuous oscillation across every pagination snapshot fails closed.
        def _oscillate(_page: int, live_list: list[dict[str, Any]], calls: int) -> None:
            live_list[0]["updated_at"] = f"2026-12-12T00:00:{calls:02d}Z"

        transport_osc = FakeReleaseTransport(
            [copy.deepcopy(r_270_mac), copy.deepcopy(r_261_win)],
            blobs,
            on_before_page=_oscillate,
        )
        with self.assertRaises(sr.MutableReleaseListError):
            sr.resolve_showcase_releases(
                transport=transport_osc,
                per_page=1,
                max_pagination_attempts=2,
                trusted_public_keys_b64=(self.trusted_pub_b64,),
            )

    def test_transport_security_token_isolation_and_cli_fail_closed(self) -> None:
        # 1. Verify redirect handler strips Authorization off api.github.com and blocks third-party hosts.
        handler = sr._SafeGitHubRedirectHandler()
        orig_req = urllib.request.Request("https://api.github.com/repos/nikolaykazakovvs-ux/golden-breeze-releases/releases")
        orig_req.add_unredirected_header("Authorization", "Bearer test_dummy_value")

        cdn_req = handler.redirect_request(
            orig_req,
            None,
            302,
            "Found",
            email.message.Message(),
            "https://objects.githubusercontent.com/github-production-release-asset/manifest.json",
        )
        self.assertIsNotNone(cdn_req)
        assert cdn_req is not None
        self.assertFalse(cdn_req.has_header("Authorization"))
        self.assertNotIn("Authorization", cdn_req.unredirected_hdrs)

        with self.assertRaises(sr.UntrustedOriginError):
            handler.redirect_request(
                orig_req,
                None,
                302,
                "Found",
                email.message.Message(),
                "https://third-party.example.org/manifest.json",
            )

        with self.assertRaises(sr.ReleaseContradictionError):
            handler.redirect_request(
                orig_req,
                None,
                302,
                "Found",
                email.message.Message(),
                "https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/latest",
            )

        # 2. Verify GitHubPublicTransport never attaches Authorization to github.com download URLs.
        seen_requests: list[urllib.request.Request] = []

        class _MockResp:
            status = 200

            def __init__(self, url: str, body: bytes) -> None:
                self._url = url
                self._buf = io.BytesIO(body)
                self.headers = {"Content-Type": "application/octet-stream"}

            def geturl(self) -> str:
                return self._url

            def read(self, n: int = -1) -> bytes:
                return self._buf.read(n)

            def __enter__(self) -> _MockResp:
                return self

            def __exit__(self, *args: object) -> None:
                return None

        class _MockOpener:
            def open(self, req: urllib.request.Request, timeout: float = 0) -> _MockResp:
                seen_requests.append(req)
                if req.full_url.startswith("https://api.github.com/"):
                    return _MockResp(req.full_url, b"[]")
                return _MockResp(req.full_url, b"small")

        client = sr.GitHubPublicTransport(
            api_token="dummy_ci_token_not_real",
            opener=_MockOpener(),  # type: ignore[arg-type]
        )
        client.fetch_releases_page(sr.PUBLIC_REPO, per_page=10, page=1)
        client.fetch_small_asset(
            f"https://github.com/{sr.PUBLIC_REPO}/releases/download/v0.27.0-alpha/first-install.json"
        )
        self.assertEqual(len(seen_requests), 2)
        self.assertTrue(seen_requests[0].has_header("Authorization"))
        self.assertFalse(seen_requests[1].has_header("Authorization"))

        # 3. Verify CLI fails closed on network error without creating output or leftover temp files.
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = Path(tmp_dir) / "out.json"
            with mock.patch.object(
                sr,
                "resolve_showcase_releases",
                side_effect=sr.NetworkFetchError("simulated timeout"),
            ):
                rc = sr.main(["--output", str(out_file)])
            self.assertEqual(rc, 1)
            self.assertFalse(out_file.exists())
            self.assertEqual(list(Path(tmp_dir).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
