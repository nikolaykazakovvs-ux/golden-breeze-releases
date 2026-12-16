"""Guarded cloud delivery and verification for the public Golden Breeze showcase.

Stdlib-only Python 3.12+ tool supporting Linux (ubuntu-latest) and Windows:
  - `verify`: read-only Git & filesystem verification of allowed showcase paths,
    absence of foreign/untracked files, secrets, or internal instructions,
    `tools/check_bilingual.py`, `node --check docs/app.js`, and deterministic
    in-memory Git Merkle root tree computation without mutating `.git/index`.
  - `publish`: idempotent server-signed commit authoring via GitHub GraphQL
    `createCommitOnBranch` on a dedicated `docs/showcase-*` branch, single-PR
    reconciliation without duplicates, independent pre-merge verification,
    exact-SHA PR merge without bypassing branch protections, and bounded
    post-merge GitHub Pages live content verification across RU, UK, EN and all
    affected public pages.
  - `verify-pages`: standalone bounded live Pages comparison against `docs/`.
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
import hashlib
import http.client
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Callable, Mapping, Protocol
import urllib.error
import urllib.parse
import urllib.request
import zlib

_TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOLS_DIR))

from showcase_input import (  # noqa: E402
    APPROVED_REL_PATH,
    EXPORT_KEY_REL_PATH,
    ShowcaseInputError,
    parse_export_public_key_bytes,
    verify_approved_transition_bytes,
)

CANONICAL_OWNER = "nikolaykazakovvs-ux"
CANONICAL_REPO_NAME = "golden-breeze-releases"
CANONICAL_REPO = f"{CANONICAL_OWNER}/{CANONICAL_REPO_NAME}"
CANONICAL_BASE_BRANCH = "main"
SHOWCASE_BRANCH_PREFIX = "docs/showcase-"
SHOWCASE_BOT_ID = 368104345
SHOWCASE_BOT_LOGIN = "golden-breeze-showcase-sync[bot]"
SHOWCASE_PR_TITLE = "docs: sync public showcase storefront"
REQUIRED_SHOWCASE_CHECK = "Showcase integrity"
PR_CHECK_TIMEOUT_SECONDS = 720.0
PR_CHECK_POLL_SECONDS = 5.0
PR_CHECK_MAX_ATTEMPTS = 145

CANONICAL_API_URL = "https://api.github.com"
CANONICAL_GRAPHQL_URL = "https://api.github.com/graphql"
CANONICAL_PAGES_BASE_URL = (
    f"https://{CANONICAL_OWNER}.github.io/{CANONICAL_REPO_NAME}"
)

DEFAULT_TOKEN_ENV = "SHOWCASE_GITHUB_TOKEN"
MAX_HTTP_BODY_BYTES = 10 * 1024 * 1024

ALLOWED_SHOWCASE_PATHS: tuple[str, ...] = (
    "README.md",
    "README.uk.md",
    "README.ru.md",
    "README.es.md",
    "README.pt-BR.md",
    "README.zh-CN.md",
    "CHANGELOG.md",
    "docs/index.html",
    "docs/first-start.md",
    "docs/roadmap.md",
    "docs/uk/index.html",
    "docs/uk/first-start.md",
    "docs/uk/roadmap.md",
    "docs/en/index.html",
    "docs/en/first-start.md",
    "docs/en/roadmap.md",
    "showcase/approved.json",
)
ALLOWED_SHOWCASE_SET: frozenset[str] = frozenset(ALLOWED_SHOWCASE_PATHS)

MANDATORY_PAGES_LOCALE_ROUTES: tuple[tuple[str, str], ...] = (
    ("/", "docs/index.html"),
    ("/uk/", "docs/uk/index.html"),
    ("/en/", "docs/en/index.html"),
)

ALLOWED_PLATFORMS: tuple[str, ...] = ("win-x64", "mac-arm64", "mac-x64")

RE_SHA1 = re.compile(r"^[0-9a-f]{40}$")
RE_SHA256 = re.compile(r"^[0-9a-f]{64}$")
RE_HEX64_ANYCASE = re.compile(r"^[0-9a-fA-F]{64}$")
RE_RELEASE_TAG = re.compile(
    r"^v(?P<version>[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.]+)?)$"
)
RE_ISO_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
RE_SAFE_OUTPUT_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RE_SAFE_OUTPUT_VAL = re.compile(r"^[A-Za-z0-9._:/-]+$")

SECRET_VALUE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "private_key_block",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    ),
    (
        "github_token",
        re.compile(
            r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"
            r"|\bgithub_pat_[A-Za-z0-9_]{20,}\b"
        ),
    ),
    (
        "provider_token",
        re.compile(
            r"\bAKIA[0-9A-Z]{16}\b"
            r"|\bAIza[0-9A-Za-z_-]{35}\b"
            r"|\bxox[baprs]-[0-9A-Za-z-]{10,}\b"
            r"|\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b"
            r"|\bglpat-[A-Za-z0-9_-]{20,}\b"
            r"|\bop://[^\s\"'<>]+"
        ),
    ),
    (
        "jwt_token",
        re.compile(
            r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
        ),
    ),
    (
        "authorization_header",
        re.compile(
            r"(?i)\bAuthorization\s*:\s*(?:Bearer|token|Basic)\s+[A-Za-z0-9._~+/=-]{8,}"
        ),
    ),
)

FORBIDDEN_CONTENT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "local_workstation_path",
        re.compile(
            r"(?i)\b[cd]:\\(?:projects|users|tools|windows|temp)\\"
            r"|/home/runner/work/"
            r"|/Users/[A-Za-z0-9._-]+/"
        ),
    ),
    (
        "internal_agent_instruction",
        re.compile(
            r"<USER_REQUEST>|<SYSTEM_MESSAGE>"
            r"|\bsession-contract\.md\b"
            r"|\borchestration_audit\.py\b"
            r"|\bLLM-Orchestrator\b"
        ),
    ),
    (
        "workflow_command_injection",
        re.compile(
            r"::(?:set-output|add-mask|stop-commands|save-state)\b"
            r"|\$\{\{\s*(?:secrets|vars)\."
        ),
    ),
    (
        "private_owner_repo_reference",
        re.compile(
            r"(?i)github\.com/nikolaykazakovvs-ux/"
            r"(?!golden-breeze-releases(?=[/#?\"'\s<>)]|$))[A-Za-z0-9._-]+"
        ),
    ),
    (
        "releases_latest_link",
        re.compile(
            r'(?:href|src)\s*=\s*["\'][^"\']*/releases/latest\b'
            r"|\]\([^)\s]*/releases/latest\b"
        ),
    ),
)

FORBIDDEN_ARGV_FLAGS: frozenset[str] = frozenset(
    {
        "--token",
        "--github-token",
        "--app-token",
        "--pat",
        "--private-key",
        "--secret",
        "--password",
    }
)

SENSITIVE_ENV_PREFIXES: tuple[str, ...] = (
    "SHOWCASE_",
    "GITHUB_TOKEN",
    "GH_TOKEN",
    "ACTIONS_ID_TOKEN",
    "ACTIONS_RUNTIME_TOKEN",
)
SENSITIVE_ENV_SUFFIXES: tuple[str, ...] = (
    "_TOKEN",
    "_SECRET",
    "_PRIVATE_KEY",
    "_PASSWORD",
    "_CREDENTIAL",
    "_API_KEY",
)

GRAPHQL_INSPECT_REPO = """
query InspectShowcaseState($owner: String!, $name: String!, $branchRef: String!) {
  repository(owner: $owner, name: $name) {
    id
    mainRef: ref(qualifiedName: "refs/heads/main") {
      target {
        ... on Commit {
          oid
          tree {
            oid
          }
        }
      }
    }
    branchRef: ref(qualifiedName: $branchRef) {
      target {
        ... on Commit {
          oid
          tree {
            oid
          }
          parents(first: 2) {
            totalCount
            nodes {
              oid
            }
          }
          signature {
            isValid
            wasSignedByGitHub
            state
          }
        }
      }
    }
  }
}
""".strip()

GRAPHQL_CREATE_REF = """
mutation CreateShowcaseBranch($input: CreateRefInput!) {
  createRef(input: $input) {
    ref {
      name
      target {
        ... on Commit {
          oid
        }
      }
    }
  }
}
""".strip()

GRAPHQL_CREATE_COMMIT = """
mutation CreateShowcaseCommit($input: CreateCommitOnBranchInput!) {
  createCommitOnBranch(input: $input) {
    commit {
      oid
      url
      tree {
        oid
      }
      parents(first: 2) {
        totalCount
        nodes {
          oid
        }
      }
      signature {
        isValid
        wasSignedByGitHub
        state
      }
    }
  }
}
""".strip()


class ShowcasePublishError(RuntimeError):
    """Structured fail-closed error with normalized code and redacted message."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.detail = message
        super().__init__(f"[{code}] {message}")


class TransientTransportError(ShowcasePublishError):
    """Uncertain network/5xx transport failure where server state must be read first."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        self.status_code = status_code
        super().__init__("TRANSIENT_TRANSPORT", message)


class ApiStatusError(ShowcasePublishError):
    """Deterministic non-2xx HTTP response from GitHub API."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        super().__init__(code, message)


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: Mapping[str, str]
    body: bytes

    def json(self) -> Any:
        try:
            return json.loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ShowcasePublishError(
                "INVALID_API_JSON",
                f"Response with HTTP {self.status} did not contain valid UTF-8 JSON",
            ) from exc


class HttpTransport(Protocol):
    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
        timeout: float = 30.0,
    ) -> HttpResponse: ...


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Prevents credentialed or cross-origin redirects."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        raise urllib.error.HTTPError(
            req.full_url,
            code,
            f"Redirects are disabled for security ({code})",
            headers,
            fp,
        )


class _SafePublicPagesRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allows only same-host HTTPS (or loopback test) redirects without auth."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        orig = urllib.parse.urlsplit(req.full_url)
        target = urllib.parse.urlsplit(
            urllib.parse.urljoin(req.full_url, newurl)
        )
        if (target.scheme, target.hostname, target.port) != (
            orig.scheme,
            orig.hostname,
            orig.port,
        ):
            raise urllib.error.HTTPError(
                req.full_url,
                code,
                "Cross-origin redirect rejected during Pages check",
                headers,
                fp,
            )
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is not None:
            new_req.headers.pop("Authorization", None)
            new_req.unredirected_hdrs.pop("Authorization", None)
        return new_req


class UrllibTransport:
    """Stdlib HTTP transport isolating credentialed API calls from public Pages GETs."""

    def __init__(self, *, secrets_to_redact: tuple[str, ...] = ()) -> None:
        self._secrets = tuple(s for s in secrets_to_redact if s)
        self._api_opener = urllib.request.build_opener(_NoRedirectHandler())
        self._public_opener = urllib.request.build_opener(
            _SafePublicPagesRedirectHandler()
        )

    def _redact(self, text: str) -> str:
        return redact_secrets(text, extra_secrets=self._secrets)

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        body: bytes | None = None,
        timeout: float = 30.0,
    ) -> HttpResponse:
        hdrs = dict(headers or {})
        has_auth = any(k.lower() == "authorization" for k in hdrs)
        opener = self._api_opener if has_auth else self._public_opener
        req = urllib.request.Request(
            url=url, data=body, headers=hdrs, method=method.upper()
        )
        try:
            with opener.open(req, timeout=timeout) as resp:
                status = int(resp.status)
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                raw = _read_bounded_body(resp, resp_headers)
                return HttpResponse(
                    status=status, headers=resp_headers, body=raw
                )
        except urllib.error.HTTPError as exc:
            status = int(exc.code)
            resp_headers = (
                {k.lower(): v for k, v in exc.headers.items()}
                if exc.headers is not None
                else {}
            )
            try:
                err_body = (
                    _read_bounded_body(exc, resp_headers)
                    if exc.fp is not None
                    else b""
                )
            except Exception:
                err_body = b""
            if status in (502, 503, 504):
                raise TransientTransportError(
                    self._redact(
                        f"HTTP {status} from {method.upper()} {_safe_url_label(url)}"
                    ),
                    status_code=status,
                ) from None
            return HttpResponse(
                status=status, headers=resp_headers, body=err_body
            )
        except (
            TimeoutError,
            urllib.error.URLError,
            http.client.HTTPException,
            OSError,
        ) as exc:
            raise TransientTransportError(
                self._redact(
                    f"Transport error during {method.upper()} "
                    f"{_safe_url_label(url)}: {type(exc).__name__}"
                )
            ) from None


def _read_bounded_body(stream: Any, headers: Mapping[str, str]) -> bytes:
    raw = stream.read(MAX_HTTP_BODY_BYTES + 1)
    if len(raw) > MAX_HTTP_BODY_BYTES:
        raise ShowcasePublishError(
            "HTTP_RESPONSE_TOO_LARGE",
            f"HTTP response exceeded {MAX_HTTP_BODY_BYTES} bytes limit",
        )
    encoding = headers.get("content-encoding", "").strip().lower()
    if encoding in ("gzip", "x-gzip"):
        decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
        out = decomp.decompress(raw, MAX_HTTP_BODY_BYTES + 1)
        out += decomp.flush()
        if len(out) > MAX_HTTP_BODY_BYTES or decomp.unconsumed_tail:
            raise ShowcasePublishError(
                "HTTP_GZIP_TOO_LARGE",
                f"Decompressed gzip response exceeded {MAX_HTTP_BODY_BYTES} bytes",
            )
        return out
    return raw


def _safe_url_label(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    host = parsed.hostname or ""
    port = f":{parsed.port}" if parsed.port else ""
    return f"{parsed.scheme}://{host}{port}{parsed.path}"


def redact_secrets(
    text: str, *, extra_secrets: tuple[str, ...] | list[str] = ()
) -> str:
    """Scrubs known secret formats and explicit runtime token values from text."""
    out = text
    for secret in extra_secrets:
        if secret:
            out = out.replace(secret, "[REDACTED]")
            b64_secret = base64.b64encode(secret.encode("utf-8")).decode("ascii")
            if len(b64_secret) >= 8:
                out = out.replace(b64_secret, "[REDACTED]")
    for _label, pattern in SECRET_VALUE_PATTERNS:
        out = pattern.sub("[REDACTED]", out)
    return out


def assert_argv_free_of_secrets(argv: list[str] | tuple[str, ...]) -> None:
    """Rejects forbidden secret flags, URL credentials, or raw secret tokens in argv."""
    for arg in argv:
        flag_name = arg.split("=", 1)[0].strip().lower()
        if flag_name in FORBIDDEN_ARGV_FLAGS:
            raise ShowcasePublishError(
                "SECRET_IN_ARGV_FORBIDDEN",
                f"Passing credentials via CLI argument '{flag_name}' is prohibited",
            )
        for label, pattern in SECRET_VALUE_PATTERNS:
            if pattern.search(arg):
                raise ShowcasePublishError(
                    "SECRET_DETECTED_IN_ARGV",
                    f"CLI arguments contain prohibited {label} material",
                )
        if "://" in arg:
            parsed = urllib.parse.urlsplit(arg)
            if parsed.username or parsed.password:
                raise ShowcasePublishError(
                    "CREDENTIALS_IN_URL_FORBIDDEN",
                    "URLs with embedded userinfo credentials are prohibited",
                )
            if parsed.query:
                q_lower = parsed.query.lower()
                if any(
                    tok in q_lower
                    for tok in ("token=", "key=", "secret=", "password=", "sig=")
                ):
                    raise ShowcasePublishError(
                        "SECRET_QUERY_IN_URL_FORBIDDEN",
                        "URLs with credential query parameters are prohibited",
                    )


def validate_endpoint_url(
    url: str,
    *,
    kind: str,
    allow_loopback_http: bool = False,
) -> str:
    """Validates API, GraphQL, or GitHub Pages endpoint URLs against policy."""
    cleaned = url.strip().rstrip("/")
    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.username or parsed.password:
        raise ShowcasePublishError(
            "CREDENTIALS_IN_URL_FORBIDDEN",
            f"{kind} URL must not embed credentials",
        )
    if parsed.query or parsed.fragment:
        raise ShowcasePublishError(
            "INVALID_ENDPOINT_URL",
            f"{kind} URL must not include query or fragment components",
        )
    host = (parsed.hostname or "").lower()
    is_loopback = host in ("127.0.0.1", "::1")
    if is_loopback and allow_loopback_http and parsed.scheme == "http":
        return cleaned

    if parsed.scheme != "https":
        raise ShowcasePublishError(
            "INSECURE_ENDPOINT_URL",
            f"{kind} URL must use HTTPS (got '{parsed.scheme}')",
        )

    if kind in ("api", "graphql"):
        if host != "api.github.com" or parsed.port not in (None, 443):
            raise ShowcasePublishError(
                "UNTRUSTED_API_HOST",
                f"{kind} host must be 'api.github.com' (got '{host}')",
            )
        if kind == "graphql" and parsed.path != "/graphql":
            raise ShowcasePublishError(
                "UNTRUSTED_GRAPHQL_PATH",
                f"GraphQL path must be '/graphql' (got '{parsed.path}')",
            )
    elif kind == "pages":
        expected_host = f"{CANONICAL_OWNER}.github.io"
        expected_prefix = f"/{CANONICAL_REPO_NAME}"
        if host != expected_host or parsed.port not in (None, 443):
            raise ShowcasePublishError(
                "UNTRUSTED_PAGES_HOST",
                f"Pages host must be '{expected_host}' (got '{host}')",
            )
        if parsed.path != expected_prefix:
            raise ShowcasePublishError(
                "UNTRUSTED_PAGES_PATH",
                f"Pages path must be '{expected_prefix}' (got '{parsed.path}')",
            )
    else:
        raise ValueError(f"Unknown endpoint kind: {kind}")
    return cleaned


def validate_repository_identity(
    repo: str,
    *,
    env: Mapping[str, str] | None = None,
) -> tuple[str, str]:
    """Ensures execution targets only nikolaykazakovvs-ux/golden-breeze-releases."""
    if repo != CANONICAL_REPO:
        raise ShowcasePublishError(
            "FORBIDDEN_REPOSITORY",
            f"Cloud showcase delivery is restricted to '{CANONICAL_REPO}'",
        )
    active_env = os.environ if env is None else env
    env_repo = active_env.get("GITHUB_REPOSITORY", "").strip()
    if env_repo and env_repo != CANONICAL_REPO:
        raise ShowcasePublishError(
            "FORBIDDEN_GITHUB_REPOSITORY_ENV",
            f"GITHUB_REPOSITORY='{env_repo}' does not match '{CANONICAL_REPO}'",
        )
    event_name = active_env.get("GITHUB_EVENT_NAME", "").strip().lower()
    if event_name in ("pull_request", "pull_request_target") or (
        event_name and active_env.get("GITHUB_REF") != "refs/heads/main"
    ):
        raise ShowcasePublishError(
            "FORBIDDEN_TRIGGER_EVENT",
            f"Event '{event_name}' is prohibited to prevent fork/untrusted ref mixing",
        )
    owner, name = repo.split("/", 1)
    return owner, name


def sanitized_subprocess_env(
    base_env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Builds a minimal child environment stripped of tokens, keys, and secrets."""
    src = os.environ if base_env is None else base_env
    clean: dict[str, str] = {}
    for key, val in src.items():
        upper = key.upper()
        if any(upper.startswith(pref) for pref in SENSITIVE_ENV_PREFIXES):
            continue
        if any(upper.endswith(suf) for suf in SENSITIVE_ENV_SUFFIXES):
            continue
        if upper in ("INPUT_PRIVATE-KEY", "INPUT_APP-ID", "INPUT_CLIENT-ID"):
            continue
        clean[key] = val
    clean["PYTHONDONTWRITEBYTECODE"] = "1"
    clean["GIT_TERMINAL_PROMPT"] = "0"
    return clean


def git_blob_oid(data: bytes) -> str:
    """Computes Git SHA-1 blob OID without touching the Git object store."""
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def compute_git_tree_oid(entries: Mapping[str, tuple[str, str]]) -> str:
    """Computes exact Git root tree SHA-1 from path -> (mode, blob_oid) in memory."""
    root: dict[str, Any] = {}
    for rel_path, (mode, blob_oid) in entries.items():
        if not rel_path or rel_path.startswith("/") or "\\" in rel_path:
            raise ShowcasePublishError(
                "INVALID_TREE_PATH",
                f"Invalid relative Git tree path: '{rel_path}'",
            )
        if not RE_SHA1.fullmatch(blob_oid):
            raise ShowcasePublishError(
                "INVALID_BLOB_OID",
                f"Invalid Git blob OID for '{rel_path}': '{blob_oid}'",
            )
        parts = rel_path.split("/")
        node = root
        for segment in parts[:-1]:
            if not segment or segment in (".", ".."):
                raise ShowcasePublishError(
                    "INVALID_TREE_SEGMENT",
                    f"Invalid path segment in '{rel_path}'",
                )
            existing = node.get(segment)
            if existing is not None and not isinstance(existing, dict):
                raise ShowcasePublishError(
                    "TREE_PATH_COLLISION",
                    f"File/directory collision at '{segment}' in '{rel_path}'",
                )
            node = node.setdefault(segment, {})
        leaf = parts[-1]
        if not leaf or leaf in (".", "..") or leaf in node:
            raise ShowcasePublishError(
                "INVALID_TREE_LEAF",
                f"Invalid or duplicate leaf in '{rel_path}'",
            )
        node[leaf] = (mode, blob_oid)

    def _hash_dir(directory: dict[str, Any]) -> str:
        sortable: list[tuple[bytes, str, str, str]] = []
        for name, item in directory.items():
            if isinstance(item, dict):
                sub_oid = _hash_dir(item)
                sort_key = f"{name}/".encode("utf-8")
                sortable.append((sort_key, "40000", name, sub_oid))
            else:
                mode_raw, oid_hex = item
                mode_norm = mode_raw.lstrip("0") or "0"
                sort_key = name.encode("utf-8")
                sortable.append((sort_key, mode_norm, name, oid_hex))
        sortable.sort(key=lambda entry: entry[0])
        body = bytearray()
        for _key, mode_norm, name, oid_hex in sortable:
            body.extend(f"{mode_norm} {name}\0".encode("utf-8"))
            body.extend(bytes.fromhex(oid_hex))
        header = f"tree {len(body)}\0".encode("ascii")
        return hashlib.sha1(header + body).hexdigest()

    return _hash_dir(root)


def scan_text_for_prohibited_content(label: str, content: str) -> None:
    """Fails closed if text contains secret material, local paths, or agent leaks."""
    for kind, pattern in SECRET_VALUE_PATTERNS:
        if pattern.search(content):
            raise ShowcasePublishError(
                "PROHIBITED_SECRET_CONTENT",
                f"Detected prohibited '{kind}' pattern in '{label}'",
            )
    for kind, pattern in FORBIDDEN_CONTENT_PATTERNS:
        if pattern.search(content):
            raise ShowcasePublishError(
                "PROHIBITED_SHOWCASE_CONTENT",
                f"Detected prohibited '{kind}' pattern in '{label}'",
            )


def expected_installer_filename(platform: str, version: str) -> str:
    if platform == "win-x64":
        return f"GoldenBreeze-FirstInstall-{version}.exe"
    if platform in ("mac-arm64", "mac-x64"):
        return f"GoldenBreeze-FirstInstall-{version}-{platform}.dmg"
    raise ShowcasePublishError(
        "UNSUPPORTED_PLATFORM", f"Unsupported platform key '{platform}'"
    )


def validate_release_metadata_file(path: pathlib.Path) -> dict[str, Any]:
    """Validates `showcase_release.py --output PATH` JSON structure and safety."""
    if not path.is_file() or path.is_symlink():
        raise ShowcasePublishError(
            "RELEASE_JSON_MISSING",
            f"Release metadata JSON file does not exist or is a symlink: '{path.name}'",
        )
    try:
        raw_text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ShowcasePublishError(
            "RELEASE_JSON_ENCODING",
            "Release metadata JSON is not valid UTF-8",
        ) from exc

    scan_text_for_prohibited_content(path.name, raw_text)

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ShowcasePublishError(
            "RELEASE_JSON_INVALID",
            f"Release metadata file is not valid JSON: line {exc.lineno}",
        ) from exc

    if not isinstance(payload, dict):
        raise ShowcasePublishError(
            "RELEASE_JSON_SCHEMA",
            "Release metadata root must be a JSON object",
        )
    platforms = payload.get("platforms")
    if not isinstance(platforms, dict):
        raise ShowcasePublishError(
            "RELEASE_JSON_SCHEMA",
            "Release metadata must contain a 'platforms' object",
        )

    for platform_key, entry in platforms.items():
        if platform_key not in ALLOWED_PLATFORMS:
            raise ShowcasePublishError(
                "RELEASE_JSON_UNKNOWN_PLATFORM",
                f"Unknown platform '{platform_key}' in release metadata",
            )
        if entry is None:
            continue
        if not isinstance(entry, dict):
            raise ShowcasePublishError(
                "RELEASE_JSON_SCHEMA",
                f"Platform entry '{platform_key}' must be an object",
            )
        tag = entry.get("tag")
        filename = entry.get("filename")
        size = entry.get("size")
        sha256_val = entry.get("sha256")
        published_at = entry.get("published_at")

        if not isinstance(tag, str):
            raise ShowcasePublishError(
                "RELEASE_JSON_TAG_INVALID",
                f"Platform '{platform_key}' missing string 'tag'",
            )
        tag_match = RE_RELEASE_TAG.fullmatch(tag)
        if tag_match is None:
            raise ShowcasePublishError(
                "RELEASE_JSON_TAG_INVALID",
                f"Platform '{platform_key}' has invalid tag format '{tag}'",
            )
        version = tag_match.group("version")
        exp_filename = expected_installer_filename(platform_key, version)
        if filename != exp_filename:
            raise ShowcasePublishError(
                "RELEASE_JSON_FILENAME_MISMATCH",
                f"Platform '{platform_key}' filename '{filename}' != '{exp_filename}'",
            )
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise ShowcasePublishError(
                "RELEASE_JSON_SIZE_INVALID",
                f"Platform '{platform_key}' has invalid positive integer 'size'",
            )
        if not isinstance(sha256_val, str) or not RE_HEX64_ANYCASE.fullmatch(
            sha256_val
        ):
            raise ShowcasePublishError(
                "RELEASE_JSON_SHA256_INVALID",
                f"Platform '{platform_key}' has invalid 64-hex 'sha256'",
            )
        if not isinstance(published_at, str) or not RE_ISO_UTC.fullmatch(
            published_at
        ):
            raise ShowcasePublishError(
                "RELEASE_JSON_TIMESTAMP_INVALID",
                f"Platform '{platform_key}' has invalid UTC ISO-8601 'published_at'",
            )
    return payload


def _run_readonly_cmd(
    args: list[str],
    *,
    cwd: pathlib.Path,
    stdin_bytes: bytes | None = None,
    timeout: float = 60.0,
    error_code: str = "COMMAND_FAILED",
) -> bytes:
    try:
        completed = subprocess.run(
            args,
            cwd=str(cwd),
            input=stdin_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=sanitized_subprocess_env(),
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ShowcasePublishError(
            f"{error_code}_TIMEOUT",
            f"Command '{args[0]}' timed out after {timeout:.1f}s",
        ) from exc
    except OSError as exc:
        raise ShowcasePublishError(
            f"{error_code}_EXEC",
            f"Failed to execute '{args[0]}': {type(exc).__name__}",
        ) from exc

    if completed.returncode != 0:
        stderr_preview = redact_secrets(
            completed.stderr.decode("utf-8", errors="replace").strip()
        )
        stdout_preview = redact_secrets(
            completed.stdout.decode("utf-8", errors="replace").strip()
        )
        summary = stderr_preview or stdout_preview or f"exit {completed.returncode}"
        if len(summary) > 600:
            summary = summary[:600] + "..."
        raise ShowcasePublishError(
            error_code,
            f"Command '{args[0]}' failed (exit {completed.returncode}): {summary}",
        )
    return completed.stdout


def _parse_porcelain_v1_z(raw: bytes) -> list[tuple[str, str, str | None]]:
    """Parses `git status --porcelain=v1 -z` records into (xy, path, orig_path)."""
    tokens = raw.split(b"\0")
    records: list[tuple[str, str, str | None]] = []
    idx = 0
    while idx < len(tokens):
        entry = tokens[idx]
        idx += 1
        if not entry:
            continue
        if len(entry) < 4 or entry[2:3] != b" ":
            raise ShowcasePublishError(
                "GIT_STATUS_PARSE_ERROR",
                "Unexpected record format in git status --porcelain=v1 -z",
            )
        xy = entry[:2].decode("ascii", errors="replace")
        path = entry[3:].decode("utf-8", errors="strict")
        orig_path: str | None = None
        if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
            if idx >= len(tokens) or not tokens[idx]:
                raise ShowcasePublishError(
                    "GIT_STATUS_PARSE_ERROR",
                    f"Missing rename source path for '{path}' in git status",
                )
            orig_path = tokens[idx].decode("utf-8", errors="strict")
            idx += 1
        records.append((xy, path, orig_path))
    return records


def _assert_clean_allowed_worktree(repo_root: pathlib.Path) -> None:
    raw = _run_readonly_cmd(
        [
            "git",
            "--no-optional-locks",  # Do not refresh the index while checking a proposed tree.
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
        ],
        cwd=repo_root,
        error_code="GIT_STATUS_FAILED",
    )
    for xy, path, orig_path in _parse_porcelain_v1_z(raw):
        index_state, worktree_state = xy[0], xy[1]
        if xy == "??":
            raise ShowcasePublishError(
                "FOREIGN_UNTRACKED_FILE",
                f"Untracked file prohibited in showcase workspace: '{path}'",
            )
        if xy == "!!":
            raise ShowcasePublishError(
                "UNEXPECTED_IGNORED_STATUS",
                f"Unexpected ignored entry reported in git status: '{path}'",
            )
        if index_state != " ":
            raise ShowcasePublishError(
                "STAGED_INDEX_FORBIDDEN",
                f"Staged Git index changes are prohibited ('{xy}' on '{path}')",
            )
        if orig_path is not None:
            raise ShowcasePublishError(
                "RENAME_FORBIDDEN",
                f"File renames/copies are prohibited ('{orig_path}' -> '{path}')",
            )
        if path not in ALLOWED_SHOWCASE_SET:
            raise ShowcasePublishError(
                "FORBIDDEN_PATH_MODIFIED",
                f"Modification outside allowed showcase files is prohibited: '{path}'",
            )
        if worktree_state != "M":
            raise ShowcasePublishError(
                "FORBIDDEN_WORKTREE_STATE",
                f"Only in-place modifications (' M') are allowed on '{path}', got '{xy}'",
            )


def _assert_no_symlink_components(
    repo_root: pathlib.Path, rel_path: str
) -> pathlib.Path:
    cur = repo_root
    for part in rel_path.split("/"):
        cur = cur / part
        if cur.is_symlink():
            raise ShowcasePublishError(
                "SYMLINK_FORBIDDEN",
                f"Symlink prohibited in showcase path '{rel_path}'",
            )
    if not cur.is_file():
        raise ShowcasePublishError(
            "SHOWCASE_FILE_MISSING",
            f"Required showcase file is missing: '{rel_path}'",
        )
    return cur


def _read_head_tree_entries(
    repo_root: pathlib.Path,
) -> dict[str, tuple[str, str]]:
    raw = _run_readonly_cmd(
        ["git", "ls-tree", "-r", "-z", "--full-tree", "HEAD"],
        cwd=repo_root,
        error_code="GIT_LS_TREE_FAILED",
    )
    entries: dict[str, tuple[str, str]] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        meta, path_b = record.split(b"\t", 1)
        mode_b, obj_type_b, oid_b = meta.split(b" ")
        if obj_type_b != b"blob":
            raise ShowcasePublishError(
                "UNSUPPORTED_GIT_OBJECT",
                f"Non-blob Git entry '{obj_type_b.decode('ascii', 'replace')}' in HEAD tree is unsupported",
            )
        rel_path = path_b.decode("utf-8")
        mode = mode_b.decode("ascii")
        oid = oid_b.decode("ascii")
        entries[rel_path] = (mode, oid)
    return entries


def _read_head_blobs_batch(
    repo_root: pathlib.Path, path_to_oid: Mapping[str, str]
) -> dict[str, bytes]:
    ordered_paths = list(path_to_oid.keys())
    stdin_payload = "".join(f"{path_to_oid[p]}\n" for p in ordered_paths).encode(
        "ascii"
    )
    raw = _run_readonly_cmd(
        ["git", "cat-file", "--batch"],
        cwd=repo_root,
        stdin_bytes=stdin_payload,
        error_code="GIT_CAT_FILE_FAILED",
    )
    out: dict[str, bytes] = {}
    offset = 0
    for rel_path in ordered_paths:
        expected_oid = path_to_oid[rel_path]
        nl = raw.find(b"\n", offset)
        if nl < 0:
            raise ShowcasePublishError(
                "GIT_CAT_FILE_PARSE",
                f"Truncated git cat-file header for '{rel_path}'",
            )
        header_parts = raw[offset:nl].decode("ascii", errors="replace").split(" ")
        if (
            len(header_parts) != 3
            or header_parts[0] != expected_oid
            or header_parts[1] != "blob"
        ):
            raise ShowcasePublishError(
                "GIT_CAT_FILE_PARSE",
                f"Unexpected git cat-file header for '{rel_path}'",
            )
        size = int(header_parts[2])
        body_start = nl + 1
        body_end = body_start + size
        if body_end + 1 > len(raw) or raw[body_end : body_end + 1] != b"\n":
            raise ShowcasePublishError(
                "GIT_CAT_FILE_PARSE",
                f"Truncated git cat-file blob payload for '{rel_path}'",
            )
        out[rel_path] = raw[body_start:body_end]
        offset = body_end + 1
    if offset != len(raw):
        raise ShowcasePublishError(
            "GIT_CAT_FILE_PARSE",
            "Trailing unexpected bytes in git cat-file --batch output",
        )
    return out


@dataclass(frozen=True)
class VerificationResult:
    repo: str
    base_oid: str
    head_tree_oid: str
    expected_tree_oid: str
    delta_digest: str
    has_delta: bool
    changed_paths: tuple[str, ...]
    changed_blob_oids: dict[str, str]
    changed_contents: dict[str, bytes]
    canonical_showcase_files: dict[str, bytes]
    has_verified_approved_snapshot: bool

    def to_manifest_dict(self) -> dict[str, Any]:
        return {
            "repository": self.repo,
            "base_oid": self.base_oid,
            "head_tree_oid": self.head_tree_oid,
            "expected_tree_oid": self.expected_tree_oid,
            "delta_digest": self.delta_digest,
            "has_delta": self.has_delta,
            "changed_count": len(self.changed_paths),
            "changed_paths": list(self.changed_paths),
            "changed_blob_oids": dict(self.changed_blob_oids),
        }


def compute_delta_digest(
    *,
    base_oid: str,
    expected_tree_oid: str,
    changed_blob_oids: Mapping[str, str],
) -> str:
    canonical = json.dumps(
        {
            "base_oid": base_oid,
            "expected_tree_oid": expected_tree_oid,
            "changed_blob_oids": {
                k: changed_blob_oids[k] for k in sorted(changed_blob_oids)
            },
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def run_showcase_static_checks(repo_root: pathlib.Path) -> None:
    """Runs `python tools/check_bilingual.py` and `node --check docs/app.js`."""
    check_script = repo_root / "tools" / "check_bilingual.py"
    if not check_script.is_file() or check_script.is_symlink():
        raise ShowcasePublishError(
            "CHECK_BILINGUAL_MISSING",
            "Required verifier 'tools/check_bilingual.py' is missing",
        )
    app_js = repo_root / "docs" / "app.js"
    if not app_js.is_file() or app_js.is_symlink():
        raise ShowcasePublishError(
            "DOCS_APP_JS_MISSING",
            "Required client script 'docs/app.js' is missing",
        )
    _run_readonly_cmd(
        [sys.executable, "-B", str(check_script), str(repo_root)],
        cwd=repo_root,
        timeout=60.0,
        error_code="CHECK_BILINGUAL_FAILED",
    )
    node_exe = shutil.which("node")
    if not node_exe:
        raise ShowcasePublishError(
            "NODE_RUNTIME_MISSING",
            "Node.js executable ('node') is required for 'node --check docs/app.js'",
        )
    _run_readonly_cmd(
        [node_exe, "--check", str(app_js)],
        cwd=repo_root,
        timeout=30.0,
        error_code="NODE_CHECK_FAILED",
    )


def verify_workspace(
    repo_root: pathlib.Path,
    *,
    expected_repo: str = CANONICAL_REPO,
    release_json_path: pathlib.Path | None = None,
    expect_base_oid: str | None = None,
    expect_tree_oid: str | None = None,
    expect_delta_digest: str | None = None,
    expect_has_delta: bool | None = None,
    run_static_checks: bool = True,
    env: Mapping[str, str] | None = None,
) -> VerificationResult:
    """Performs full read-only workspace, content, parity, and exact Git tree verification."""
    validate_repository_identity(expected_repo, env=env)
    resolved_root = repo_root.resolve()
    if not resolved_root.is_dir():
        raise ShowcasePublishError(
            "REPO_ROOT_MISSING",
            "Repository root directory does not exist",
        )

    inside = (
        _run_readonly_cmd(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=resolved_root,
            error_code="GIT_WORKTREE_INVALID",
        )
        .decode("ascii", errors="replace")
        .strip()
    )
    if inside != "true":
        raise ShowcasePublishError(
            "GIT_WORKTREE_INVALID",
            "Target directory is not inside a Git working tree",
        )

    base_oid = (
        _run_readonly_cmd(
            ["git", "rev-parse", "--verify", "HEAD^{commit}"],
            cwd=resolved_root,
            error_code="GIT_HEAD_INVALID",
        )
        .decode("ascii", errors="replace")
        .strip()
    )
    if not RE_SHA1.fullmatch(base_oid):
        raise ShowcasePublishError(
            "GIT_HEAD_INVALID", f"Invalid HEAD commit OID: '{base_oid}'"
        )

    head_tree_oid = (
        _run_readonly_cmd(
            ["git", "rev-parse", "--verify", "HEAD^{tree}"],
            cwd=resolved_root,
            error_code="GIT_HEAD_TREE_INVALID",
        )
        .decode("ascii", errors="replace")
        .strip()
    )
    if not RE_SHA1.fullmatch(head_tree_oid):
        raise ShowcasePublishError(
            "GIT_HEAD_TREE_INVALID",
            f"Invalid HEAD tree OID: '{head_tree_oid}'",
        )

    if expect_base_oid is not None:
        if not RE_SHA1.fullmatch(expect_base_oid):
            raise ShowcasePublishError(
                "EXPECT_BASE_OID_INVALID",
                "Expected base OID must be a 40-character lowercase hex SHA-1",
            )
        if base_oid != expect_base_oid:
            raise ShowcasePublishError(
                "BASE_OID_MISMATCH",
                f"Checked-out HEAD '{base_oid}' != expected '{expect_base_oid}'",
            )

    _assert_clean_allowed_worktree(resolved_root)

    if release_json_path is not None:
        validate_release_metadata_file(release_json_path)

    head_entries = _read_head_tree_entries(resolved_root)
    if compute_git_tree_oid(head_entries) != head_tree_oid:
        raise ShowcasePublishError(
            "HEAD_TREE_RECONSTRUCTION_MISMATCH",
            "In-memory Merkle tree reconstruction of HEAD did not match Git HEAD^{tree}",
        )

    head_allowed_oids: dict[str, str] = {}
    for rel_path in ALLOWED_SHOWCASE_PATHS:
        entry = head_entries.get(rel_path)
        if entry is None:
            raise ShowcasePublishError(
                "HEAD_SHOWCASE_FILE_MISSING",
                f"Required showcase file '{rel_path}' is missing from HEAD tree",
            )
        mode, blob_oid = entry
        if mode != "100644":
            raise ShowcasePublishError(
                "FORBIDDEN_FILE_MODE",
                f"Showcase file '{rel_path}' must have mode 100644 in Git, got '{mode}'",
            )
        head_allowed_oids[rel_path] = blob_oid

    head_blobs = _read_head_blobs_batch(resolved_root, head_allowed_oids)

    canonical_files: dict[str, bytes] = {}
    changed_contents: dict[str, bytes] = {}
    changed_blob_oids: dict[str, str] = {}
    updated_tree_entries = dict(head_entries)

    for rel_path in ALLOWED_SHOWCASE_PATHS:
        file_path = _assert_no_symlink_components(resolved_root, rel_path)
        raw_disk_bytes = file_path.read_bytes()
        if not raw_disk_bytes:
            raise ShowcasePublishError(
                "EMPTY_SHOWCASE_FILE",
                f"Showcase file '{rel_path}' must not be empty",
            )
        if b"\0" in raw_disk_bytes:
            raise ShowcasePublishError(
                "BINARY_SHOWCASE_FILE_FORBIDDEN",
                f"Showcase file '{rel_path}' contains NUL bytes",
            )
        try:
            decoded_text = raw_disk_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ShowcasePublishError(
                "INVALID_UTF8_SHOWCASE_FILE",
                f"Showcase file '{rel_path}' is not valid UTF-8",
            ) from exc

        scan_text_for_prohibited_content(rel_path, decoded_text)

        head_blob = head_blobs[rel_path]
        if b"\r\n" not in head_blob:
            canonical_bytes = raw_disk_bytes.replace(b"\r\n", b"\n")
        else:
            canonical_bytes = raw_disk_bytes
        canonical_files[rel_path] = canonical_bytes

        new_oid = git_blob_oid(canonical_bytes)
        if new_oid != head_allowed_oids[rel_path]:
            changed_contents[rel_path] = canonical_bytes
            changed_blob_oids[rel_path] = new_oid
            updated_tree_entries[rel_path] = ("100644", new_oid)

    export_key_entry = head_entries.get(EXPORT_KEY_REL_PATH)
    trusted_pub_bytes: bytes | None = None
    if export_key_entry is not None:
        key_mode, key_oid = export_key_entry
        if key_mode != "100644":
            raise ShowcasePublishError(
                "FORBIDDEN_FILE_MODE",
                f"Export key '{EXPORT_KEY_REL_PATH}' must have mode 100644 in Git, got '{key_mode}'",
            )
        key_blob = _read_head_blobs_batch(
            resolved_root, {EXPORT_KEY_REL_PATH: key_oid}
        )[EXPORT_KEY_REL_PATH]
        try:
            trusted_pub_bytes = parse_export_public_key_bytes(key_blob)
        except ShowcaseInputError as exc:
            raise ShowcasePublishError(
                f"APPROVED_{exc.code}", exc.detail
            ) from None

    approved_bytes = canonical_files[APPROVED_REL_PATH]
    try:
        verify_approved_transition_bytes(
            base_approved_bytes=head_blobs[APPROVED_REL_PATH],
            candidate_approved_bytes=approved_bytes,
            public_key_bytes=trusted_pub_bytes,
        )
    except ShowcaseInputError as exc:
        raise ShowcasePublishError(
            f"APPROVED_{exc.code}", exc.detail
        ) from None

    if run_static_checks:
        run_showcase_static_checks(resolved_root)
        _assert_clean_allowed_worktree(resolved_root)

    expected_tree_oid = compute_git_tree_oid(updated_tree_entries)
    changed_paths = tuple(
        p for p in ALLOWED_SHOWCASE_PATHS if p in changed_blob_oids
    )
    has_delta = len(changed_paths) > 0
    if has_delta and expected_tree_oid == head_tree_oid:
        raise ShowcasePublishError(
            "TREE_DELTA_INVARIANT_BROKEN",
            "Changed blobs detected but root tree OID remained identical",
        )
    if not has_delta and expected_tree_oid != head_tree_oid:
        raise ShowcasePublishError(
            "TREE_NODELTA_INVARIANT_BROKEN",
            "No changed blobs detected but root tree OID differed from HEAD",
        )

    delta_digest = compute_delta_digest(
        base_oid=base_oid,
        expected_tree_oid=expected_tree_oid,
        changed_blob_oids=changed_blob_oids,
    )

    if expect_tree_oid is not None:
        if not RE_SHA1.fullmatch(expect_tree_oid):
            raise ShowcasePublishError(
                "EXPECT_TREE_OID_INVALID",
                "Expected tree OID must be a 40-character lowercase hex SHA-1",
            )
        if expected_tree_oid != expect_tree_oid:
            raise ShowcasePublishError(
                "TREE_OID_MISMATCH",
                f"Reproduced Git tree '{expected_tree_oid}' != expected '{expect_tree_oid}'",
            )

    if expect_delta_digest is not None:
        if not RE_SHA256.fullmatch(expect_delta_digest):
            raise ShowcasePublishError(
                "EXPECT_DELTA_DIGEST_INVALID",
                "Expected delta digest must be a 64-character lowercase hex SHA-256",
            )
        if delta_digest != expect_delta_digest:
            raise ShowcasePublishError(
                "DELTA_DIGEST_MISMATCH",
                f"Reproduced delta digest '{delta_digest}' != expected '{expect_delta_digest}'",
            )

    if expect_has_delta is not None and has_delta != expect_has_delta:
        raise ShowcasePublishError(
            "HAS_DELTA_MISMATCH",
            f"Reproduced has_delta={has_delta} != expected {expect_has_delta}",
        )

    return VerificationResult(
        repo=expected_repo,
        base_oid=base_oid,
        head_tree_oid=head_tree_oid,
        expected_tree_oid=expected_tree_oid,
        delta_digest=delta_digest,
        has_delta=has_delta,
        changed_paths=changed_paths,
        changed_blob_oids=changed_blob_oids,
        changed_contents=changed_contents,
        canonical_showcase_files=canonical_files,
        # Verification accepts the canonical empty store without a signature.
        has_verified_approved_snapshot=approved_bytes.strip() != b"{}",
    )


def write_github_outputs(
    output_path: pathlib.Path, values: Mapping[str, str]
) -> None:
    """Appends validated single-line key=value entries to $GITHUB_OUTPUT safely."""
    lines: list[str] = []
    for key, val in values.items():
        if not RE_SAFE_OUTPUT_KEY.fullmatch(key):
            raise ShowcasePublishError(
                "INVALID_GITHUB_OUTPUT_KEY",
                f"Unsafe GitHub Actions output key '{key}'",
            )
        if not RE_SAFE_OUTPUT_VAL.fullmatch(val):
            raise ShowcasePublishError(
                "INVALID_GITHUB_OUTPUT_VALUE",
                f"Unsafe value characters for GitHub Actions output '{key}'",
            )
        lines.append(f"{key}={val}\n")
    with output_path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.writelines(lines)


def assert_valid_github_signed_commit(
    commit_obj: Mapping[str, Any] | None,
    *,
    expected_parent_oid: str,
    expected_tree_oid: str,
    context: str,
) -> str:
    """Verifies single parent, exact Git tree OID, and valid GitHub server signature."""
    if not isinstance(commit_obj, Mapping):
        raise ShowcasePublishError(
            "COMMIT_MISSING",
            f"{context}: commit object is missing",
        )
    oid = commit_obj.get("oid")
    if not isinstance(oid, str) or not RE_SHA1.fullmatch(oid):
        raise ShowcasePublishError(
            "COMMIT_OID_INVALID",
            f"{context}: commit OID is missing or invalid",
        )

    parents = commit_obj.get("parents")
    if not isinstance(parents, Mapping):
        raise ShowcasePublishError(
            "COMMIT_PARENTS_MISSING",
            f"{context}: commit '{oid}' missing parents metadata",
        )
    total_count = parents.get("totalCount")
    parent_nodes = parents.get("nodes")
    if (
        total_count != 1
        or not isinstance(parent_nodes, list)
        or len(parent_nodes) != 1
        or not isinstance(parent_nodes[0], Mapping)
    ):
        raise ShowcasePublishError(
            "COMMIT_PARENT_COUNT_INVALID",
            f"{context}: commit '{oid}' must have exactly 1 parent (got {total_count})",
        )
    actual_parent = parent_nodes[0].get("oid")
    if actual_parent != expected_parent_oid:
        raise ShowcasePublishError(
            "COMMIT_PARENT_MISMATCH",
            f"{context}: commit '{oid}' parent '{actual_parent}' != '{expected_parent_oid}'",
        )

    tree = commit_obj.get("tree")
    actual_tree = tree.get("oid") if isinstance(tree, Mapping) else None
    if actual_tree != expected_tree_oid:
        raise ShowcasePublishError(
            "COMMIT_TREE_MISMATCH",
            f"{context}: commit '{oid}' tree '{actual_tree}' != '{expected_tree_oid}'",
        )

    signature = commit_obj.get("signature")
    if not isinstance(signature, Mapping):
        raise ShowcasePublishError(
            "COMMIT_UNSIGNED",
            f"{context}: commit '{oid}' has no cryptographic signature",
        )
    is_valid = signature.get("isValid")
    signed_by_github = signature.get("wasSignedByGitHub")
    sig_state = signature.get("state")
    if (
        is_valid is not True
        or signed_by_github is not True
        or sig_state != "VALID"
    ):
        raise ShowcasePublishError(
            "COMMIT_SIGNATURE_INVALID",
            f"{context}: commit '{oid}' failed GitHub signature check "
            f"(isValid={is_valid!r}, wasSignedByGitHub={signed_by_github!r}, state={sig_state!r})",
        )
    return oid


@dataclass(frozen=True)
class RemoteRepoSnapshot:
    repo_id: str
    main_oid: str
    main_tree_oid: str
    branch_commit: dict[str, Any] | None


class GitHubAppClient:
    """Minimal REST + GraphQL GitHub API client with strict secret redaction."""

    def __init__(
        self,
        *,
        owner: str,
        repo_name: str,
        token: str,
        checks_token: str | None = None,
        api_url: str = CANONICAL_API_URL,
        graphql_url: str = CANONICAL_GRAPHQL_URL,
        transport: HttpTransport | None = None,
        allow_loopback_http: bool = False,
    ) -> None:
        if not token or not token.strip():
            raise ShowcasePublishError(
                "APP_TOKEN_MISSING",
                "GitHub App installation token is empty or missing",
            )
        self.owner = owner
        self.repo_name = repo_name
        self.full_repo = f"{owner}/{repo_name}"
        validate_repository_identity(self.full_repo, env={})
        self._token = token.strip()
        self._checks_token = checks_token.strip() if checks_token else self._token
        self._secrets = (self._token, self._checks_token)
        self.api_url = validate_endpoint_url(
            api_url, kind="api", allow_loopback_http=allow_loopback_http
        )
        self.graphql_url = validate_endpoint_url(
            graphql_url, kind="graphql", allow_loopback_http=allow_loopback_http
        )
        self._transport: HttpTransport = transport or UrllibTransport(
            secrets_to_redact=self._secrets
        )

    def _headers(self, *, content_type: str | None = None) -> dict[str, str]:
        hdrs = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "GoldenBreeze-ShowcasePublisher/1.0",
        }
        if content_type is not None:
            hdrs["Content-Type"] = content_type
        return hdrs

    def rest(
        self,
        method: str,
        path: str,
        *,
        query: Mapping[str, str | int] | None = None,
        json_body: Mapping[str, Any] | None = None,
        expected_statuses: tuple[int, ...] = (200,),
        timeout: float = 30.0,
        read_checks: bool = False,
    ) -> HttpResponse:
        if not path.startswith("/"):
            raise ValueError(f"REST path must start with '/': {path}")
        url = f"{self.api_url}{path}"
        if query:
            encoded = urllib.parse.urlencode(
                [(str(k), str(v)) for k, v in query.items()]
            )
            url = f"{url}?{encoded}"
        payload_bytes: bytes | None = None
        content_type: str | None = None
        if json_body is not None:
            payload_bytes = json.dumps(
                json_body, separators=(",", ":")
            ).encode("utf-8")
            content_type = "application/json; charset=utf-8"

        headers = self._headers(content_type=content_type)
        if read_checks:
            headers["Authorization"] = f"Bearer {self._checks_token}"
        resp = self._transport.request(
            method,
            url,
            headers=headers,
            body=payload_bytes,
            timeout=timeout,
        )
        if resp.status not in expected_statuses:
            msg = self._extract_error_message(resp)
            raise ApiStatusError(
                resp.status,
                f"GITHUB_REST_HTTP_{resp.status}",
                f"{method.upper()} {path} returned HTTP {resp.status}: {msg}",
            )
        return resp

    def graphql(
        self,
        query: str,
        variables: Mapping[str, Any],
        *,
        timeout: float = 30.0,
    ) -> dict[str, Any]:
        body = json.dumps(
            {"query": query, "variables": dict(variables)},
            separators=(",", ":"),
        ).encode("utf-8")
        resp = self._transport.request(
            "POST",
            self.graphql_url,
            headers=self._headers(content_type="application/json; charset=utf-8"),
            body=body,
            timeout=timeout,
        )
        if resp.status != 200:
            msg = self._extract_error_message(resp)
            raise ApiStatusError(
                resp.status,
                f"GITHUB_GRAPHQL_HTTP_{resp.status}",
                f"GraphQL request returned HTTP {resp.status}: {msg}",
            )
        payload = resp.json()
        if not isinstance(payload, dict):
            raise ShowcasePublishError(
                "GRAPHQL_INVALID_PAYLOAD",
                "GraphQL response root must be a JSON object",
            )
        errors = payload.get("errors")
        if errors:
            summarized = redact_secrets(
                json.dumps(errors, ensure_ascii=False)[:500],
                extra_secrets=self._secrets,
            )
            raise ShowcasePublishError(
                "GRAPHQL_EXECUTION_ERROR",
                f"GraphQL returned errors: {summarized}",
            )
        data = payload.get("data")
        if not isinstance(data, dict):
            raise ShowcasePublishError(
                "GRAPHQL_DATA_MISSING",
                "GraphQL response missing 'data' object",
            )
        return data

    def _extract_error_message(self, resp: HttpResponse) -> str:
        text = resp.body.decode("utf-8", errors="replace").strip()
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict) and isinstance(
                parsed.get("message"), str
            ):
                text = parsed["message"]
        except json.JSONDecodeError:
            pass
        text = redact_secrets(text, extra_secrets=self._secrets)
        return text[:400] if len(text) > 400 else (text or "no details")

    def inspect_repo_state(self, branch_name: str, *, timeout: float = 30.0) -> RemoteRepoSnapshot:
        data = self.graphql(
            GRAPHQL_INSPECT_REPO,
            {
                "owner": self.owner,
                "name": self.repo_name,
                "branchRef": f"refs/heads/{branch_name}",
            },
            timeout=timeout,
        )
        repo_obj = data.get("repository")
        if not isinstance(repo_obj, dict) or not isinstance(
            repo_obj.get("id"), str
        ):
            raise ShowcasePublishError(
                "GRAPHQL_REPO_NOT_FOUND",
                f"Repository '{self.full_repo}' not accessible via GraphQL",
            )
        main_ref = repo_obj.get("mainRef")
        main_target = (
            main_ref.get("target") if isinstance(main_ref, dict) else None
        )
        main_oid = (
            main_target.get("oid") if isinstance(main_target, dict) else None
        )
        main_tree = (
            main_target.get("tree") if isinstance(main_target, dict) else None
        )
        main_tree_oid = (
            main_tree.get("oid") if isinstance(main_tree, dict) else None
        )
        if (
            not isinstance(main_oid, str)
            or not RE_SHA1.fullmatch(main_oid)
            or not isinstance(main_tree_oid, str)
            or not RE_SHA1.fullmatch(main_tree_oid)
        ):
            raise ShowcasePublishError(
                "REMOTE_MAIN_INVALID",
                "Remote refs/heads/main is missing valid commit/tree OIDs",
            )

        branch_ref = repo_obj.get("branchRef")
        branch_target: dict[str, Any] | None = None
        if isinstance(branch_ref, dict) and isinstance(
            branch_ref.get("target"), dict
        ):
            branch_target = dict(branch_ref["target"])

        return RemoteRepoSnapshot(
            repo_id=repo_obj["id"],
            main_oid=main_oid,
            main_tree_oid=main_tree_oid,
            branch_commit=branch_target,
        )

    def create_branch_ref(
        self, *, repo_id: str, branch_name: str, oid: str
    ) -> None:
        self.graphql(
            GRAPHQL_CREATE_REF,
            {
                "input": {
                    "repositoryId": repo_id,
                    "name": f"refs/heads/{branch_name}",
                    "oid": oid,
                }
            },
        )

    def create_commit_on_branch(
        self,
        *,
        branch_name: str,
        expected_head_oid: str,
        headline: str,
        body: str,
        changed_contents: Mapping[str, bytes],
    ) -> dict[str, Any]:
        additions = []
        for rel_path in sorted(changed_contents):
            if rel_path not in ALLOWED_SHOWCASE_SET:
                raise ShowcasePublishError(
                    "FORBIDDEN_PATH_IN_COMMIT",
                    f"Attempted to commit non-allowlisted path '{rel_path}'",
                )
            additions.append(
                {
                    "path": rel_path,
                    "contents": base64.b64encode(
                        changed_contents[rel_path]
                    ).decode("ascii"),
                }
            )
        if not additions:
            raise ShowcasePublishError(
                "EMPTY_COMMIT_ADDITIONS",
                "Refusing to call createCommitOnBranch with zero file changes",
            )

        data = self.graphql(
            GRAPHQL_CREATE_COMMIT,
            {
                "input": {
                    "branch": {
                        "repositoryNameWithOwner": self.full_repo,
                        "branchName": branch_name,
                    },
                    "expectedHeadOid": expected_head_oid,
                    "message": {
                        "headline": headline,
                        "body": body,
                    },
                    "fileChanges": {
                        "additions": additions,
                        "deletions": [],
                    },
                }
            },
        )
        payload = data.get("createCommitOnBranch")
        commit = payload.get("commit") if isinstance(payload, dict) else None
        if not isinstance(commit, dict):
            raise ShowcasePublishError(
                "CREATE_COMMIT_EMPTY_RESULT",
                "GraphQL createCommitOnBranch did not return a commit object",
            )
        return commit

    def list_open_pulls(self) -> list[dict[str, Any]]:
        pulls = []
        for page in range(1, 11):
            resp = self.rest(
                "GET",
                f"/repos/{self.owner}/{self.repo_name}/pulls",
                query={"state": "open", "base": CANONICAL_BASE_BRANCH,
                       "per_page": 100, "page": page},
            )
            batch = resp.json()
            if not isinstance(batch, list) or not all(isinstance(pull, dict) for pull in batch):
                raise ShowcasePublishError("INVALID_PULLS_RESPONSE", "Expected a JSON list of open pull requests")
            pulls.extend(batch)
            if len(batch) < 100:
                return pulls
        raise ShowcasePublishError("INCOMPLETE_PULLS", "Could not read every open pull request within the page limit")

    def create_pull_request(
        self, *, branch_name: str, title: str, body: str
    ) -> dict[str, Any]:
        resp = self.rest(
            "POST",
            f"/repos/{self.owner}/{self.repo_name}/pulls",
            json_body={
                "title": title,
                "head": branch_name,
                "base": CANONICAL_BASE_BRANCH,
                "body": body,
                "maintainer_can_modify": False,
            },
            expected_statuses=(201,),
        )
        pr = resp.json()
        if not isinstance(pr, dict) or not isinstance(pr.get("number"), int):
            raise ShowcasePublishError(
                "INVALID_PR_CREATE_RESPONSE",
                "POST /pulls did not return a valid pull request object",
            )
        return pr

    def get_pull_request(self, pr_number: int, *, timeout: float = 30.0) -> dict[str, Any]:
        resp = self.rest(
            "GET",
            f"/repos/{self.owner}/{self.repo_name}/pulls/{pr_number}",
            timeout=timeout,
        )
        pr = resp.json()
        if not isinstance(pr, dict):
            raise ShowcasePublishError(
                "INVALID_PR_RESPONSE",
                f"GET /pulls/{pr_number} did not return a JSON object",
            )
        return pr

    def list_pull_request_files(self, pr_number: int) -> list[dict[str, Any]]:
        resp = self.rest(
            "GET",
            f"/repos/{self.owner}/{self.repo_name}/pulls/{pr_number}/files",
            query={"per_page": 100},
        )
        files = resp.json()
        if not isinstance(files, list) or not all(isinstance(file, dict) for file in files):
            raise ShowcasePublishError(
                "INVALID_PR_FILES_RESPONSE",
                f"GET /pulls/{pr_number}/files did not return a JSON list",
            )
        return files

    def main_descends_from(self, parent_oid: str, main_oid: str) -> bool:
        resp = self.rest(
            "GET",
            f"/repos/{self.owner}/{self.repo_name}/compare/{parent_oid}...{main_oid}",
            query={"per_page": 1},
        )
        comparison = resp.json()
        merge_base = comparison.get("merge_base_commit") if isinstance(comparison, dict) else None
        return (isinstance(merge_base, dict) and merge_base.get("sha") == parent_oid
                and comparison.get("status") == "ahead")

    def close_pull_request(self, pr_number: int) -> None:
        self.rest(
            "PATCH",
            f"/repos/{self.owner}/{self.repo_name}/pulls/{pr_number}",
            json_body={"state": "closed"},
        )

    def list_check_runs(self, commit_oid: str, *, timeout: float = 30.0) -> list[dict[str, Any]]:
        resp = self.rest(
            "GET",
            f"/repos/{self.owner}/{self.repo_name}/commits/{commit_oid}/check-runs",
            query={"per_page": 100, "filter": "latest"},
            timeout=timeout,
            read_checks=True,
        )
        payload = resp.json()
        runs = payload.get("check_runs") if isinstance(payload, dict) else None
        if (not isinstance(runs, list) or payload.get("total_count") != len(runs)
                or not all(isinstance(run, dict) for run in runs)):
            raise ShowcasePublishError("INCOMPLETE_CHECKS", "Incomplete check run response")
        return runs

    def merge_pull_request(
        self,
        *,
        pr_number: int,
        expected_head_sha: str,
        merge_method: str = "merge",
    ) -> dict[str, Any]:
        resp = self.rest(
            "PUT",
            f"/repos/{self.owner}/{self.repo_name}/pulls/{pr_number}/merge",
            json_body={
                "sha": expected_head_sha,
                "merge_method": merge_method,
            },
            expected_statuses=(200,),
        )
        data = resp.json()
        if not isinstance(data, dict) or data.get("merged") is not True:
            raise ShowcasePublishError(
                "PR_NOT_MERGED",
                f"PUT /pulls/{pr_number}/merge returned 200 without merged=true",
            )
        return data


def _is_same_repo_pr(pr: Mapping[str, Any], full_repo: str) -> bool:
    head = pr.get("head")
    base = pr.get("base")
    if not isinstance(head, Mapping) or not isinstance(base, Mapping):
        return False
    head_repo = head.get("repo")
    base_repo = base.get("repo")
    if not isinstance(head_repo, Mapping) or not isinstance(base_repo, Mapping):
        return False
    return (
        head_repo.get("full_name") == full_repo
        and base_repo.get("full_name") == full_repo
        and base.get("ref") == CANONICAL_BASE_BRANCH
    )


def _publication_pulls(
    client: GitHubAppClient, verification: VerificationResult
) -> list[dict[str, Any]]:
    """Do not adopt or close an unrelated human release-notes PR.

    Only a verified signed input may proceed alongside separate editorial work.
    Keep competing generated branches and incomplete file lists fail-closed.
    """
    pulls = client.list_open_pulls()
    if not verification.has_verified_approved_snapshot:
        return pulls
    relevant = []
    for pr in pulls:
        ref = (pr.get("head") or {}).get("ref", "")
        if (_is_same_repo_pr(pr, client.full_repo)
                and (pr.get("user") or {}).get("type") == "User"
                and isinstance(ref, str) and ref.startswith("docs/showcase-notes-")):
            files = client.list_pull_request_files(_pr_number(pr))
            edited = {entry.get("filename") for entry in files}
            if (len(files) < 100 and "showcase/releases.json" in edited
                    and edited <= (ALLOWED_SHOWCASE_SET - {APPROVED_REL_PATH}) | {"showcase/releases.json"}
                    and all(entry.get("status") == "modified" for entry in files)):
                continue
        relevant.append(pr)
    return relevant


def _find_open_showcase_prs(
    pulls: list[dict[str, Any]], *, full_repo: str, target_branch: str
) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    matching: list[dict[str, Any]] = []
    other_showcase: list[dict[str, Any]] = []
    for pr in pulls:
        head = pr.get("head")
        head_ref = head.get("ref") if isinstance(head, Mapping) else None
        if not isinstance(head_ref, str) or not head_ref.startswith(
            SHOWCASE_BRANCH_PREFIX
        ):
            continue
        if not _is_same_repo_pr(pr, full_repo):
            continue
        if head_ref == target_branch:
            matching.append(pr)
        else:
            other_showcase.append(pr)
    if len(matching) > 1:
        raise ShowcasePublishError(
            "DUPLICATE_SHOWCASE_PRS_DETECTED",
            f"Multiple open PRs found for branch '{target_branch}'",
        )
    return (matching[0] if matching else None), other_showcase


def _showcase_branch(tree_oid: str, base_oid: str | None = None) -> str:
    suffix = f"-{base_oid}" if base_oid else ""
    return f"{SHOWCASE_BRANCH_PREFIX}{tree_oid}{suffix}"


def _branch_options(tree_oid: str, base_oid: str) -> tuple[str, ...]:
    """Deterministic recovery names preserve refs left by interrupted branch creation."""
    qualified = _showcase_branch(tree_oid, base_oid)
    return (_showcase_branch(tree_oid), qualified, *(f"{qualified}-retry{i}" for i in range(1, 6)))


def _showcase_pr_body(base_oid: str, tree_oid: str, paths: tuple[str, ...]) -> str:
    return (
        "Automated public storefront synchronization signed by GitHub.\n\n"
        f"- Base `main`: `{base_oid}`\n"
        f"- Verified Git tree: `{tree_oid}`\n"
        f"- Updated files ({len(paths)}): " + ", ".join(f"`{p}`" for p in paths)
    )


def _is_showcase_bot(pr: Mapping[str, Any]) -> bool:
    user = pr.get("user")
    return (
        isinstance(user, Mapping)
        and type(user.get("id")) is int
        and user["id"] == SHOWCASE_BOT_ID
        and user.get("login") == SHOWCASE_BOT_LOGIN
        and user.get("type") == "Bot"
    )


def _pr_number(pr: Mapping[str, Any]) -> int:
    number = pr.get("number")
    if type(number) is not int or number <= 0:
        raise ShowcasePublishError("INVALID_PR_NUMBER", "Missing valid pull request number")
    return number


def _assert_pr_identity(
    pr: Mapping[str, Any], *, full_repo: str, number: int, branch: str,
    head_oid: str, base_oid: str, state: str = "open",
) -> None:
    if not _is_showcase_bot(pr):
        raise ShowcasePublishError("PR_AUTHOR_INVALID", f"PR #{number} author is not the Showcase App bot")
    if not _is_same_repo_pr(pr, full_repo) or _pr_number(pr) != number:
        raise ShowcasePublishError("PR_REPO_IDENTITY_INVALID", f"Unexpected repository or number for PR #{number}")
    if pr.get("state") != state or pr.get("draft") is not False or pr.get("merged") is not False:
        raise ShowcasePublishError("PR_STATE_INVALID", f"PR #{number} must be {state}, non-draft and unmerged")
    if pr["head"].get("ref") != branch or pr["head"].get("sha") != head_oid:
        raise ShowcasePublishError("PR_HEAD_SHA_MISMATCH", f"PR #{number} no longer points to {branch} at {head_oid}")
    if pr["base"].get("sha") != base_oid:
        raise ShowcasePublishError("PR_BASE_SHA_MISMATCH", f"PR #{number} no longer targets main at {base_oid}")


def _validate_stale_pr(
    client: GitHubAppClient, pr: Mapping[str, Any], base_oid: str, new_tree: str,
) -> tuple[int, str, str, str]:
    number = _pr_number(pr)
    if not _is_showcase_bot(pr):
        raise ShowcasePublishError("EXISTING_SHOWCASE_PR_OPEN", f"PR #{number} belongs to a different or unknown author")
    branch, head_oid = pr["head"].get("ref"), pr["head"].get("sha")
    current = client.get_pull_request(number)
    _assert_pr_identity(current, full_repo=client.full_repo, number=number,
                        branch=branch, head_oid=head_oid, base_oid=base_oid)
    body = current.get("body")
    manifest = re.match(
        r"Automated public storefront synchronization signed by GitHub\.\n\n"
        r"- Base `main`: `([0-9a-f]{40})`\n- Verified Git tree: `([0-9a-f]{40})`\n",
        body if isinstance(body, str) else "",
    )
    if not manifest or current.get("title") != SHOWCASE_PR_TITLE:
        raise ShowcasePublishError("STALE_PR_PROVENANCE_INVALID", f"PR #{number} lacks the publisher's manifest")
    old_base, tree_oid = manifest.groups()
    if branch not in _branch_options(tree_oid, old_base):
        raise ShowcasePublishError("STALE_PR_PROVENANCE_INVALID", f"PR #{number} branch does not match its manifest")
    snapshot = client.inspect_repo_state(branch)
    if snapshot.main_oid != base_oid:
        raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved during stale PR validation")
    actual_head = assert_valid_github_signed_commit(
        snapshot.branch_commit, expected_parent_oid=old_base,
        expected_tree_oid=tree_oid, context=f"stale PR #{number}",
    )
    if actual_head != head_oid:
        raise ShowcasePublishError("PR_HEAD_SHA_MISMATCH", f"PR #{number} branch changed during stale validation")
    if old_base == base_oid:
        if tree_oid == new_tree:
            raise ShowcasePublishError("EXISTING_SHOWCASE_PR_OPEN", f"PR #{number} has the same verified tree")
    elif not client.main_descends_from(old_base, base_oid):
        raise ShowcasePublishError("EXISTING_SHOWCASE_PR_OPEN", f"PR #{number} has no proven older main base")

    paths = set()
    for entry in client.list_pull_request_files(number):
        path = entry.get("filename")
        if (not isinstance(path, str) or path not in ALLOWED_SHOWCASE_SET
                or path in paths or entry.get("status") != "modified"):
            raise ShowcasePublishError("STALE_PR_PROVENANCE_INVALID", f"PR #{number} has unexpected changes")
        paths.add(path)
    ordered_paths = tuple(path for path in ALLOWED_SHOWCASE_PATHS if path in paths)
    if not paths or body != _showcase_pr_body(old_base, tree_oid, ordered_paths):
        raise ShowcasePublishError("STALE_PR_PROVENANCE_INVALID", f"PR #{number} changes do not match its manifest")
    return number, branch, head_oid, body


def _close_stale_pr(
    client: GitHubAppClient, stale: tuple[int, str, str, str], base_oid: str,
) -> None:
    number, branch, head_oid, body = stale
    identity = dict(full_repo=client.full_repo, number=number, branch=branch,
                    head_oid=head_oid, base_oid=base_oid)
    snapshot = client.inspect_repo_state(branch)
    if snapshot.main_oid != base_oid:
        raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved before stale PR closure")
    if (snapshot.branch_commit or {}).get("oid") != head_oid:
        raise ShowcasePublishError("PR_HEAD_SHA_MISMATCH", f"PR #{number} branch changed before closure")
    current = client.get_pull_request(number)
    _assert_pr_identity(current, **identity)
    if current.get("body") != body or current.get("title") != SHOWCASE_PR_TITLE:
        raise ShowcasePublishError("STALE_PR_PROVENANCE_INVALID", f"PR #{number} manifest changed before closure")

    # GitHub's close endpoint has no expected-head argument. Leave the ref
    # untouched and read back the closed, unmerged PR before replacing it.
    try:
        client.close_pull_request(number)
    except TransientTransportError:
        closed = client.get_pull_request(number)
        if closed.get("state") != "closed":
            raise
    else:
        closed = client.get_pull_request(number)
    _assert_pr_identity(closed, state="closed", **identity)
    after = client.inspect_repo_state(branch)
    if after.main_oid != base_oid:
        raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved during stale PR closure")
    if (after.branch_commit or {}).get("oid") != head_oid:
        raise ShowcasePublishError("PR_HEAD_SHA_MISMATCH", f"PR #{number} branch changed during closure")


def build_pages_verification_targets(
    pages_base_url: str,
    *,
    canonical_showcase_files: Mapping[str, bytes],
    changed_paths: tuple[str, ...],
) -> list[tuple[str, str, bytes]]:
    """Builds ordered (url, rel_path, expected_lf_bytes) for 3 locales + changed docs."""
    targets: list[tuple[str, str, bytes]] = []
    seen_paths: set[str] = set()
    for route_suffix, rel_path in MANDATORY_PAGES_LOCALE_ROUTES:
        expected = canonical_showcase_files.get(rel_path)
        if expected is None:
            raise ShowcasePublishError(
                "PAGES_EXPECTED_FILE_MISSING",
                f"Missing canonical bytes for mandatory locale page '{rel_path}'",
            )
        targets.append((f"{pages_base_url}{route_suffix}", rel_path, expected))
        seen_paths.add(rel_path)

    for rel_path in changed_paths:
        if not rel_path.startswith("docs/") or rel_path in seen_paths:
            continue
        sub_path = rel_path.removeprefix("docs/")
        expected = canonical_showcase_files[rel_path]
        targets.append((f"{pages_base_url}/{sub_path}", rel_path, expected))
        seen_paths.add(rel_path)
    return targets


def verify_pages_delivery(
    *,
    pages_base_url: str,
    canonical_showcase_files: Mapping[str, bytes],
    changed_paths: tuple[str, ...],
    transport: HttpTransport | None = None,
    timeout_seconds: float = 300.0,
    poll_interval_seconds: float = 5.0,
    max_attempts: int = 45,
    allow_loopback_http: bool = False,
    clock: Callable[[], float] = time.monotonic,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Bounded verification that GitHub Pages serves final `main` across RU/UK/EN + changed docs."""
    if timeout_seconds <= 0 or max_attempts < 1 or poll_interval_seconds < 0:
        raise ShowcasePublishError(
            "INVALID_PAGES_WAIT_BOUNDS",
            "Pages verification timeout and max_attempts must be positive and finite",
        )
    validated_base = validate_endpoint_url(
        pages_base_url, kind="pages", allow_loopback_http=allow_loopback_http
    )
    targets = build_pages_verification_targets(
        validated_base,
        canonical_showcase_files=canonical_showcase_files,
        changed_paths=changed_paths,
    )
    http_client = transport or UrllibTransport()

    start_time = clock()
    deadline = start_time + timeout_seconds
    last_mismatches: dict[str, str] = {}

    for attempt in range(1, max_attempts + 1):
        mismatches: dict[str, str] = {}
        for url, rel_path, expected_bytes in targets:
            try:
                resp = http_client.request(
                    "GET",
                    url,
                    headers={
                        "Cache-Control": "no-cache, max-age=0",
                        "Pragma": "no-cache",
                        "Accept-Encoding": "identity",
                        "User-Agent": "GoldenBreeze-ShowcaseVerifier/1.0",
                    },
                    timeout=min(15.0, max(1.0, timeout_seconds)),
                )
            except TransientTransportError as exc:
                mismatches[rel_path] = exc.detail
                continue

            if resp.status != 200:
                mismatches[rel_path] = f"HTTP {resp.status}"
                continue

            normalized_served = resp.body.replace(b"\r\n", b"\n")
            if normalized_served != expected_bytes:
                served_sha = hashlib.sha256(normalized_served).hexdigest()[:12]
                exp_sha = hashlib.sha256(expected_bytes).hexdigest()[:12]
                mismatches[rel_path] = (
                    f"content mismatch (served_sha256={served_sha}, expected_sha256={exp_sha})"
                )

        if not mismatches:
            return {
                "pages_verified": True,
                "attempts": attempt,
                "elapsed_seconds": round(max(0.0, clock() - start_time), 3),
                "verified_urls": [url for url, _rel, _exp in targets],
                "verified_paths": [rel for _url, rel, _exp in targets],
            }

        last_mismatches = mismatches
        now = clock()
        if attempt >= max_attempts or now >= deadline:
            break
        sleep_for = min(poll_interval_seconds, max(0.0, deadline - now))
        if sleep_for > 0:
            sleeper(sleep_for)

    mismatch_summary = "; ".join(
        f"{k}: {v}" for k, v in sorted(last_mismatches.items())
    )
    raise ShowcasePublishError(
        "PAGES_DELIVERY_UNCONFIRMED",
        f"GitHub Pages did not serve expected content within bounded wait "
        f"(max_attempts={max_attempts}, timeout={timeout_seconds}s): {mismatch_summary}",
    )


@dataclass(frozen=True)
class PublishReceipt:
    status: str
    repository: str
    base_oid: str
    expected_tree_oid: str
    delta_digest: str
    has_delta: bool
    branch_name: str | None
    commit_oid: str | None
    pr_number: int | None
    merge_commit_oid: str | None
    changed_paths: tuple[str, ...]
    pages_verification: dict[str, Any] | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "repository": self.repository,
            "base_oid": self.base_oid,
            "expected_tree_oid": self.expected_tree_oid,
            "delta_digest": self.delta_digest,
            "has_delta": self.has_delta,
            "branch_name": self.branch_name,
            "commit_oid": self.commit_oid,
            "pr_number": self.pr_number,
            "merge_commit_oid": self.merge_commit_oid,
            "changed_paths": list(self.changed_paths),
            "pages_verification": self.pages_verification,
        }


def _verify_pr_before_merge(
    client: GitHubAppClient,
    *,
    pr_number: int,
    branch_name: str,
    base_oid: str,
    commit_oid: str,
    expected_tree_oid: str,
    changed_blob_oids: Mapping[str, str],
    timeout_seconds: float,
    poll_interval_seconds: float,
    max_attempts: int,
    clock: Callable[[], float],
    sleeper: Callable[[float], None],
) -> None:
    """Independent pre-merge verification of remote commit signature, PR diff, and checks."""
    snap = client.inspect_repo_state(branch_name)
    if snap.main_oid != base_oid:
        raise ShowcasePublishError(
            "REMOTE_MAIN_MOVED_PRE_MERGE",
            f"Remote main moved from '{base_oid}' to '{snap.main_oid}' before merge",
        )
    verified_oid = assert_valid_github_signed_commit(
        snap.branch_commit,
        expected_parent_oid=base_oid,
        expected_tree_oid=expected_tree_oid,
        context="pre-merge branch check",
    )
    if verified_oid != commit_oid:
        raise ShowcasePublishError(
            "BRANCH_HEAD_CHANGED_PRE_MERGE",
            f"Branch '{branch_name}' head '{verified_oid}' != verified '{commit_oid}'",
        )

    pr_files = client.list_pull_request_files(pr_number)
    if len(pr_files) != len(changed_blob_oids):
        raise ShowcasePublishError(
            "PR_FILE_COUNT_MISMATCH",
            f"PR #{pr_number} touches {len(pr_files)} files, expected {len(changed_blob_oids)}",
        )
    seen_files: set[str] = set()
    for file_entry in pr_files:
        fname = file_entry.get("filename")
        fstatus = file_entry.get("status")
        fsha = file_entry.get("sha")
        if (
            not isinstance(fname, str)
            or fname not in ALLOWED_SHOWCASE_SET
            or fname not in changed_blob_oids
            or fname in seen_files
        ):
            raise ShowcasePublishError(
                "PR_FORBIDDEN_FILE",
                f"PR #{pr_number} contains unexpected file '{fname}'",
            )
        if fstatus != "modified":
            raise ShowcasePublishError(
                "PR_FORBIDDEN_FILE_STATUS",
                f"PR #{pr_number} file '{fname}' has disallowed status '{fstatus}'",
            )
        if fsha != changed_blob_oids[fname]:
            raise ShowcasePublishError(
                "PR_FILE_BLOB_MISMATCH",
                f"PR #{pr_number} file '{fname}' blob '{fsha}' != '{changed_blob_oids[fname]}'",
            )
        seen_files.add(fname)

    deadline = clock() + max(0.1, timeout_seconds)
    for attempt in range(1, max(1, max_attempts) + 1):
        remaining = deadline - clock()
        if remaining <= 0:
            break
        pr = client.get_pull_request(pr_number, timeout=min(30.0, remaining))
        identity = dict(full_repo=client.full_repo, number=pr_number, branch=branch_name,
                        head_oid=commit_oid, base_oid=base_oid)
        _assert_pr_identity(pr, **identity)
        remaining = deadline - clock()
        if remaining <= 0:
            break
        check_runs = client.list_check_runs(commit_oid, timeout=min(30.0, remaining))
        pending_checks = not any(
            run.get("name") == REQUIRED_SHOWCASE_CHECK and (run.get("app") or {}).get("id") == 15368
            for run in check_runs
        )
        for run in check_runs:
            status = run.get("status")
            conclusion = run.get("conclusion")
            name = str(run.get("name") or "check")
            if status != "completed":
                pending_checks = True
            elif (conclusion not in ("success", "neutral", "skipped")
                  or (name == REQUIRED_SHOWCASE_CHECK and conclusion != "success")):
                raise ShowcasePublishError(
                    "PR_CHECK_RUN_FAILED",
                    f"Check run '{name}' on '{commit_oid}' concluded with '{conclusion}'",
                )

        mergeable = pr.get("mergeable")
        mergeable_state = str(pr.get("mergeable_state") or "").lower()
        if mergeable is False or mergeable_state == "dirty":
            raise ShowcasePublishError(
                "PR_NOT_MERGEABLE",
                f"PR #{pr_number} is not mergeable (mergeable={mergeable!r}, state='{mergeable_state}')",
            )

        computing_mergeability = mergeable is None or mergeable_state in (
            "unknown",
            "checking",
        )
        if mergeable is True and mergeable_state == "clean" and not pending_checks:
            remaining = deadline - clock()
            if remaining <= 0:
                break
            latest = client.inspect_repo_state(branch_name, timeout=min(30.0, remaining))
            if latest.main_oid != base_oid:
                raise ShowcasePublishError("REMOTE_MAIN_MOVED_PRE_MERGE", "Remote main moved while waiting for checks")
            if (latest.branch_commit or {}).get("oid") != commit_oid:
                raise ShowcasePublishError("BRANCH_HEAD_CHANGED_PRE_MERGE", "Showcase branch moved while waiting for checks")
            remaining = deadline - clock()
            if remaining <= 0:
                break
            latest_pr = client.get_pull_request(pr_number, timeout=min(30.0, remaining))
            _assert_pr_identity(latest_pr, **identity)
            if latest_pr.get("mergeable") is True and latest_pr.get("mergeable_state") == "clean":
                return
        if not computing_mergeability and mergeable_state == "behind":
            raise ShowcasePublishError("REMOTE_MAIN_MOVED_PRE_MERGE", f"PR #{pr_number} is behind main")

        now = clock()
        if attempt >= max_attempts or now >= deadline:
            break
        sleep_for = min(poll_interval_seconds, max(0.0, deadline - now))
        if sleep_for > 0:
            sleeper(sleep_for)

    raise ShowcasePublishError(
        "PR_READINESS_TIMEOUT",
        f"PR #{pr_number} mergeability or check runs remained pending past bounded wait",
    )


def _read_after_write(
    client: GitHubAppClient,
    branch_name: str,
    base_oid: str,
    sleeper: Callable[[float], None],
    *,
    signing: bool = False,
    merged: bool = False,
) -> RemoteRepoSnapshot:
    """After a GitHub mutation, a replica may briefly report the previous ref.

    Retry only reads of the known pre-write state. Any other head or base is
    returned immediately for the caller's exact identity and tree checks.
    """
    for delay in (0, 1, 2, 4, 8):
        if delay:
            sleeper(delay)
        snapshot = client.inspect_repo_state(branch_name)
        if snapshot.main_oid != base_oid:
            return snapshot
        if merged:
            continue
        oid = (snapshot.branch_commit or {}).get("oid")
        if oid is not None and (not signing or oid != base_oid):
            return snapshot
    return snapshot


def publish_showcase(
    repo_root: pathlib.Path,
    *,
    repo: str = CANONICAL_REPO,
    release_json_path: pathlib.Path | None = None,
    expect_base_oid: str | None = None,
    expect_tree_oid: str | None = None,
    expect_delta_digest: str | None = None,
    token: str | None = None,
    token_env: str = DEFAULT_TOKEN_ENV,
    api_url: str = CANONICAL_API_URL,
    graphql_url: str = CANONICAL_GRAPHQL_URL,
    pages_base_url: str = CANONICAL_PAGES_BASE_URL,
    merge_method: str = "merge",
    pr_check_timeout_seconds: float = PR_CHECK_TIMEOUT_SECONDS,
    pr_check_poll_seconds: float = PR_CHECK_POLL_SECONDS,
    pr_check_max_attempts: int = PR_CHECK_MAX_ATTEMPTS,
    pages_timeout_seconds: float = 300.0,
    pages_poll_seconds: float = 5.0,
    pages_max_attempts: int = 45,
    allow_loopback_http: bool = False,
    run_static_checks: bool = True,
    transport: HttpTransport | None = None,
    env: dict[str, str] | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleeper: Callable[[float], None] = time.sleep,
) -> PublishReceipt:
    """Executes guarded showcase delivery when and only when a verified delta exists."""
    if merge_method not in ("merge", "squash", "rebase"):
        raise ShowcasePublishError(
            "INVALID_MERGE_METHOD",
            f"Unsupported merge method '{merge_method}'",
        )
    owner, repo_name = validate_repository_identity(repo, env=env)

    active_env = os.environ if env is None else env
    resolved_token = token
    if resolved_token is None:
        resolved_token = active_env.pop(token_env, "")
    else:
        active_env.pop(token_env, None)
    checks_token = active_env.get("SHOWCASE_CHECKS_TOKEN", "").strip() or None

    verification = verify_workspace(
        repo_root,
        expected_repo=repo,
        release_json_path=release_json_path,
        expect_base_oid=expect_base_oid,
        expect_tree_oid=expect_tree_oid,
        expect_delta_digest=expect_delta_digest,
        run_static_checks=run_static_checks,
        env=active_env,
    )

    if not verification.has_delta:
        return PublishReceipt(
            status="no_delta",
            repository=repo,
            base_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid,
            delta_digest=verification.delta_digest,
            has_delta=False,
            branch_name=None,
            commit_oid=None,
            pr_number=None,
            merge_commit_oid=None,
            changed_paths=(),
            pages_verification=None,
        )

    client = GitHubAppClient(
        owner=owner,
        repo_name=repo_name,
        token=resolved_token,
        checks_token=checks_token,
        api_url=api_url,
        graphql_url=graphql_url,
        transport=transport,
        allow_loopback_http=allow_loopback_http,
    )

    branch_name = _showcase_branch(verification.expected_tree_oid)
    snapshot = client.inspect_repo_state(branch_name)

    if snapshot.main_tree_oid == verification.expected_tree_oid:
        pages_info = verify_pages_delivery(
            pages_base_url=pages_base_url,
            canonical_showcase_files=verification.canonical_showcase_files,
            changed_paths=verification.changed_paths,
            transport=transport,
            timeout_seconds=pages_timeout_seconds,
            poll_interval_seconds=pages_poll_seconds,
            max_attempts=pages_max_attempts,
            allow_loopback_http=allow_loopback_http,
            clock=clock,
            sleeper=sleeper,
        )
        return PublishReceipt(
            status="already_merged_pages_verified",
            repository=repo,
            base_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid,
            delta_digest=verification.delta_digest,
            has_delta=True,
            branch_name=branch_name,
            commit_oid=None,
            pr_number=None,
            merge_commit_oid=snapshot.main_oid,
            changed_paths=verification.changed_paths,
            pages_verification=pages_info,
        )

    if snapshot.main_oid != verification.base_oid:
        raise ShowcasePublishError(
            "REMOTE_MAIN_MOVED",
            f"Remote main '{snapshot.main_oid}' diverged from verified base '{verification.base_oid}'",
        )

    # A newer main can have the same tree as the old base. Keep the old ref
    # intact and use a branch keyed by both the expected tree and the new base.
    open_pulls = _publication_pulls(client, verification)
    variants = _branch_options(verification.expected_tree_oid, verification.base_oid)
    # Reuse a signed candidate with this base, or an unused name. Leave
    # other people's branches and interrupted empty refs untouched.
    # An open recovery PR takes priority even if an earlier name has since
    # become free. Its actual head, signature and author are checked below.
    active_refs = {
        pr["head"].get("ref") for pr in open_pulls if _is_same_repo_pr(pr, repo)
    }
    for name in sorted(variants, key=lambda ref: ref not in active_refs):
        if name != branch_name:
            snapshot = client.inspect_repo_state(name)
            if snapshot.main_oid != verification.base_oid:
                raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved during branch selection")
        branch_name = name
        candidate = snapshot.branch_commit
        if candidate is None:
            break
        if candidate.get("oid") == verification.base_oid:
            continue
        parents = candidate.get("parents") or {}
        if parents.get("nodes") == [{"oid": verification.base_oid}]:
            break
    else:
        raise ShowcasePublishError("UNOWNED_BRANCH_AT_BASE", "All bounded recovery branch names are occupied")
    existing_pr, competing_prs = _find_open_showcase_prs(
        open_pulls, full_repo=repo, target_branch=branch_name
    )
    if existing_pr is not None:
        number = _pr_number(existing_pr)
        existing_head = assert_valid_github_signed_commit(
            snapshot.branch_commit, expected_parent_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid, context="matching showcase PR",
        )
        _assert_pr_identity(
            client.get_pull_request(number), full_repo=repo, number=number,
            branch=branch_name, head_oid=existing_head, base_oid=verification.base_oid,
        )
    stale_prs = [_validate_stale_pr(client, pr, verification.base_oid, verification.expected_tree_oid)
                 for pr in competing_prs]
    for stale in stale_prs:
        _close_stale_pr(client, stale, verification.base_oid)
    if stale_prs or snapshot.branch_commit is None:
        snapshot = client.inspect_repo_state(branch_name)
        if snapshot.main_oid != verification.base_oid:
            raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved after stale PR closure")

    if snapshot.branch_commit is None:
        try:
            client.create_branch_ref(
                repo_id=snapshot.repo_id,
                branch_name=branch_name,
                oid=verification.base_oid,
            )
        except TransientTransportError as exc:
            recovered = _read_after_write(client, branch_name, verification.base_oid, sleeper)
            if (
                recovered.branch_commit is None
                or recovered.branch_commit.get("oid") != verification.base_oid
            ):
                raise ShowcasePublishError(
                    "CREATE_BRANCH_FAILED",
                    f"Failed to create '{branch_name}' at '{verification.base_oid}': {exc.detail}",
                ) from None
        snapshot = _read_after_write(client, branch_name, verification.base_oid, sleeper)
        if snapshot.branch_commit is not None and snapshot.branch_commit.get("oid") != verification.base_oid:
            raise ShowcasePublishError("UNEXPECTED_BRANCH_HEAD", "New branch moved before signing")

    elif snapshot.branch_commit.get("oid") == verification.base_oid:
        raise ShowcasePublishError("UNOWNED_BRANCH_AT_BASE", f"Cannot establish ownership of existing branch '{branch_name}'")

    if snapshot.main_oid != verification.base_oid:
        raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved before the showcase commit")
    if snapshot.branch_commit is None:
        raise ShowcasePublishError(
            "BRANCH_MISSING_AFTER_CREATE",
            f"Branch '{branch_name}' was not visible on remote after creation",
        )

    commit_body = (
        f"Verified storefront update for {repo} "
        f"(tree {verification.expected_tree_oid[:12]}, "
        f"{len(verification.changed_paths)} file(s))."
    )

    branch_oid = snapshot.branch_commit.get("oid")
    if branch_oid == verification.base_oid:
        commit_obj: dict[str, Any] | None = None
        try:
            commit_obj = client.create_commit_on_branch(
                branch_name=branch_name,
                expected_head_oid=verification.base_oid,
                headline=SHOWCASE_PR_TITLE,
                body=commit_body,
                changed_contents=verification.changed_contents,
            )
        except TransientTransportError:
            recovered = _read_after_write(client, branch_name, verification.base_oid, sleeper, signing=True)
            if recovered.main_oid != verification.base_oid:
                raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Main changed during commit recovery")
            rec_commit = recovered.branch_commit
            if rec_commit is not None and rec_commit.get("oid") != verification.base_oid:
                commit_obj = rec_commit
            else:
                raise
        commit_oid = assert_valid_github_signed_commit(
            commit_obj,
            expected_parent_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid,
            context="post-createCommitOnBranch check",
        )
    else:
        commit_oid = assert_valid_github_signed_commit(
            snapshot.branch_commit,
            expected_parent_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid,
            context="existing showcase branch recovery",
        )

    if existing_pr is None:
        refreshed_pulls = _publication_pulls(client, verification)
        existing_pr, competing_prs = _find_open_showcase_prs(
            refreshed_pulls, full_repo=repo, target_branch=branch_name
        )
        if competing_prs:
            raise ShowcasePublishError(
                "EXISTING_SHOWCASE_PR_OPEN",
                "Competing open showcase PR detected before PR creation",
            )

    if existing_pr is None:
        current = _read_after_write(client, branch_name, verification.base_oid, sleeper, signing=True)
        if current.main_oid != verification.base_oid:
            raise ShowcasePublishError("REMOTE_MAIN_MOVED", "Remote main moved before PR creation")
        if (current.branch_commit or {}).get("oid") != commit_oid:
            raise ShowcasePublishError("PR_HEAD_SHA_MISMATCH", "Showcase branch changed before PR creation")
        pr_body = _showcase_pr_body(verification.base_oid, verification.expected_tree_oid,
                                    verification.changed_paths)
        try:
            created_pr = client.create_pull_request(
                branch_name=branch_name,
                title=SHOWCASE_PR_TITLE,
                body=pr_body,
            )
            pr_number = _pr_number(created_pr)
            if not _is_showcase_bot(created_pr):
                raise ShowcasePublishError("PR_AUTHOR_INVALID", f"New PR #{pr_number} author is not the Showcase App bot")
        except (TransientTransportError, ApiStatusError) as exc:
            if isinstance(exc, ApiStatusError) and exc.status_code != 422:
                raise
            recovered_pulls = _publication_pulls(client, verification)
            recovered_pr, competing_prs = _find_open_showcase_prs(
                recovered_pulls, full_repo=repo, target_branch=branch_name
            )
            if recovered_pr is None or competing_prs:
                raise ShowcasePublishError(
                    "CREATE_PR_FAILED",
                    f"Failed to create or recover PR for '{branch_name}': {exc.detail}",
                ) from None
            pr_number = _pr_number(recovered_pr)
    else:
        pr_number = _pr_number(existing_pr)

    _verify_pr_before_merge(
        client,
        pr_number=pr_number,
        branch_name=branch_name,
        base_oid=verification.base_oid,
        commit_oid=commit_oid,
        expected_tree_oid=verification.expected_tree_oid,
        changed_blob_oids=verification.changed_blob_oids,
        timeout_seconds=pr_check_timeout_seconds,
        poll_interval_seconds=pr_check_poll_seconds,
        max_attempts=pr_check_max_attempts,
        clock=clock,
        sleeper=sleeper,
    )

    # A head SHA alone cannot protect against a concurrent base update. Let
    # GitHub enforce freshness atomically, including on a resumed pull request.
    rules = client.rest("GET", f"/repos/{repo}/rules/branches/main").json()
    if not isinstance(rules, list):
        raise ShowcasePublishError("INVALID_RULES_RESPONSE", "Cannot verify branch rules")
    if not any(
        rule.get("type") == "required_status_checks"
        and rule["parameters"].get("strict_required_status_checks_policy") is True
        and any(
            check.get("context") == REQUIRED_SHOWCASE_CHECK and check.get("integration_id") == 15368
            for check in rule["parameters"]["required_status_checks"]
        )
        for rule in rules
    ):
        # The first deployment deliberately leaves the tested PR open until
        # its actual check name and App identity have been confirmed.
        return PublishReceipt(
            status="awaiting_strict_showcase_rule",
            repository=repo,
            base_oid=verification.base_oid,
            expected_tree_oid=verification.expected_tree_oid,
            delta_digest=verification.delta_digest,
            has_delta=True,
            branch_name=branch_name,
            commit_oid=commit_oid,
            pr_number=pr_number,
            merge_commit_oid=None,
            changed_paths=verification.changed_paths,
            pages_verification=None,
        )

    merge_commit_oid: str | None = None
    try:
        merge_data = client.merge_pull_request(
            pr_number=pr_number,
            expected_head_sha=commit_oid,
            merge_method=merge_method,
        )
        raw_merge_sha = merge_data.get("sha")
        if isinstance(raw_merge_sha, str) and RE_SHA1.fullmatch(raw_merge_sha):
            merge_commit_oid = raw_merge_sha
    except TransientTransportError:
        post_pr = client.get_pull_request(pr_number)
        post_snap = _read_after_write(client, branch_name, verification.base_oid, sleeper, merged=True)
        if (
            post_pr.get("merged") is True
            and _is_showcase_bot(post_pr)
            and post_snap.main_tree_oid == verification.expected_tree_oid
        ):
            merge_commit_oid = post_snap.main_oid
        else:
            raise
    except ApiStatusError as exc:
        if exc.status_code in (405, 409):
            raise ShowcasePublishError(
                "MERGE_REJECTED_BY_PROTECTION_OR_SHA",
                f"Merge of PR #{pr_number} at exact SHA '{commit_oid}' rejected "
                f"(HTTP {exc.status_code}): {exc.detail}",
            ) from None
        raise

    final_snap = _read_after_write(client, branch_name, verification.base_oid, sleeper, merged=True)
    if final_snap.main_tree_oid != verification.expected_tree_oid:
        raise ShowcasePublishError(
            "POST_MERGE_MAIN_TREE_MISMATCH",
            f"Merged main tree '{final_snap.main_tree_oid}' != expected '{verification.expected_tree_oid}'",
        )
    if merge_commit_oid is None:
        merge_commit_oid = final_snap.main_oid

    pages_info = verify_pages_delivery(
        pages_base_url=pages_base_url,
        canonical_showcase_files=verification.canonical_showcase_files,
        changed_paths=verification.changed_paths,
        transport=transport,
        timeout_seconds=pages_timeout_seconds,
        poll_interval_seconds=pages_poll_seconds,
        max_attempts=pages_max_attempts,
        allow_loopback_http=allow_loopback_http,
        clock=clock,
        sleeper=sleeper,
    )

    return PublishReceipt(
        status="published_and_verified",
        repository=repo,
        base_oid=verification.base_oid,
        expected_tree_oid=verification.expected_tree_oid,
        delta_digest=verification.delta_digest,
        has_delta=True,
        branch_name=branch_name,
        commit_oid=commit_oid,
        pr_number=pr_number,
        merge_commit_oid=merge_commit_oid,
        changed_paths=verification.changed_paths,
        pages_verification=pages_info,
    )


def _parse_bool_flag(raw: str) -> bool:
    lowered = raw.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise argparse.ArgumentTypeError("Expected 'true' or 'false'")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="showcase_publish.py",
        description="Verify and publish Golden Breeze public showcase updates safely.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    verify_p = sub.add_parser(
        "verify",
        help="Verify allowed paths, parity, static checks, and exact Git tree.",
    )
    verify_p.add_argument("--repo-root", default=".", help="Repository root path")
    verify_p.add_argument(
        "--expected-repo",
        default=CANONICAL_REPO,
        help="Expected owner/repo identity",
    )
    verify_p.add_argument(
        "--release-json",
        default=None,
        help="Optional showcase_release.py JSON output to validate",
    )
    verify_p.add_argument("--expect-base-oid", default=None)
    verify_p.add_argument("--expect-tree-oid", default=None)
    verify_p.add_argument("--expect-delta-digest", default=None)
    verify_p.add_argument(
        "--expect-has-delta", type=_parse_bool_flag, default=None
    )
    verify_p.add_argument("--output-manifest", default=None)
    verify_p.add_argument("--github-output", default=None)

    pub_p = sub.add_parser(
        "publish",
        help="Publish verified showcase delta via GitHub App and verify GitHub Pages.",
    )
    pub_p.add_argument("--repo-root", default=".", help="Repository root path")
    pub_p.add_argument("--repo", default=CANONICAL_REPO)
    pub_p.add_argument("--release-json", default=None)
    pub_p.add_argument("--expect-base-oid", default=None)
    pub_p.add_argument("--expect-tree-oid", default=None)
    pub_p.add_argument("--expect-delta-digest", default=None)
    pub_p.add_argument("--token-env", default=DEFAULT_TOKEN_ENV)
    pub_p.add_argument("--api-url", default=CANONICAL_API_URL)
    pub_p.add_argument("--graphql-url", default=CANONICAL_GRAPHQL_URL)
    pub_p.add_argument("--pages-base-url", default=CANONICAL_PAGES_BASE_URL)
    pub_p.add_argument(
        "--merge-method",
        choices=("merge", "squash", "rebase"),
        default="merge",
    )
    pub_p.add_argument("--pr-check-timeout-seconds", type=float, default=PR_CHECK_TIMEOUT_SECONDS)
    pub_p.add_argument("--pr-check-poll-seconds", type=float, default=PR_CHECK_POLL_SECONDS)
    pub_p.add_argument("--pr-check-max-attempts", type=int, default=PR_CHECK_MAX_ATTEMPTS)
    pub_p.add_argument("--pages-timeout-seconds", type=float, default=300.0)
    pub_p.add_argument("--pages-poll-seconds", type=float, default=5.0)
    pub_p.add_argument("--pages-max-attempts", type=int, default=45)
    pub_p.add_argument(
        "--allow-loopback-http",
        action="store_true",
        help="Allow 127.0.0.1 / ::1 HTTP endpoints solely for offline testing",
    )
    pub_p.add_argument("--output-receipt", default=None)

    pages_p = sub.add_parser(
        "verify-pages",
        help="Verify live GitHub Pages content against local trusted docs.",
    )
    pages_p.add_argument("--repo-root", default=".")
    pages_p.add_argument("--expected-repo", default=CANONICAL_REPO)
    pages_p.add_argument("--pages-base-url", default=CANONICAL_PAGES_BASE_URL)
    pages_p.add_argument("--pages-timeout-seconds", type=float, default=300.0)
    pages_p.add_argument("--pages-poll-seconds", type=float, default=5.0)
    pages_p.add_argument("--pages-max-attempts", type=int, default=45)
    pages_p.add_argument("--allow-loopback-http", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    try:
        assert_argv_free_of_secrets(raw_args)
        args = build_arg_parser().parse_args(raw_args)

        if args.command == "verify":
            rel_json = (
                pathlib.Path(args.release_json) if args.release_json else None
            )
            result = verify_workspace(
                pathlib.Path(args.repo_root),
                expected_repo=args.expected_repo,
                release_json_path=rel_json,
                expect_base_oid=args.expect_base_oid or None,
                expect_tree_oid=args.expect_tree_oid or None,
                expect_delta_digest=args.expect_delta_digest or None,
                expect_has_delta=args.expect_has_delta,
            )
            manifest = result.to_manifest_dict()
            if args.output_manifest:
                out_path = pathlib.Path(args.output_manifest)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(
                    json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
            if args.github_output:
                write_github_outputs(
                    pathlib.Path(args.github_output),
                    {
                        "base_oid": result.base_oid,
                        "head_tree_oid": result.head_tree_oid,
                        "expected_tree_oid": result.expected_tree_oid,
                        "delta_digest": result.delta_digest,
                        "has_delta": "true" if result.has_delta else "false",
                        "changed_count": str(len(result.changed_paths)),
                    },
                )
            sys.stdout.write(json.dumps(manifest, sort_keys=True) + "\n")
            return 0

        if args.command == "publish":
            rel_json = (
                pathlib.Path(args.release_json) if args.release_json else None
            )
            receipt = publish_showcase(
                pathlib.Path(args.repo_root),
                repo=args.repo,
                release_json_path=rel_json,
                expect_base_oid=args.expect_base_oid or None,
                expect_tree_oid=args.expect_tree_oid or None,
                expect_delta_digest=args.expect_delta_digest or None,
                token_env=args.token_env,
                api_url=args.api_url,
                graphql_url=args.graphql_url,
                pages_base_url=args.pages_base_url,
                merge_method=args.merge_method,
                pr_check_timeout_seconds=args.pr_check_timeout_seconds,
                pr_check_poll_seconds=args.pr_check_poll_seconds,
                pr_check_max_attempts=args.pr_check_max_attempts,
                pages_timeout_seconds=args.pages_timeout_seconds,
                pages_poll_seconds=args.pages_poll_seconds,
                pages_max_attempts=args.pages_max_attempts,
                allow_loopback_http=bool(args.allow_loopback_http),
            )
            receipt_dict = receipt.to_dict()
            if args.output_receipt:
                rec_path = pathlib.Path(args.output_receipt)
                rec_path.parent.mkdir(parents=True, exist_ok=True)
                rec_path.write_text(
                    json.dumps(receipt_dict, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
            sys.stdout.write(json.dumps(receipt_dict, sort_keys=True) + "\n")
            return 0

        if args.command == "verify-pages":
            ver = verify_workspace(
                pathlib.Path(args.repo_root),
                expected_repo=args.expected_repo,
            )
            all_docs_paths = tuple(
                p for p in ALLOWED_SHOWCASE_PATHS if p.startswith("docs/")
            )
            pages_info = verify_pages_delivery(
                pages_base_url=args.pages_base_url,
                canonical_showcase_files=ver.canonical_showcase_files,
                changed_paths=all_docs_paths,
                timeout_seconds=args.pages_timeout_seconds,
                poll_interval_seconds=args.pages_poll_seconds,
                max_attempts=args.pages_max_attempts,
                allow_loopback_http=bool(args.allow_loopback_http),
            )
            sys.stdout.write(json.dumps(pages_info, sort_keys=True) + "\n")
            return 0

        raise ShowcasePublishError(
            "UNKNOWN_COMMAND", f"Unknown command '{args.command}'"
        )
    except ShowcasePublishError as exc:
        safe_msg = redact_secrets(str(exc))
        sys.stderr.write(f"ERROR {safe_msg}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
