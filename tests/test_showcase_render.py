"""Offline renderer integration tests. Run with python -B -m unittest discover -s tests."""

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/nikolaykazakovvs-ux/golden-breeze-releases"
SITE_DIRS = ("docs", "docs/uk", "docs/en")
READMES = ("README.md", "README.ru.md", "README.uk.md", "README.es.md", "README.pt-BR.md", "README.zh-CN.md")
OUTPUTS = (*READMES, *(f"{directory}/{name}" for directory in SITE_DIRS
                       for name in ("index.html", "first-start.md", "roadmap.md")), "CHANGELOG.md")
PLATFORMS = ("win-x64", "mac-arm64", "mac-x64")
BASELINE_TAG = "v0.27.0-alpha"
FIXTURE = {"platforms": {
    "win-x64": {"tag": BASELINE_TAG, "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha.exe",
                "size": 409_386_264, "sha256": "6e8d59728fbf554e0239055218db417576aa10dbc59c05506486277af8865cf0",
                "published_at": "2026-12-11T16:15:01Z"},
    "mac-arm64": {"tag": BASELINE_TAG, "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg",
                  "size": 615_609_561, "sha256": "e9bfa2a1d7343e3ae744817b3f81a0778e15ab3cc9c0dbaa4f1df3f12109843a",
                  "published_at": "2026-12-11T16:15:01Z"},
    "mac-x64": {"tag": BASELINE_TAG, "filename": "GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg",
                "size": 655_646_701, "sha256": "a3da159a1a50f60d0da4b56ba15c5a6a0c7f945fbba1d09bff9c8231ccc9ea70",
                "published_at": "2026-12-11T16:15:01Z"},
}}


def installer(platform, tag, day, size):
    suffix = ".exe" if platform == "win-x64" else f"-{platform}.dmg"
    return {
        "tag": tag, "filename": f"GoldenBreeze-FirstInstall-{tag[1:]}{suffix}",
        "size": size, "sha256": hashlib.sha256(f"{platform}/{tag}".encode()).hexdigest(),
        "published_at": f"2026-12-{day:02}T12:00:00Z",
    }


class ShowcaseRenderTest(unittest.TestCase):
    def setUp(self):
        scratch = self.enterContext(tempfile.TemporaryDirectory(dir=os.environ.get("SHOWCASE_TEST_TMP")))
        self.root = Path(scratch)
        self.facts = self.root / "facts.json"
        for dirname in ("assets", "docs", "showcase"):
            shutil.copytree(ROOT / dirname, self.root / dirname)
        for fname in (*READMES, "CHANGELOG.md"):
            shutil.copyfile(ROOT / fname, self.root / fname)

        # A newly approved source may be one automated PR ahead of the output.
        self.render()

    def run_script(self, name, *args):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", str(ROOT / "tools" / name), *map(str, args)],
                              cwd=self.root, capture_output=True, encoding="utf-8", timeout=30)

    def render(self, facts=FIXTURE, *, success=True):
        self.facts.write_text(json.dumps(facts, ensure_ascii=False), encoding="utf-8")
        proc = self.run_script("showcase_render.py", "--input", self.facts)
        if success:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
        return proc

    def check_parity(self):
        result = self.run_script("check_bilingual.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("errors=0 warnings=0", result.stdout)

    def snapshots(self):
        return {path: (self.root / path).read_bytes() for path in OUTPUTS}

    def read(self, path):
        return (self.root / path).read_text(encoding="utf-8")

    def save_json(self, path, value):
        (self.root / path).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def assert_current(self, facts):
        for path in (*READMES, *(f"{d}/{n}" for d in SITE_DIRS for n in ("index.html", "first-start.md"))):
            text = self.read(path)
            self.assertEqual(set(re.findall(r"\b[0-9a-f]{64}\b", text)),
                             {item["sha256"] for item in facts["platforms"].values()}, path)
            for item in facts["platforms"].values():
                with self.subTest(path=path, tag=item["tag"], file=item["filename"]):
                    self.assertIn(f'{REPO}/releases/download/{item["tag"]}/{item["filename"]}', text)
        for directory in SITE_DIRS:
            text = self.read(f"{directory}/index.html")
            win = facts["platforms"]["win-x64"]
            self.assertIn(f'aria-label="Golden Breeze {win["tag"]} · Windows x64"', text)
            self.assertIn(f'<code>{win["filename"]}</code>', text)  # FAQ uses the selected Windows artifact.

    def test_real_baseline_is_stable_and_table_keeps_four_columns(self):
        before = self.snapshots()
        self.assertIn("Updated storefront files: 0", self.render().stdout)
        self.assertEqual(self.snapshots(), before)
        self.check_parity()
        self.assert_current(FIXTURE)
        for path in READMES:
            rows = [line for line in self.read(path).splitlines() if line.startswith("|")]
            self.assertEqual(len(rows), 5, path)
            self.assertTrue(all(row.count("|") == 5 for row in rows), path)

    def test_split_tags_late_platform_rollback_and_idempotence(self):
        facts = deepcopy(FIXTURE)
        tag = "v0.28.1-alpha"
        facts["platforms"]["win-x64"] = installer("win-x64", tag, 12, 410_011_111)
        initial = self.snapshots()
        self.render(facts)
        self.check_parity()
        self.assert_current(facts)
        self.assertIn(f"[Release notes · {tag} · Windows x64]({REPO}/releases/tag/{tag})", self.read("README.md"))
        self.assertIn(f"**[{BASELINE_TAG} · macOS", self.read("README.md"))
        self.assertIn("410,011,111 bytes", self.read("README.md"))
        self.assertIn("2026-12-12", self.read("docs/en/index.html"))
        self.assertIn("2026-12-09", self.read("docs/en/index.html"))  # Roadmap has its own approval date.
        self.assertEqual(self.read("CHANGELOG.md").count(f"## [{tag}]"), 1)

        different = deepcopy(facts)
        different["platforms"]["mac-x64"] = installer("mac-x64", "v0.27.1-alpha", 13, 656_200_000)
        self.render(different)
        self.check_parity()
        self.assert_current(different)
        self.assertIn("Release notes · v0.27.1-alpha · macOS (Intel)", self.read("README.md"))

        # The same Windows tag later acquires Apple Silicon, while Intel keeps its own tag.
        different["platforms"]["mac-arm64"] = installer("mac-arm64", tag, 14, 616_000_000)
        self.render(different)
        self.check_parity()
        self.assert_current(different)
        history = self.read("CHANGELOG.md")
        self.assertEqual(history.count(f"## [{tag}]"), 1)
        self.assertIn("*Platforms: Windows x64, macOS (Apple Silicon).*", history)
        self.assertIn(f"## [{tag}]({REPO}/releases/tag/{tag}) — 2026-12-12", history)
        self.assertNotIn("The Control Desk’s **Wide**", self.read("README.md"))
        before = self.snapshots()
        self.assertIn("Updated storefront files: 0", self.render(different).stdout)
        self.assertEqual(self.snapshots(), before)

        self.render()  # Both unavailable tags fall back to the previous valid installers.
        self.check_parity()
        self.assert_current(FIXTURE)
        self.assertEqual(self.read("CHANGELOG.md"), history)
        for path in OUTPUTS[:-1]:
            self.assertEqual((self.root / path).read_bytes(), initial[path], path)
        self.assertIn("Updated storefront files: 0", self.render().stdout)

    def test_approved_release_copy_respects_platform_scope_and_enriches_history(self):
        tag = "v0.29.0"
        facts = deepcopy(FIXTURE)
        for platform, size in zip(PLATFORMS, (411_000_000, 617_000_000, 657_000_000), strict=True):
            facts["platforms"][platform] = installer(platform, tag, 16, size)
        self.render(facts)
        self.assertNotIn("The Control Desk’s **Wide**", self.read("README.md"))
        for directory in SITE_DIRS:
            guide = self.read(f"{directory}/first-start.md")
            self.assertIn("`v0.27.0-alpha`", guide)
            self.assertIn("`v0.26.1-alpha`", guide)
        path = "showcase/releases.json"
        notes = json.loads(self.read(path))
        entry = deepcopy(notes[BASELINE_TAG])
        entry["platforms"] = ["mac-arm64"]
        entry["history"] = {"Fixed": ["A & B."]}
        notes[tag] = entry
        self.save_json(path, notes)
        self.render(facts)
        self.check_parity()
        self.assertIn(f"**[{tag} · macOS (Apple Silicon)]", self.read("README.md"))
        self.assertIn(f"[Release notes · {tag} · Windows x64, macOS (Intel)]", self.read("README.md"))
        self.assertIn("### Fixed\n\n- A & B.", self.read("CHANGELOG.md"))
        self.assertEqual(self.read("CHANGELOG.md").count(f"## [{tag}]"), 1)
        self.assertNotIn('class="badge badge--released">Alpha<', self.read("docs/en/index.html"))
        self.assertIn("Updated storefront files: 0", self.render(facts).stdout)

    def test_late_platform_on_legacy_tag_preserves_the_historical_entry(self):
        tag = "v0.25.2-alpha"
        facts = deepcopy(FIXTURE)
        facts["platforms"]["mac-x64"] = installer("mac-x64", tag, 9, 652_000_000)

        def entry():
            history = self.read("CHANGELOG.md")
            return history[history.index(f"## [{tag}]"):history.index("## [v0.24.0-alpha]")]

        previous = entry()
        self.render(facts)
        self.check_parity()
        current = entry()
        self.assertIn("*Platforms: Windows x64.*", current)
        self.assertEqual(current.replace("\n*Additional platforms: macOS (Intel).*\n", ""), previous)
        self.assertIn("Updated storefront files: 0", self.render(facts).stdout)

    def test_project_edits_render_without_a_release_change(self):
        path = "showcase/project.json"
        project = json.loads(self.read(path))
        project["matrix_as_of"] = "2026-12-10"
        # Signed plans appear even if a different release is selected for the installers.
        approved = json.loads(self.read("showcase/approved.json")).get("snapshot", {}).get("items", [])
        planned = sum(row["status"] == "planned" for row in [*project["matrix"], *approved])
        before = self.read("docs/en/index.html")
        self.assertIn(f">Planned ({planned})</button>", before)
        total = re.search(r">All tracks \([0-9]+\)</button>", before)
        self.assertIsNotNone(total)
        self.assertNotEqual(project["matrix"][0]["status"], "planned")
        project["matrix"][0]["status"] = "planned"
        replacement = {"en": "FirstInstall & updates", "ru": "FirstInstall и обновления",
                       "uk": "FirstInstall і оновлення"}
        for lang, text in replacement.items():
            project["matrix"][0]["text"][lang][0] = text
        for lang in project["copy"]["readme"]["start"]:
            project["copy"]["readme"]["start"][lang][0] += " SHA-256."
        self.save_json(path, project)
        self.render()
        self.check_parity()
        landing = self.read("docs/en/index.html")
        self.assertIn("FirstInstall &amp; updates", landing)
        self.assertIn(f">Planned ({planned + 1})</button>", landing)
        self.assertIn(total.group(0), landing)
        self.assertIn("2026-12-10", landing)
        for path in READMES:
            self.assertRegex(self.read(path), r"(?m)^1\. .* SHA-256\.$")
        self.assertIn("Updated storefront files: 0", self.render().stdout)

    def test_invalid_snapshot_or_missing_translation_writes_nothing(self):
        before = self.snapshots()
        invalid = deepcopy(FIXTURE)
        del invalid["platforms"]["mac-x64"]
        self.assertIn("verified installers", self.render(invalid, success=False).stderr)
        invalid = deepcopy(FIXTURE)
        invalid["platforms"]["win-x64"]["filename"] = "../a.exe"
        self.assertIn("filename does not match", self.render(invalid, success=False).stderr)
        invalid = deepcopy(FIXTURE)
        invalid["platforms"]["win-x64"]["tag"] = "v1.2.3\" onclick=\"alert()"
        self.assertIn("invalid tag", self.render(invalid, success=False).stderr)
        path = "showcase/releases.json"
        notes = json.loads(self.read(path))
        good = deepcopy(notes)
        del notes[BASELINE_TAG]["highlights"]["pt-BR"]
        self.save_json(path, notes)
        self.assertIn("expected exactly", self.render(success=False).stderr)
        good[BASELINE_TAG]["highlights"]["en"][0] = "<iframe src='https://example.org'>"
        self.save_json(path, good)
        self.assertIn("safe text", self.render(success=False).stderr)
        self.assertEqual(self.snapshots(), before)

    def test_malformed_marker_does_not_apply_a_partial_update(self):
        path = self.root / "docs/en/roadmap.md"
        original = path.read_bytes()
        path.write_bytes(original.replace(b"<!-- /showcase:deferred -->", b"<!-- /showcase:unmatched -->"))
        before = self.snapshots()
        facts = deepcopy(FIXTURE)
        facts["platforms"]["win-x64"] = installer("win-x64", "v0.28.0-alpha", 12, 410_011_111)
        self.assertIn("missing or malformed blocks", self.render(facts, success=False).stderr)
        self.assertEqual(self.snapshots(), before)


if __name__ == "__main__":
    unittest.main()
