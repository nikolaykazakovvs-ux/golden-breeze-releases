"""Verify and persist Ed25519-signed approved showcase snapshots."""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Mapping
import unicodedata

DOMAIN_PREFIX = b"gb-showcase-public-v1\n"
APPROVED_EVENT_TYPE = "showcase-approved-v1"
PASSTHROUGH_DISPATCH_TYPES: frozenset[str] = frozenset(
    {
        "showcase-sync",
        "showcase-update",
        "showcase-release-updated",
        "showcase-content-updated",
    }
)

APPROVED_REL_PATH = "showcase/approved.json"
EXPORT_KEY_REL_PATH = "showcase/export-key.pub"

LOCALES: tuple[str, ...] = ("ru", "uk", "en", "es", "pt-BR", "zh-CN")
LOCALE_SET: frozenset[str] = frozenset(LOCALES)
STATUSES: tuple[str, ...] = ("released", "planned", "deferred")
STATUS_SET: frozenset[str] = frozenset(STATUSES)

MAX_ENVELOPE_BYTES = 48_000
MAX_APPROVED_FILE_BYTES = 65_536
MAX_EVENT_FILE_BYTES = 262_144
MAX_KEY_FILE_BYTES = 256
MIN_ITEMS = 1
MAX_ITEMS = 24
MAX_TITLE_CHARS = 90
MAX_DESC_CHARS = 450

ID_RE = re.compile(r"[a-z][a-z0-9-]{1,39}", re.ASCII)
TAG_RE = re.compile(
    r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
    r"(?:-[a-zA-Z0-9]+(?:[.-][a-zA-Z0-9]+)*)?",
    re.ASCII,
)

FORBIDDEN_CHARS: frozenset[str] = frozenset("<>*_`~[]{}#\\|@$^=")
FORBIDDEN_UNICODE_CATEGORIES: frozenset[str] = frozenset(
    {"Cc", "Cf", "Cs", "Co", "Cn"}
)
RU_ONLY_LETTERS_RE = re.compile(r"[ъыэёЪЫЭЁ]")
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
EN_JARGON_RE = re.compile(
    r"(?i)\b(?:contours?|position\s+care|clock\s+proof|arming)\b"
)

PLAIN_TEXT_FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "html_entity",
        re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]{1,15});"),
    ),
    (
        "markdown_list_prefix",
        re.compile(r"^(?:[-+\u2013\u2014]\s|\d+[.)]\s)"),
    ),
    (
        "url_or_scheme",
        re.compile(
            r"://"
            r"|(?i:\b(?:https?|ftp|ftps|ws|wss|file|mailto|ssh|git|op|data|javascript|vbscript)\s*:)"
            r"|(?i:\bwww\.)"
        ),
    ),
    (
        "domain_or_filename",
        re.compile(
            r"(?i:\b[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\."
            r"(?:com|org|net|io|dev|app|ai|ru|ua|uk|de|fr|es|br|cn|gov|edu|info|biz|me|co|xyz"
            r"|invalid|local|internal|github|html?|md|json|py|js|ts|yml|yaml|exe|dmg|pkg|msi"
            r"|zip|tar|gz|ps1|sh|bat|cmd|toml|ini|cfg|env|lock|sqlite\d*|db|log|pub|sig|pem|key)\b)"
        ),
    ),
    (
        "network_address",
        re.compile(
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
            r"|(?i:\blocalhost\b)"
            r"|(?i:\b(?:[0-9a-f]{1,4}:){2,}[0-9a-f]{1,4}\b)"
            r"|:\d{2,5}\b"
        ),
    ),
    (
        "filesystem_path",
        re.compile(
            r"(?i:(?:^|[\s(])(?:/(?:etc|var|tmp|usr|opt|home|Users|root|proc|sys|dev|mnt|srv)/"
            r"|[a-z]:/|\.\./|\./))"
            r"|//"
            r"|\b[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\b"
            r"|%[A-Za-z_][A-Za-z0-9_]*%"
        ),
    ),
    (
        "secret_or_token",
        re.compile(
            r"-----BEGIN\b"
            r"|\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{16,}\b"
            r"|\bAKIA[0-9A-Z]{16}\b"
            r"|\bAIza[0-9A-Za-z_-]{20,}\b"
            r"|\bsk-[A-Za-z0-9_-]{16,}\b"
            r"|\beyJ[A-Za-z0-9_-]{8,}\."
            r"|(?i:\bAuthorization\s*:\s*(?:Bearer|token|Basic)\b)"
        ),
    ),
    (
        "identifier_or_code",
        re.compile(
            r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
            r"|\b(?=[0-9a-fA-F]*\d)(?=[0-9a-fA-F]*[a-fA-F])[0-9a-fA-F]{7,64}\b"
            r"|\bv?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?\b"
            r"|\b[A-Z]{2,8}-\d{1,8}\b"
            r"|\b(?:PR|Issue|ADR|PCR|RFC|GOV|CVE|ERR)\s+\d+\b"
            r"|\b(?!(?:macOS|iPhone|iPad|iOS)\b)[a-z]{2,}[A-Z][A-Za-z0-9]*\b"
        ),
    ),
    (
        "phone_or_long_number",
        re.compile(
            r"(?:^|\s)\+\d[\d\s().-]{6,}\d"
            r"|\b\d{6,}\b"
            r"|\b\d{1,3}(?:[\s\u00a0,]\d{3}){2,}\b"
        ),
    ),
)


class ShowcaseInputError(ValueError):
    """Structured fail-closed error for approved showcase snapshot handling."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.detail = message
        super().__init__(f"[{code}] {message}")


@dataclass(frozen=True)
class ApprovedItem:
    id: str
    status: str
    tag: str | None
    text: dict[str, tuple[str, str]]


@dataclass(frozen=True)
class VerifiedApprovedState:
    revision: int | None
    items: tuple[ApprovedItem, ...]
    signature: str | None
    canonical_snapshot: bytes | None

    @property
    def is_empty(self) -> bool:
        return self.revision is None


EMPTY_APPROVED_STATE = VerifiedApprovedState(
    revision=None,
    items=(),
    signature=None,
    canonical_snapshot=None,
)


def _reject_json_constant(token: str) -> Any:
    raise ShowcaseInputError(
        "INVALID_JSON_CONSTANT", f"Disallowed JSON constant: {token}"
    )


def _reject_json_float(token: str) -> Any:
    raise ShowcaseInputError(
        "FLOAT_FORBIDDEN", "Floating-point numbers are disallowed in snapshot JSON"
    )


def _unique_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ShowcaseInputError(
                "DUPLICATE_JSON_KEY", f"Duplicate JSON key: '{key}'"
            )
        obj[key] = value
    return obj


def loads_strict_json(
    raw: bytes | str,
    *,
    context: str,
    allow_floats: bool = False,
) -> Any:
    if isinstance(raw, bytes):
        if b"\0" in raw:
            raise ShowcaseInputError("NUL_BYTE_FORBIDDEN", f"{context}: NUL byte")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ShowcaseInputError(
                "INVALID_UTF8", f"{context}: invalid UTF-8 encoding"
            ) from exc
    else:
        text = raw
        try:
            text.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ShowcaseInputError(
                "INVALID_UTF8", f"{context}: surrogate characters are invalid UTF-8"
            ) from exc

    kwargs: dict[str, Any] = {
        "object_pairs_hook": _unique_object_pairs,
        "parse_constant": _reject_json_constant,
    }
    if not allow_floats:
        kwargs["parse_float"] = _reject_json_float

    try:
        return json.loads(text, **kwargs)
    except ShowcaseInputError:
        raise
    except json.JSONDecodeError as exc:
        raise ShowcaseInputError(
            "INVALID_JSON", f"{context}: invalid JSON at line {exc.lineno}"
        ) from exc


def decode_standard_base64(
    token: Any, *, expected_len: int, context: str
) -> bytes:
    if not isinstance(token, str) or not token or not token.isascii():
        raise ShowcaseInputError(
            "INVALID_BASE64", f"{context}: expected non-empty ASCII base64 string"
        )
    try:
        decoded = base64.b64decode(token, validate=True)
    except Exception as exc:
        raise ShowcaseInputError(
            "INVALID_BASE64", f"{context}: malformed base64 encoding"
        ) from exc
    if len(decoded) != expected_len:
        raise ShowcaseInputError(
            "INVALID_BASE64_LENGTH",
            f"{context}: expected {expected_len} bytes, got {len(decoded)}",
        )
    if base64.b64encode(decoded).decode("ascii") != token:
        raise ShowcaseInputError(
            "NON_CANONICAL_BASE64",
            f"{context}: base64 value is not canonical standard encoding",
        )
    return decoded


def parse_export_public_key_bytes(
    raw_key_file: bytes, *, context: str = EXPORT_KEY_REL_PATH
) -> bytes:
    if not raw_key_file or len(raw_key_file) > MAX_KEY_FILE_BYTES or b"\0" in raw_key_file:
        raise ShowcaseInputError(
            "EXPORT_KEY_INVALID",
            f"{context}: public key file must be 1..{MAX_KEY_FILE_BYTES} UTF-8 bytes",
        )
    try:
        text = raw_key_file.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ShowcaseInputError(
            "EXPORT_KEY_ENCODING", f"{context}: invalid UTF-8"
        ) from exc
    if text.endswith("\r\n"):
        line = text[:-2]
    elif text.endswith("\n"):
        line = text[:-1]
    else:
        line = text
    if not line or "\n" in line or "\r" in line or line != line.strip():
        raise ShowcaseInputError(
            "EXPORT_KEY_FORMAT",
            f"{context}: expected strictly one line of standard base64",
        )
    return decode_standard_base64(line, expected_len=32, context=context)


def _assert_regular_repo_file(
    repo_root: Path, rel_path: str, *, code: str
) -> Path:
    cur = repo_root
    for part in rel_path.split("/"):
        cur = cur / part
        if cur.is_symlink():
            raise ShowcaseInputError(
                "SYMLINK_FORBIDDEN", f"Symlink prohibited in '{rel_path}'"
            )
    if not cur.is_file():
        raise ShowcaseInputError(code, f"Required file missing: '{rel_path}'")
    return cur


def load_export_public_key_bytes(repo_root: Path) -> bytes:
    key_path = _assert_regular_repo_file(
        repo_root, EXPORT_KEY_REL_PATH, code="EXPORT_KEY_MISSING"
    )
    return parse_export_public_key_bytes(key_path.read_bytes())


def validate_plain_text(
    value: Any, *, max_chars: int, lang: str, context: str
) -> str:
    if not isinstance(value, str):
        raise ShowcaseInputError(
            "TEXT_NOT_STRING", f"{context}: expected UTF-8 string"
        )
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ShowcaseInputError(
            "INVALID_UTF8", f"{context}: invalid UTF-8 string"
        ) from exc

    if not (1 <= len(value) <= max_chars):
        raise ShowcaseInputError(
            "TEXT_LENGTH_INVALID",
            f"{context}: text length must be 1..{max_chars} characters",
        )
    if value != value.strip():
        raise ShowcaseInputError(
            "TEXT_WHITESPACE_INVALID",
            f"{context}: leading or trailing whitespace is not allowed",
        )

    for ch in value:
        if ch in "\r\n\u2028\u2029" or unicodedata.category(ch) in FORBIDDEN_UNICODE_CATEGORIES:
            raise ShowcaseInputError(
                "TEXT_CONTROL_CHAR",
                f"{context}: control or invisible formatting characters are prohibited",
            )
        if ch in FORBIDDEN_CHARS:
            raise ShowcaseInputError(
                "TEXT_MARKUP_FORBIDDEN",
                f"{context}: disallowed markup or syntax character '{ch}'",
            )

    for label, pattern in PLAIN_TEXT_FORBIDDEN_PATTERNS:
        if pattern.search(value):
            raise ShowcaseInputError(
                "TEXT_CONTENT_FORBIDDEN",
                f"{context}: prohibited '{label}' content in plain text",
            )

    if lang == "uk" and RU_ONLY_LETTERS_RE.search(value):
        raise ShowcaseInputError(
            "TEXT_LOCALE_INVALID",
            f"{context}: Russian-only letters are not valid in Ukrainian copy",
        )
    if lang == "en":
        if CYRILLIC_RE.search(value):
            raise ShowcaseInputError(
                "TEXT_LOCALE_INVALID",
                f"{context}: Cyrillic characters are not valid in English copy",
            )
        if EN_JARGON_RE.search(value):
            raise ShowcaseInputError(
                "TEXT_CONTENT_FORBIDDEN",
                f"{context}: internal jargon is prohibited in English copy",
            )
    return value


def validate_snapshot_obj(
    snapshot: Any, *, context: str = "snapshot"
) -> tuple[dict[str, Any], int, tuple[ApprovedItem, ...], bytes]:
    if type(snapshot) is not dict or set(snapshot.keys()) != {
        "schema",
        "revision",
        "items",
    }:
        raise ShowcaseInputError(
            "SNAPSHOT_SCHEMA_INVALID",
            f"{context}: expected strictly keys schema, revision, items",
        )

    schema = snapshot["schema"]
    if type(schema) is not int or schema != 1:
        raise ShowcaseInputError(
            "SNAPSHOT_VERSION_INVALID",
            f"{context}: unsupported schema {schema!r}",
        )

    revision = snapshot["revision"]
    if type(revision) is not int or not 1 <= revision <= 1_000_000:
        raise ShowcaseInputError(
            "SNAPSHOT_REVISION_INVALID",
            f"{context}: revision must be a positive integer",
        )

    raw_items = snapshot["items"]
    if type(raw_items) is not list or not (MIN_ITEMS <= len(raw_items) <= MAX_ITEMS):
        raise ShowcaseInputError(
            "SNAPSHOT_ITEMS_COUNT_INVALID",
            f"{context}: items must contain {MIN_ITEMS}..{MAX_ITEMS} entries",
        )

    seen_ids: set[str] = set()
    parsed_items: list[ApprovedItem] = []
    canonical_items: list[dict[str, Any]] = []

    for idx, entry in enumerate(raw_items):
        item_ctx = f"{context}.items[{idx}]"
        if type(entry) is not dict or set(entry.keys()) != {
            "id",
            "status",
            "tag",
            "text",
        }:
            raise ShowcaseInputError(
                "ITEM_SCHEMA_INVALID",
                f"{item_ctx}: expected strictly keys id, status, tag, text",
            )

        item_id = entry["id"]
        if not isinstance(item_id, str) or not ID_RE.fullmatch(item_id):
            raise ShowcaseInputError(
                "ITEM_ID_INVALID",
                f"{item_ctx}: invalid item id",
            )
        if item_id in seen_ids:
            raise ShowcaseInputError(
                "ITEM_ID_DUPLICATE",
                f"{item_ctx}: duplicate item id '{item_id}'",
            )
        seen_ids.add(item_id)

        status = entry["status"]
        if not isinstance(status, str) or status not in STATUS_SET:
            raise ShowcaseInputError(
                "ITEM_STATUS_INVALID",
                f"{item_ctx}: status must be one of { ', '.join(STATUSES) }",
            )

        tag = entry["tag"]
        if status == "released":
            if not isinstance(tag, str) or len(tag) > 64 or not TAG_RE.fullmatch(tag):
                raise ShowcaseInputError(
                    "ITEM_TAG_INVALID",
                    f"{item_ctx}: released item requires a valid version tag",
                )
        else:
            if tag is not None:
                raise ShowcaseInputError(
                    "ITEM_TAG_FORBIDDEN",
                    f"{item_ctx}: {status} item must have tag=null",
                )

        translations = entry["text"]
        if type(translations) is not dict or set(translations.keys()) != LOCALE_SET:
            raise ShowcaseInputError(
                "ITEM_LOCALES_INVALID",
                f"{item_ctx}: text must provide strictly {', '.join(LOCALES)}",
            )

        parsed_text: dict[str, tuple[str, str]] = {}
        canonical_text: dict[str, list[str]] = {}
        for lang in sorted(LOCALE_SET):
            pair = translations[lang]
            if type(pair) is not list or len(pair) != 2:
                raise ShowcaseInputError(
                    "ITEM_TEXT_PAIR_INVALID",
                    f"{item_ctx}.text.{lang}: expected [title, description]",
                )
            title = validate_plain_text(
                pair[0],
                max_chars=MAX_TITLE_CHARS,
                lang=lang,
                context=f"{item_ctx}.text.{lang}[0]",
            )
            desc = validate_plain_text(
                pair[1],
                max_chars=MAX_DESC_CHARS,
                lang=lang,
                context=f"{item_ctx}.text.{lang}[1]",
            )
            parsed_text[lang] = (title, desc)
            canonical_text[lang] = [title, desc]

        parsed_items.append(
            ApprovedItem(id=item_id, status=status, tag=tag, text=parsed_text)
        )
        canonical_items.append(
            {
                "id": item_id,
                "status": status,
                "tag": tag,
                "text": canonical_text,
            }
        )

    canonical_snapshot_dict: dict[str, Any] = {
        "items": canonical_items,
        "revision": revision,
        "schema": 1,
    }
    canonical_bytes = json.dumps(
        canonical_snapshot_dict,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return canonical_snapshot_dict, revision, tuple(parsed_items), canonical_bytes


def build_signed_message(canonical_snapshot_bytes: bytes) -> bytes:
    return DOMAIN_PREFIX + canonical_snapshot_bytes


def _verify_ed25519_signature(
    public_key_bytes: bytes, signature_bytes: bytes, message: bytes
) -> None:
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PublicKey,
        )
    except ImportError as exc:  # pragma: no cover
        raise ShowcaseInputError(
            "CRYPTOGRAPHY_MISSING",
            "Missing 'cryptography' library required for Ed25519 verification",
        ) from exc

    pub = Ed25519PublicKey.from_public_bytes(public_key_bytes)
    try:
        pub.verify(signature_bytes, message)
    except InvalidSignature as exc:
        raise ShowcaseInputError(
            "SIGNATURE_INVALID",
            "Ed25519 signature verification failed for approved snapshot",
        ) from None


def format_approved_envelope_bytes(
    canonical_snapshot_dict: Mapping[str, Any], signature_b64: str
) -> bytes:
    doc = {
        "signature": signature_b64,
        "snapshot": canonical_snapshot_dict,
    }
    return (
        json.dumps(
            doc,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def verify_envelope_obj(
    envelope: Any,
    *,
    public_key_bytes: bytes,
    context: str = "envelope",
) -> tuple[VerifiedApprovedState, bytes]:
    if type(envelope) is not dict or set(envelope.keys()) != {
        "snapshot",
        "signature",
    }:
        raise ShowcaseInputError(
            "ENVELOPE_SCHEMA_INVALID",
            f"{context}: expected strictly keys snapshot and signature",
        )

    sig_b64 = envelope["signature"]
    raw_sig = decode_standard_base64(
        sig_b64, expected_len=64, context=f"{context}.signature"
    )
    canonical_snap_dict, revision, items, canonical_snap_bytes = (
        validate_snapshot_obj(envelope["snapshot"], context=f"{context}.snapshot")
    )

    compact_envelope_bytes = json.dumps(
        {"signature": sig_b64, "snapshot": canonical_snap_dict},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    if len(compact_envelope_bytes) > MAX_ENVELOPE_BYTES:
        raise ShowcaseInputError(
            "ENVELOPE_TOO_LARGE",
            f"{context}: compact UTF-8 JSON exceeds {MAX_ENVELOPE_BYTES} bytes",
        )

    _verify_ed25519_signature(
        public_key_bytes, raw_sig, build_signed_message(canonical_snap_bytes)
    )

    state = VerifiedApprovedState(
        revision=revision,
        items=items,
        signature=sig_b64,
        canonical_snapshot=canonical_snap_bytes,
    )
    return state, format_approved_envelope_bytes(canonical_snap_dict, sig_b64)


def verify_envelope_json_bytes(
    raw_envelope: bytes,
    *,
    public_key_bytes: bytes,
    context: str = "envelope",
) -> tuple[VerifiedApprovedState, bytes]:
    if not raw_envelope or len(raw_envelope) > MAX_ENVELOPE_BYTES:
        raise ShowcaseInputError(
            "ENVELOPE_SIZE_INVALID",
            f"{context}: envelope JSON must be 1..{MAX_ENVELOPE_BYTES} UTF-8 bytes",
        )
    parsed = loads_strict_json(raw_envelope, context=context, allow_floats=False)
    return verify_envelope_obj(
        parsed, public_key_bytes=public_key_bytes, context=context
    )


def parse_approved_store_bytes(
    raw_bytes: bytes,
    *,
    public_key_bytes: bytes | None,
    require_canonical_format: bool = True,
    context: str = APPROVED_REL_PATH,
) -> VerifiedApprovedState:
    if not raw_bytes or len(raw_bytes) > MAX_APPROVED_FILE_BYTES:
        raise ShowcaseInputError(
            "APPROVED_FILE_SIZE_INVALID",
            f"{context}: file size must be 1..{MAX_APPROVED_FILE_BYTES} bytes",
        )
    normalized = raw_bytes.replace(b"\r\n", b"\n")
    parsed = loads_strict_json(normalized, context=context, allow_floats=False)
    if type(parsed) is not dict:
        raise ShowcaseInputError(
            "APPROVED_SCHEMA_INVALID", f"{context}: root must be a JSON object"
        )
    if not parsed:
        if require_canonical_format and normalized not in (b"{}\n", b"{}"):
            raise ShowcaseInputError(
                "APPROVED_FORMAT_NONCANONICAL",
                f"{context}: empty state must be canonical '{{}}'",
            )
        return EMPTY_APPROVED_STATE

    if public_key_bytes is None:
        raise ShowcaseInputError(
            "EXPORT_KEY_MISSING",
            f"{context}: non-empty approved snapshot requires '{EXPORT_KEY_REL_PATH}'",
        )
    state, expected_formatted = verify_envelope_obj(
        parsed, public_key_bytes=public_key_bytes, context=context
    )
    if require_canonical_format and normalized != expected_formatted:
        raise ShowcaseInputError(
            "APPROVED_FORMAT_NONCANONICAL",
            f"{context}: file content does not match canonical formatting",
        )
    return state


def load_approved_state(repo_root: Path) -> VerifiedApprovedState:
    approved_path = _assert_regular_repo_file(
        repo_root, APPROVED_REL_PATH, code="APPROVED_FILE_MISSING"
    )
    raw_bytes = approved_path.read_bytes()
    key_candidate = repo_root / EXPORT_KEY_REL_PATH
    pub_bytes: bytes | None = None
    if key_candidate.exists() or key_candidate.is_symlink():
        pub_bytes = load_export_public_key_bytes(repo_root)
    return parse_approved_store_bytes(
        raw_bytes, public_key_bytes=pub_bytes, context=APPROVED_REL_PATH
    )


def decide_revision_transition(
    base_state: VerifiedApprovedState,
    incoming_state: VerifiedApprovedState,
) -> str:
    """Validates revision monotonicity; returns 'noop' or 'update'."""
    if incoming_state.is_empty:
        if base_state.is_empty:
            return "noop"
        raise ShowcaseInputError(
            "REVISION_DOWNGRADE_FORBIDDEN",
            "Refusing to clear an already established approved revision",
        )

    assert incoming_state.revision is not None
    if base_state.is_empty:
        return "update"

    assert base_state.revision is not None
    if incoming_state.revision > base_state.revision:
        return "update"
    if incoming_state.revision < base_state.revision:
        raise ShowcaseInputError(
            "REVISION_STALE_REPLAY",
            f"Incoming revision {incoming_state.revision} is older than current revision {base_state.revision}",
        )
    if (
        incoming_state.canonical_snapshot == base_state.canonical_snapshot
        and incoming_state.signature == base_state.signature
    ):
        return "noop"
    raise ShowcaseInputError(
        "REVISION_CONFLICT",
        f"Conflicting snapshot content for existing revision {base_state.revision}",
    )


def verify_approved_transition_bytes(
    *,
    base_approved_bytes: bytes,
    candidate_approved_bytes: bytes,
    public_key_bytes: bytes | None,
) -> str:
    """Independently verifies a base -> candidate approved.json transition."""
    base_state = parse_approved_store_bytes(
        base_approved_bytes,
        public_key_bytes=public_key_bytes,
        context=f"base:{APPROVED_REL_PATH}",
    )
    cand_norm = candidate_approved_bytes.replace(b"\r\n", b"\n")
    cand_state = parse_approved_store_bytes(
        cand_norm,
        public_key_bytes=public_key_bytes,
        context=f"candidate:{APPROVED_REL_PATH}",
    )
    outcome = decide_revision_transition(base_state, cand_state)
    if outcome == "noop":
        base_norm = base_approved_bytes.replace(b"\r\n", b"\n")
        if cand_norm != base_norm:
            raise ShowcaseInputError(
                "APPROVED_NOOP_BYTES_CHANGED",
                "Unchanged approved revision must preserve exact file bytes",
            )
    return outcome


def process_workflow_input(
    repo_root: Path,
    *,
    env: Mapping[str, str] | None = None,
    event_path_override: Path | None = None,
) -> str:
    """Processes GITHUB_EVENT_PATH (if showcase-approved-v1) or validates persisted state."""
    resolved_root = repo_root.resolve()
    base_state = load_approved_state(resolved_root)
    active_env = os.environ if env is None else env

    if event_path_override is not None:
        event_name = "repository_dispatch"
        event_path = event_path_override
    else:
        event_name = active_env.get("GITHUB_EVENT_NAME", "").strip()
        raw_event_path = active_env.get("GITHUB_EVENT_PATH", "").strip()
        event_path = Path(raw_event_path) if raw_event_path else None

    if event_name != "repository_dispatch":
        return "persisted"

    if event_path is None or not event_path.is_file() or event_path.is_symlink():
        raise ShowcaseInputError(
            "EVENT_PAYLOAD_MISSING",
            "repository_dispatch requires a regular GITHUB_EVENT_PATH file",
        )
    raw_event = event_path.read_bytes()
    if not raw_event or len(raw_event) > MAX_EVENT_FILE_BYTES:
        raise ShowcaseInputError(
            "EVENT_PAYLOAD_SIZE_INVALID",
            f"Event file must be 1..{MAX_EVENT_FILE_BYTES} bytes",
        )
    event_doc = loads_strict_json(
        raw_event, context="github_event", allow_floats=True
    )
    if type(event_doc) is not dict:
        raise ShowcaseInputError(
            "EVENT_SCHEMA_INVALID", "GitHub event payload must be a JSON object"
        )

    action = event_doc.get("action")
    if action in PASSTHROUGH_DISPATCH_TYPES:
        return "persisted"
    if action != APPROVED_EVENT_TYPE:
        raise ShowcaseInputError(
            "UNSUPPORTED_DISPATCH_TYPE",
            f"Unsupported repository_dispatch event_type: {action!r}",
        )

    if "client_payload" not in event_doc:
        raise ShowcaseInputError(
            "CLIENT_PAYLOAD_MISSING",
            f"{APPROVED_EVENT_TYPE} requires client_payload envelope",
        )

    # Re-parse client_payload strictly without floats to reject 1.0 schema/revision.
    raw_client_payload = json.dumps(
        event_doc["client_payload"],
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    if len(raw_client_payload) > MAX_ENVELOPE_BYTES:
        raise ShowcaseInputError(
            "ENVELOPE_TOO_LARGE",
            f"client_payload exceeds {MAX_ENVELOPE_BYTES} UTF-8 bytes",
        )

    pub_bytes = load_export_public_key_bytes(resolved_root)
    incoming_state, formatted_bytes = verify_envelope_json_bytes(
        raw_client_payload,
        public_key_bytes=pub_bytes,
        context="client_payload",
    )

    outcome = decide_revision_transition(base_state, incoming_state)
    if outcome == "update":
        approved_path = _assert_regular_repo_file(
            resolved_root, APPROVED_REL_PATH, code="APPROVED_FILE_MISSING"
        )
        approved_path.write_bytes(formatted_bytes)
    return outcome


def verify_and_apply_candidate_file(
    repo_root: Path, candidate_approved_path: Path
) -> str:
    """Verifies candidate showcase/approved.json using ONLY trusted repo_root key & base."""
    resolved_root = repo_root.resolve()
    base_approved_path = _assert_regular_repo_file(
        resolved_root, APPROVED_REL_PATH, code="APPROVED_FILE_MISSING"
    )
    if not candidate_approved_path.is_file() or candidate_approved_path.is_symlink():
        raise ShowcaseInputError(
            "CANDIDATE_APPROVED_INVALID",
            "Candidate showcase/approved.json is missing or a symlink",
        )

    base_bytes = base_approved_path.read_bytes()
    cand_bytes = candidate_approved_path.read_bytes()

    key_candidate = resolved_root / EXPORT_KEY_REL_PATH
    pub_bytes: bytes | None = None
    if key_candidate.exists() or key_candidate.is_symlink():
        pub_bytes = load_export_public_key_bytes(resolved_root)

    outcome = verify_approved_transition_bytes(
        base_approved_bytes=base_bytes,
        candidate_approved_bytes=cand_bytes,
        public_key_bytes=pub_bytes,
    )
    if outcome == "update":
        base_approved_path.write_bytes(cand_bytes.replace(b"\r\n", b"\n"))
    return outcome


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path("."),
        help="Repository root containing trusted showcase/ files",
    )
    parser.add_argument(
        "--event-path",
        type=Path,
        default=None,
        help="Optional explicit repository_dispatch JSON file for local testing",
    )
    parser.add_argument(
        "--verify-candidate",
        type=Path,
        default=None,
        help="Verify candidate approved.json with trusted base key and apply if updated",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    try:
        if args.verify_candidate is not None and args.event_path is not None:
            raise ShowcaseInputError(
                "CONFLICTING_ARGUMENTS",
                "Cannot combine --verify-candidate and --event-path",
            )
        if args.verify_candidate is not None:
            outcome = verify_and_apply_candidate_file(
                args.repo_root, args.verify_candidate
            )
        else:
            outcome = process_workflow_input(
                args.repo_root, event_path_override=args.event_path
            )
    except (ShowcaseInputError, OSError) as exc:
        code = exc.code if isinstance(exc, ShowcaseInputError) else "INPUT_IO_ERROR"
        sys.stderr.write(f"Showcase input error: {code}\n")
        return 1
    sys.stdout.write(f"Showcase input verified: {outcome}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
