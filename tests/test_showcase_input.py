"""Focused tests for Ed25519-signed showcase-approved-v1 input and projection."""

from __future__ import annotations

import base64
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))

import showcase_input as si  # noqa: E402
import showcase_publish as sp  # noqa: E402
import showcase_render as sr  # noqa: E402

READMES = (
    "README.md",
    "README.ru.md",
    "README.uk.md",
    "README.es.md",
    "README.pt-BR.md",
    "README.zh-CN.md",
)
SITE_DIRS = ("docs", "docs/uk", "docs/en")
ALL_GENERATED = (
    *READMES,
    *(
        f"{d}/{name}"
        for d in SITE_DIRS
        for name in ("index.html", "first-start.md", "roadmap.md")
    ),
    "CHANGELOG.md",
)


def _generate_keypair() -> tuple[Ed25519PrivateKey, str]:
    priv = Ed25519PrivateKey.generate()
    raw_pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return priv, base64.b64encode(raw_pub).decode("ascii")


def _sign_snapshot(priv: Ed25519PrivateKey, snapshot: dict[str, Any]) -> dict[str, Any]:
    payload = b"gb-showcase-public-v1\n" + json.dumps(
        snapshot,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    sig_b64 = base64.b64encode(priv.sign(payload)).decode("ascii")
    return {"snapshot": snapshot, "signature": sig_b64}


def _sample_translations(seed: str) -> dict[str, list[str]]:
    # Intentionally unordered locales to prove locale-order independence.
    return {
        "zh-CN": [f"策略草稿 {seed}", f"在应用到交易会话之前保存并对比草稿方案 {seed}。"],
        "pt-BR": [
            f"Rascunhos de estratégia {seed}",
            f"Salve e compare rascunhos antes de aplicar na sessão {seed}.",
        ],
        "es": [
            f"Borradores de estrategia {seed}",
            f"Guarde y compare borradores antes de aplicarlos a la sesión {seed}.",
        ],
        "en": [
            f"Strategy drafts {seed}",
            f"Save and compare strategy drafts before applying them in session {seed}.",
        ],
        "uk": [
            f"Чернетки стратегій {seed}",
            f"Зберігайте та порівнюйте чернетки стратегій перед запуском сесії {seed}.",
        ],
        "ru": [
            f"Черновики стратегий {seed}",
            f"Сохраняйте и сравнивайте черновики стратегий перед запуском сессии {seed}.",
        ],
    }


def _make_item(
    item_id: str,
    status: str,
    tag: str | None,
    seed: str,
) -> dict[str, Any]:
    return {
        "id": item_id,
        "status": status,
        "tag": tag,
        "text": _sample_translations(seed),
    }


def _make_facts(tags_by_platform: dict[str, str]) -> dict[str, Any]:
    sizes = {
        "win-x64": 409_443_581,
        "mac-arm64": 615_843_912,
        "mac-x64": 655_720_570,
    }
    platforms: dict[str, Any] = {}
    for plat, tag in tags_by_platform.items():
        suffix = ".exe" if plat == "win-x64" else f"-{plat}.dmg"
        platforms[plat] = {
            "tag": tag,
            "filename": f"GoldenBreeze-FirstInstall-{tag[1:]}{suffix}",
            "size": sizes[plat],
            "sha256": hashlib.sha256(f"{plat}:{tag}".encode("utf-8")).hexdigest(),
            "published_at": "2026-12-13T10:00:00Z",
        }
    return {"platforms": platforms}


def _git(cwd: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    env = sp.sanitized_subprocess_env()
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env.pop("GIT_CONFIG_COUNT", None)
    env.pop("GIT_CONFIG_PARAMETERS", None)
    env["GIT_AUTHOR_NAME"] = "Showcase Test"
    env["GIT_AUTHOR_EMAIL"] = "test@example.invalid"
    env["GIT_COMMITTER_NAME"] = "Showcase Test"
    env["GIT_COMMITTER_EMAIL"] = "test@example.invalid"
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=True,
    )
    return proc.stdout


def _init_git_fixture(dest: Path, *, export_pub_b64: str | None = None) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    archive_bytes = _git(REPO_ROOT, "archive", "--format=tar", "HEAD")
    _git(dest, "init", "-q", "-b", "main")
    _git(dest, "config", "core.autocrlf", "false")
    subprocess.run(
        ["tar", "-xf", "-"],
        cwd=str(dest),
        input=archive_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    for py_file in (REPO_ROOT / "tools").glob("*.py"):
        (dest / "tools" / py_file.name).write_bytes(
            py_file.read_bytes().replace(b"\r\n", b"\n")
        )
    (dest / "showcase" / "approved.json").write_bytes(b"{}\n")
    if export_pub_b64 is not None:
        (dest / "showcase" / "export-key.pub").write_bytes(
            (export_pub_b64 + "\n").encode("utf-8")
        )
    elif (dest / "showcase" / "export-key.pub").exists():
        (dest / "showcase" / "export-key.pub").unlink()
    _git(dest, "add", "-A")
    _git(dest, "commit", "-q", "-m", "trusted base")


class ShowcaseApprovedContractTests(unittest.TestCase):
    """Schema, signature, plain-text, size, tamper, and replay unit tests."""

    def setUp(self) -> None:
        self.priv, self.pub_b64 = _generate_keypair()
        self.pub_bytes = si.parse_export_public_key_bytes(
            (self.pub_b64 + "\n").encode("utf-8")
        )

    def test_empty_initial_set_requires_no_key_until_first_import(self) -> None:
        with tempfile.TemporaryDirectory(prefix="approved-empty-") as td:
            root = Path(td)
            (root / "showcase").mkdir()
            (root / "showcase" / "approved.json").write_bytes(b"{}\n")

            state = si.load_approved_state(root)
            self.assertTrue(state.is_empty)
            self.assertEqual(state.items, ())

            outcome = si.process_workflow_input(
                root, env={"GITHUB_EVENT_NAME": "schedule"}
            )
            self.assertEqual(outcome, "persisted")

            # Trigger-only repository_dispatch leaves empty approved.json untouched.
            ev = root / "sync-event.json"
            ev.write_text(
                json.dumps({"action": "showcase-sync", "client_payload": {"ignored": 1}}),
                encoding="utf-8",
            )
            outcome_sync = si.process_workflow_input(
                root,
                env={
                    "GITHUB_EVENT_NAME": "repository_dispatch",
                    "GITHUB_EVENT_PATH": str(ev),
                },
            )
            self.assertEqual(outcome_sync, "persisted")
            self.assertEqual(
                (root / "showcase" / "approved.json").read_bytes(), b"{}\n"
            )

            # Non-empty approved.json without export-key.pub fails closed.
            snap = {
                "schema": 1,
                "revision": 1,
                "items": [_make_item("atlas-drafts", "planned", None, "A")],
            }
            env_doc = _sign_snapshot(self.priv, snap)
            (root / "showcase" / "approved.json").write_bytes(
                (json.dumps(env_doc, indent=2, sort_keys=True) + "\n").encode("utf-8")
            )
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.load_approved_state(root)
            self.assertEqual(ctx.exception.code, "EXPORT_KEY_MISSING")

    def test_valid_signature_and_locale_order_independence(self) -> None:
        snap_a = {
            "schema": 1,
            "revision": 1,
            "items": [_make_item("atlas-drafts", "released", "v0.28.0-alpha", "One")],
        }
        env_a = _sign_snapshot(self.priv, snap_a)
        state_a, formatted_a = si.verify_envelope_obj(
            env_a, public_key_bytes=self.pub_bytes
        )
        self.assertEqual(state_a.revision, 1)
        self.assertEqual(len(state_a.items), 1)

        # Reverse outer and inner dictionary key orders; signature must still verify identically.
        reordered_text = {
            k: snap_a["items"][0]["text"][k]
            for k in ("ru", "uk", "en", "es", "pt-BR", "zh-CN")
        }
        snap_b = {
            "items": [
                {
                    "text": reordered_text,
                    "tag": "v0.28.0-alpha",
                    "status": "released",
                    "id": "atlas-drafts",
                }
            ],
            "revision": 1,
            "schema": 1,
        }
        env_b = {"signature": env_a["signature"], "snapshot": snap_b}
        state_b, formatted_b = si.verify_envelope_obj(
            env_b, public_key_bytes=self.pub_bytes
        )
        self.assertEqual(formatted_a, formatted_b)
        self.assertEqual(
            si.decide_revision_transition(state_a, state_b), "noop"
        )

    def test_rejects_tamper_wrong_key_sender_spoof_replay_conflict_and_downgrade(self) -> None:
        with tempfile.TemporaryDirectory(prefix="approved-replay-") as td:
            root = Path(td)
            (root / "showcase").mkdir()
            (root / "showcase" / "approved.json").write_bytes(b"{}\n")
            (root / "showcase" / "export-key.pub").write_text(
                self.pub_b64 + "\n", encoding="utf-8"
            )

            snap1 = {
                "schema": 1,
                "revision": 2,
                "items": [_make_item("atlas-drafts", "planned", None, "V2")],
            }
            env1 = _sign_snapshot(self.priv, snap1)

            # 1. Tampered payload with bot sender ID must NEVER be accepted by sender identity.
            tampered = deepcopy(env1)
            tampered["snapshot"]["items"][0]["text"]["en"][0] = "Tampered title"
            ev_path = root / "event.json"
            ev_path.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "sender": {
                            "id": 368104345,
                            "login": "golden-breeze-showcase-sync[bot]",
                            "type": "Bot",
                        },
                        "client_payload": tampered,
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                )
            self.assertEqual(ctx.exception.code, "SIGNATURE_INVALID")
            self.assertEqual(
                (root / "showcase" / "approved.json").read_bytes(), b"{}\n"
            )

            # 2. Signed by wrong key rejected.
            other_priv, _ = _generate_keypair()
            wrong_key_env = _sign_snapshot(other_priv, snap1)
            ev_path.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": wrong_key_env,
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                )
            self.assertEqual(ctx.exception.code, "SIGNATURE_INVALID")

            # 3. Valid revision 2 accepted.
            ev_path.write_text(
                json.dumps({"action": "showcase-approved-v1", "client_payload": env1}),
                encoding="utf-8",
            )
            self.assertEqual(
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                ),
                "update",
            )
            saved_v2 = (root / "showcase" / "approved.json").read_bytes()

            # 4. Identical replay of revision 2 is a no-op.
            self.assertEqual(
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                ),
                "noop",
            )
            self.assertEqual(
                (root / "showcase" / "approved.json").read_bytes(), saved_v2
            )

            # 5. Stale replay (revision 1 < 2), even validly signed, is rejected.
            snap_old = {
                "schema": 1,
                "revision": 1,
                "items": [_make_item("atlas-drafts", "planned", None, "V1")],
            }
            ev_path.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, snap_old),
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                )
            self.assertEqual(ctx.exception.code, "REVISION_STALE_REPLAY")
            self.assertEqual(
                (root / "showcase" / "approved.json").read_bytes(), saved_v2
            )

            # 6. Conflicting revision (revision 2 with different content, validly signed) rejected.
            snap_conflict = {
                "schema": 1,
                "revision": 2,
                "items": [_make_item("atlas-drafts", "deferred", None, "V2Alt")],
            }
            ev_path.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, snap_conflict),
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.process_workflow_input(
                    root,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev_path),
                    },
                )
            self.assertEqual(ctx.exception.code, "REVISION_CONFLICT")
            self.assertEqual(
                (root / "showcase" / "approved.json").read_bytes(), saved_v2
            )

            # 7. Downgrade back to {} rejected.
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.verify_approved_transition_bytes(
                    base_approved_bytes=saved_v2,
                    candidate_approved_bytes=b"{}\n",
                    public_key_bytes=self.pub_bytes,
                )
            self.assertEqual(ctx.exception.code, "REVISION_DOWNGRADE_FORBIDDEN")

    def test_strict_schema_duplicates_bounds_size_and_plain_text_rules(self) -> None:
        # Duplicate JSON keys rejected.
        raw_dup = (
            b'{"snapshot":{"schema":1,"schema":1,"revision":1,"items":[]},'
            b'"signature":"' + (b"A" * 86 + b"==") + b'"}'
        )
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.verify_envelope_json_bytes(raw_dup, public_key_bytes=self.pub_bytes)
        self.assertEqual(ctx.exception.code, "DUPLICATE_JSON_KEY")

        # Extra fields rejected at every level.
        base_snap = {
            "schema": 1,
            "revision": 1,
            "items": [_make_item("atlas-drafts", "planned", None, "Ok")],
        }
        extra_env = {**_sign_snapshot(self.priv, base_snap), "extra": 1}
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.verify_envelope_obj(extra_env, public_key_bytes=self.pub_bytes)
        self.assertEqual(ctx.exception.code, "ENVELOPE_SCHEMA_INVALID")

        extra_snap = {**deepcopy(base_snap), "source": "internal"}
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.verify_envelope_obj(
                _sign_snapshot(self.priv, extra_snap), public_key_bytes=self.pub_bytes
            )
        self.assertEqual(ctx.exception.code, "SNAPSHOT_SCHEMA_INVALID")

        # Boolean / zero / negative revision or schema rejected.
        for bad_schema, bad_rev in ((True, 1), (1, False), (1, 0), (1, -3), (2, 1)):
            bad = deepcopy(base_snap)
            bad["schema"] = bad_schema
            bad["revision"] = bad_rev
            with self.assertRaises(si.ShowcaseInputError):
                si.validate_snapshot_obj(bad)

        # Item count bounds: 0 and 25 rejected, 24 accepted.
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.validate_snapshot_obj({"schema": 1, "revision": 1, "items": []})
        self.assertEqual(ctx.exception.code, "SNAPSHOT_ITEMS_COUNT_INVALID")

        items_24 = [
            _make_item(f"item-{i:02d}", "planned", None, f"S{i}") for i in range(24)
        ]
        si.validate_snapshot_obj({"schema": 1, "revision": 1, "items": items_24})

        items_25 = [
            _make_item(f"item-{i:02d}", "planned", None, f"S{i}") for i in range(25)
        ]
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.validate_snapshot_obj({"schema": 1, "revision": 1, "items": items_25})
        self.assertEqual(ctx.exception.code, "SNAPSHOT_ITEMS_COUNT_INVALID")

        # ID rules and uniqueness.
        for bad_id in ("a", "1abc", "Upper", "bad_id", "a" * 41, "-dash"):
            bad = deepcopy(base_snap)
            bad["items"][0]["id"] = bad_id
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.validate_snapshot_obj(bad)
            self.assertEqual(ctx.exception.code, "ITEM_ID_INVALID")

        dup_ids = {
            "schema": 1,
            "revision": 1,
            "items": [
                _make_item("same-id", "planned", None, "A"),
                _make_item("same-id", "deferred", None, "B"),
            ],
        }
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.validate_snapshot_obj(dup_ids)
        self.assertEqual(ctx.exception.code, "ITEM_ID_DUPLICATE")

        # Tag <-> status invariants.
        for bad_status, bad_tag in (
            ("released", None),
            ("released", "0.28.0"),
            ("planned", "v0.28.0-alpha"),
            ("deferred", "v0.28.0-alpha"),
        ):
            bad = deepcopy(base_snap)
            bad["items"][0]["status"] = bad_status
            bad["items"][0]["tag"] = bad_tag
            with self.assertRaises(si.ShowcaseInputError):
                si.validate_snapshot_obj(bad)

        # Length limits: 1..90 title, 1..450 description.
        si.validate_plain_text("A" * 90, max_chars=90, lang="en", context="t")
        si.validate_plain_text("B" * 450, max_chars=450, lang="en", context="d")
        with self.assertRaises(si.ShowcaseInputError):
            si.validate_plain_text("A" * 91, max_chars=90, lang="en", context="t")
        with self.assertRaises(si.ShowcaseInputError):
            si.validate_plain_text("B" * 451, max_chars=450, lang="en", context="d")

        # Forbidden plain-text samples: Markdown, HTML, URLs, emails, paths, codes, PII.
        forbidden_samples = (
            ("en", "**Bold title**"),
            ("en", "Inline `code` sample"),
            ("en", "[Link](https://example.org)"),
            ("en", "<b>HTML tag</b>"),
            ("en", "Entity &amp; test"),
            ("en", "Visit https://example.com today"),
            ("en", "Open portal.example.io for details"),
            ("en", "Contact user@example.org"),
            ("en", "Connect to 192.168.1.10"),
            ("en", "Edit tools/showcase_render.py"),
            ("en", "File /home/runner/work/project"),
            ("en", "Commit 6f503017af updated"),
            ("en", "Ticket AB-1042 resolved"),
            ("en", "Release v0.28.0-alpha ready"),
            ("en", "Method runtimeFacade updated"),
            ("en", "Field clientPayload parsed"),
            ("en", "Call +1 555 234 5678"),
            ("en", "Account 368104345"),
            ("uk", "Текст з російською літерою ы"),
            ("en", "English text with Кириллица"),
        )
        for lang, sample in forbidden_samples:
            with self.subTest(lang=lang, sample=sample):
                with self.assertRaises(si.ShowcaseInputError):
                    si.validate_plain_text(
                        sample, max_chars=450, lang=lang, context="sample"
                    )

        # 48000-byte UTF-8 envelope limit.
        huge_items = []
        for idx in range(24):
            item = _make_item(f"bulk-item-{idx:02d}", "planned", None, "X")
            for lang in si.LOCALES:
                prefix = "Описание " if lang in ("ru", "uk") else ("说明" if lang == "zh-CN" else "Text ")
                fill_char = "я" if lang in ("ru", "uk") else ("策" if lang == "zh-CN" else "a")
                item["text"][lang] = [
                    prefix + fill_char * 50,
                    prefix + fill_char * 380,
                ]
            huge_items.append(item)
        huge_env = _sign_snapshot(
            self.priv, {"schema": 1, "revision": 1, "items": huge_items}
        )
        raw_huge = json.dumps(
            huge_env, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        self.assertGreater(len(raw_huge), 48_000)
        with self.assertRaises(si.ShowcaseInputError) as ctx:
            si.verify_envelope_obj(huge_env, public_key_bytes=self.pub_bytes)
        self.assertEqual(ctx.exception.code, "ENVELOPE_TOO_LARGE")


class ShowcaseProjectionAndWorkflowTests(unittest.TestCase):
    """End-to-end projection, release gating, 3-job parity, and bot PR integrity tests."""

    def setUp(self) -> None:
        self.priv, self.pub_b64 = _generate_keypair()

    def test_release_gating_status_transitions_projection_and_non_destructive_copy(self) -> None:
        with tempfile.TemporaryDirectory(prefix="approved-proj-") as td:
            repo = Path(td) / "repo"
            _init_git_fixture(repo, export_pub_b64=self.pub_b64)
            facts_path = Path(td) / "facts.json"

            # Use v0.28.0-alpha installer facts for the empty approval baseline.
            v28_facts = {
                "platforms": {
                    "win-x64": {
                        "tag": "v0.28.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.28.0-alpha.exe",
                        "size": 409_443_581,
                        "sha256": "ec89a743c51e1673142056c2aa236badb90ce9541ccd646a42757bcd332d63a9",
                        "published_at": "2026-12-13T10:00:00Z",
                    },
                    "mac-arm64": {
                        "tag": "v0.28.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg",
                        "size": 615_843_912,
                        "sha256": "36c570c646668bd13282856446a60cf1b4c57f5c5dd19a428894444bb5f458c8",
                        "published_at": "2026-12-13T10:00:00Z",
                    },
                    "mac-x64": {
                        "tag": "v0.28.0-alpha",
                        "filename": "GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg",
                        "size": 655_720_570,
                        "sha256": "e123e2b19255288106098fd855c040c01aced1aa7658ef0216eb8404bc3a1a84",
                        "published_at": "2026-12-13T10:00:00Z",
                    },
                }
            }
            facts_path.write_text(json.dumps(v28_facts), encoding="utf-8")
            # The fixture clears approved.json but inherits pages rendered with the live snapshot.
            # Establish the empty projection first, then require a stable second render.
            sr.render(repo, facts_path)
            self.assertEqual(sr.render(repo, facts_path), 0)

            baseline_changelog = (repo / "CHANGELOG.md").read_text(encoding="utf-8")
            baseline_guide = (repo / "docs/en/first-start.md").read_text(encoding="utf-8")

            # Revision 1: one v0.28 released, one premature v0.29 released, one planned, one deferred.
            rev1_snap = {
                "schema": 1,
                "revision": 1,
                "items": [
                    _make_item("live-presets", "released", "v0.28.0-alpha", "Live28"),
                    _make_item("future-analytics", "released", "v0.29.0-alpha", "Premature29"),
                    _make_item("atlas-drafts", "planned", None, "PlanA"),
                    _make_item("visual-builder", "deferred", None, "DefB"),
                ],
            }
            ev1 = Path(td) / "ev1.json"
            ev1.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, rev1_snap),
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                si.process_workflow_input(
                    repo,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev1),
                    },
                ),
                "update",
            )
            changed = sr.render(repo, facts_path)
            self.assertEqual(changed, 12)  # 6 READMEs + 3 landings + 3 roadmaps (guides & CHANGELOG untouched!)

            # CHANGELOG and first-start guides remain completely untouched.
            self.assertEqual((repo / "CHANGELOG.md").read_text(encoding="utf-8"), baseline_changelog)
            self.assertEqual((repo / "docs/en/first-start.md").read_text(encoding="utf-8"), baseline_guide)

            # Premature v0.29 item must NOT appear anywhere.
            for rel in ALL_GENERATED:
                content = (repo / rel).read_text(encoding="utf-8")
                self.assertNotIn("Premature29", content, rel)

            # Live28, PlanA, DefB must appear in all 6 READMEs alongside preserved base copy.
            for rel in READMES:
                content = (repo / rel).read_text(encoding="utf-8")
                self.assertIn("Live28", content, rel)
                self.assertIn("PlanA", content, rel)
                self.assertIn("DefB", content, rel)
                self.assertIn("FTMO", content, rel)  # Ordinary base text preserved

            # 3 landings have updated status cards and filter counts (+1 released, +1 planned, +1 deferred).
            en_html = (repo / "docs/en/index.html").read_text(encoding="utf-8")
            self.assertIn(">All tracks (19)</button>", en_html)
            self.assertIn(">Available (14)</button>", en_html)
            self.assertIn(">Planned (3)</button>", en_html)
            self.assertIn(">Deferred (2)</button>", en_html)

            # 3 roadmaps place items into their distinct sections.
            for d in SITE_DIRS:
                rm = (repo / d / "roadmap.md").read_text(encoding="utf-8")
                self.assertLess(rm.index("Live28"), rm.index("PlanA"))
                self.assertLess(rm.index("PlanA"), rm.index("DefB"))

            sp.run_showcase_static_checks(repo)

            # Partial delivery of v0.29.0-alpha (Windows + mac-arm64 only, mac-x64 still on v0.28.0-alpha)
            # must STILL withhold Premature29!
            partial_v29 = _make_facts(
                {
                    "win-x64": "v0.29.0-alpha",
                    "mac-arm64": "v0.29.0-alpha",
                    "mac-x64": "v0.28.0-alpha",
                }
            )
            facts_path.write_text(json.dumps(partial_v29), encoding="utf-8")
            sr.render(repo, facts_path)
            for rel in ALL_GENERATED:
                self.assertNotIn(
                    "Premature29", (repo / rel).read_text(encoding="utf-8"), rel
                )
            # Live28 (v0.28.0-alpha) stays visible while platforms are >= v0.28.0-alpha!
            self.assertIn("Live28", (repo / "README.md").read_text(encoding="utf-8"))
            sp.run_showcase_static_checks(repo)

            # Full delivery of v0.29.0-alpha across all 3 platforms on an ordinary run
            # (no new dispatch, reading persisted approved.json) reveals Premature29!
            full_v29 = _make_facts(
                {
                    "win-x64": "v0.29.0-alpha",
                    "mac-arm64": "v0.29.0-alpha",
                    "mac-x64": "v0.29.0-alpha",
                }
            )
            facts_path.write_text(json.dumps(full_v29), encoding="utf-8")
            self.assertEqual(
                si.process_workflow_input(repo, env={"GITHUB_EVENT_NAME": "workflow_run"}),
                "persisted",
            )
            sr.render(repo, facts_path)
            for rel in (*READMES, *(f"{d}/index.html" for d in SITE_DIRS), *(f"{d}/roadmap.md" for d in SITE_DIRS)):
                self.assertIn(
                    "Premature29", (repo / rel).read_text(encoding="utf-8"), rel
                )
            self.assertIn(
                ">Available (15)</button>",
                (repo / "docs/en/index.html").read_text(encoding="utf-8"),
            )
            sp.run_showcase_static_checks(repo)

            # Revision 2 status change: atlas-drafts moves from planned -> released (v0.29.0-alpha).
            rev2_snap = {
                "schema": 1,
                "revision": 2,
                "items": [
                    _make_item("live-presets", "released", "v0.28.0-alpha", "Live28"),
                    _make_item("future-analytics", "released", "v0.29.0-alpha", "Premature29"),
                    _make_item("atlas-drafts", "released", "v0.29.0-alpha", "PlanA"),
                    _make_item("visual-builder", "deferred", None, "DefB"),
                ],
            }
            ev2 = Path(td) / "ev2.json"
            ev2.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, rev2_snap),
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                si.process_workflow_input(
                    repo,
                    env={
                        "GITHUB_EVENT_NAME": "repository_dispatch",
                        "GITHUB_EVENT_PATH": str(ev2),
                    },
                ),
                "update",
            )
            sr.render(repo, facts_path)
            en_html_v2 = (repo / "docs/en/index.html").read_text(encoding="utf-8")
            self.assertIn(">Available (16)</button>", en_html_v2)
            self.assertIn(">Planned (2)</button>", en_html_v2)
            self.assertIn(">Deferred (2)</button>", en_html_v2)
            sp.run_showcase_static_checks(repo)

    def test_three_jobs_reproduce_identical_tree_and_integrity_verifies_candidate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="approved-3jobs-") as td:
            tdir = Path(td)
            origin = tdir / "origin"
            _init_git_fixture(origin, export_pub_b64=self.pub_b64)

            facts_path = tdir / "release-facts.json"
            facts_path.write_text(
                json.dumps(
                    _make_facts(
                        {
                            "win-x64": "v0.28.0-alpha",
                            "mac-arm64": "v0.28.0-alpha",
                            "mac-x64": "v0.28.0-alpha",
                        }
                    )
                ),
                encoding="utf-8",
            )

            snap = {
                "schema": 1,
                "revision": 1,
                "items": [
                    _make_item("atlas-drafts", "released", "v0.28.0-alpha", "Sync28"),
                    _make_item("next-horizon", "planned", None, "PlanNext"),
                ],
            }
            event_file = tdir / "dispatch-event.json"
            event_file.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, snap),
                    }
                ),
                encoding="utf-8",
            )
            dispatch_env = {
                "GITHUB_REPOSITORY": sp.CANONICAL_REPO,
                "GITHUB_REF": "refs/heads/main",
                "GITHUB_EVENT_NAME": "repository_dispatch",
                "GITHUB_EVENT_PATH": str(event_file),
            }

            # Simulate prepare, verify, and publish jobs independently from trusted main.
            results = []
            job_dirs = []
            for job_name in ("prepare", "verify", "publish"):
                job_wc = tdir / job_name
                _git(tdir, "clone", "-q", str(origin), str(job_wc))
                _git(job_wc, "config", "core.autocrlf", "false")
                self.assertEqual(
                    si.process_workflow_input(job_wc, env=dispatch_env), "update"
                )
                sr.render(job_wc, facts_path)
                ver = sp.verify_workspace(
                    job_wc,
                    release_json_path=facts_path,
                    run_static_checks=(job_name != "publish"),
                    env=dispatch_env,
                )
                results.append(ver)
                job_dirs.append(job_wc)

            self.assertTrue(results[0].has_delta)
            self.assertIn("showcase/approved.json", results[0].changed_paths)
            self.assertEqual(results[0].expected_tree_oid, results[1].expected_tree_oid)
            self.assertEqual(results[1].expected_tree_oid, results[2].expected_tree_oid)
            self.assertEqual(results[0].delta_digest, results[1].delta_digest)
            self.assertEqual(results[1].delta_digest, results[2].delta_digest)

            # Commit candidate on a bot PR branch, then simulate showcase-integrity.yml verifier.
            candidate = tdir / "candidate"
            _git(tdir, "clone", "-q", str(origin), str(candidate))
            _git(candidate, "config", "core.autocrlf", "false")
            for rel_path, content in results[0].changed_contents.items():
                (candidate / rel_path).write_bytes(content)
            _git(candidate, "add", "--update", "--", *results[0].changed_paths)
            _git(candidate, "commit", "-q", "-m", sp.SHOWCASE_PR_TITLE)
            candidate_tree = (
                _git(candidate, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
            )
            self.assertEqual(candidate_tree, results[0].expected_tree_oid)

            verifier = tdir / "verifier"
            _git(tdir, "clone", "-q", str(origin), str(verifier))
            _git(verifier, "config", "core.autocrlf", "false")
            outcome = si.verify_and_apply_candidate_file(
                verifier, candidate / "showcase" / "approved.json"
            )
            self.assertEqual(outcome, "update")
            sr.render(verifier, facts_path)
            _git(
                verifier,
                "add",
                "--update",
                "--",
                *READMES,
                "CHANGELOG.md",
                "docs/",
                "showcase/approved.json",
            )
            reproduced_tree = (
                _git(verifier, "write-tree").decode("ascii").strip()
            )
            self.assertEqual(reproduced_tree, candidate_tree)

            # Attacker cannot substitute export-key.pub inside candidate PR!
            rogue_priv, rogue_pub_b64 = _generate_keypair()
            rogue_candidate = tdir / "rogue-candidate"
            _git(tdir, "clone", "-q", str(origin), str(rogue_candidate))
            (rogue_candidate / "showcase" / "export-key.pub").write_text(
                rogue_pub_b64 + "\n", encoding="utf-8"
            )
            rogue_env = _sign_snapshot(rogue_priv, snap)
            (rogue_candidate / "showcase" / "approved.json").write_bytes(
                si.format_approved_envelope_bytes(
                    si.validate_snapshot_obj(snap)[0], rogue_env["signature"]
                )
            )
            verifier_clean = tdir / "verifier-clean"
            _git(tdir, "clone", "-q", str(origin), str(verifier_clean))
            with self.assertRaises(si.ShowcaseInputError) as ctx:
                si.verify_and_apply_candidate_file(
                    verifier_clean, rogue_candidate / "showcase" / "approved.json"
                )
            self.assertEqual(ctx.exception.code, "SIGNATURE_INVALID")

    def test_open_release_notes_pr_is_never_closed_or_overwritten(self) -> None:
        from test_showcase_publish import FakeClock, FakeGitHubAndPagesState, InMemoryTransport

        with tempfile.TemporaryDirectory(prefix="approved-pr-preserve-") as td:
            tdir = Path(td)
            repo = tdir / "repo"
            _init_git_fixture(repo, export_pub_b64=self.pub_b64)
            base_oid = _git(repo, "rev-parse", "HEAD").decode("ascii").strip()
            base_tree = _git(repo, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
            entries = sp._read_head_tree_entries(repo)
            blobs = {
                rel: (repo / rel).read_bytes().replace(b"\r\n", b"\n")
                for rel in sp.ALLOWED_SHOWCASE_PATHS
            }

            # Apply a valid signed approved snapshot update.
            snap = {
                "schema": 1,
                "revision": 1,
                "items": [_make_item("atlas-drafts", "planned", None, "PRSafe")],
            }
            ev = tdir / "ev.json"
            ev.write_text(
                json.dumps(
                    {
                        "action": "showcase-approved-v1",
                        "client_payload": _sign_snapshot(self.priv, snap),
                    }
                ),
                encoding="utf-8",
            )
            si.process_workflow_input(
                repo,
                env={
                    "GITHUB_EVENT_NAME": "repository_dispatch",
                    "GITHUB_EVENT_PATH": str(ev),
                },
            )
            facts_path = tdir / "facts.json"
            facts_path.write_text(
                json.dumps(
                    _make_facts(
                        {
                            "win-x64": "v0.28.0-alpha",
                            "mac-arm64": "v0.28.0-alpha",
                            "mac-x64": "v0.28.0-alpha",
                        }
                    )
                ),
                encoding="utf-8",
            )
            sr.render(repo, facts_path)

            state = FakeGitHubAndPagesState(
                base_oid=base_oid,
                base_tree_oid=base_tree,
                base_entries=entries,
                base_showcase_blobs=blobs,
            )
            self.assertIn("showcase/releases.json", entries)
            state.tree_entries_by_commit["7" * 40] = {
                **entries, "showcase/releases.json": ("100644", "4" * 40),
            }
            # Separate open PR carrying release notes on docs/showcase-notes-028
            state.pulls[77] = {
                "number": 77,
                "state": "open",
                "draft": False,
                "merged": False,
                "title": "docs: add release notes for v0.28.0-alpha",
                "body": "Updates showcase/releases.json",
                "user": {"id": 999999, "login": "release-author", "type": "User"},
                "head": {
                    "ref": "docs/showcase-notes-028",
                    "sha": "7" * 40,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
                "base": {
                    "ref": "main",
                    "sha": base_oid,
                    "repo": {"full_name": sp.CANONICAL_REPO},
                },
            }
            clock = FakeClock()
            receipt = sp.publish_showcase(
                repo,
                release_json_path=facts_path,
                token=state.expected_token,
                run_static_checks=True,
                transport=InMemoryTransport(state),
                env={"GITHUB_REPOSITORY": sp.CANONICAL_REPO},
                clock=clock,
                sleeper=clock.sleep,
            )
            self.assertEqual(receipt.status, "published_and_verified")
            self.assertIn("showcase/approved.json", receipt.changed_paths)
            self.assertEqual(state.pulls[77]["state"], "open")
            self.assertNotIn(77, state.close_pr_calls)


if __name__ == "__main__":
    unittest.main()
