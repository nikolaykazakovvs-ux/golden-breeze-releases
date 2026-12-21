import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_vps_cutover import OLD_SITE, REPO, problems  # noqa: E402


class VpsOnlyDistribution(unittest.TestCase):
    def test_repository_contract(self):
        self.assertEqual(problems(ROOT), [])

    def test_old_urls_and_publish_workflow_are_rejected(self):
        with tempfile.TemporaryDirectory() as stage:
            root = pathlib.Path(stage)
            for directory in ("docs", "showcase", "archive", ".github"):
                shutil.copytree(ROOT / directory, root / directory)
            for source in ROOT.glob("README*.md"):
                shutil.copyfile(source, root / source.name)
            shutil.copyfile(ROOT / "CHANGELOG.md", root / "CHANGELOG.md")

            readme = root / "README.md"
            readme.write_text(readme.read_text() + f"\n[retired]({OLD_SITE}/)\n")
            guide = root / "docs/en/first-start.md"
            guide.write_text(guide.read_text() + f"\n[installer]({REPO}/releases/download/v0.1/installer.exe)\n")
            (root / ".github/workflows/showcase.yml").write_text("name: forbidden\n")
            issues = problems(root)
            self.assertTrue(any("obsolete Pages URL" in s for s in issues))
            self.assertTrue(any("Unexpected active workflow" in s for s in issues))
            self.assertTrue(any("pinned or direct installer" in s for s in issues))
