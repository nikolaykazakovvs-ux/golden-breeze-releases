"""Check the active repository's VPS-only distribution policy using stdlib."""
import pathlib
import re
import sys
from urllib.parse import urlsplit

PUBLIC_SITE = "https://golden-breeze.cognitorops.com"
WEB_PATHS = ("/", "/uk/", "/en/")
REPO = "https://github.com/nikolaykazakovvs-ux/golden-breeze-releases"
OLD_SITE = "https://nikolaykazakovvs-ux.github.io/golden-breeze-releases"
READMES = ("README.md", "README.uk.md", "README.ru.md", "README.es.md", "README.pt-BR.md", "README.zh-CN.md")


def problems(root):
    def read(rel):
        try:
            return (root / rel).read_text(encoding="utf-8")
        except OSError:
            errors.append(f"Missing required file: {rel}")
            return ""

    errors = []
    public_links = {PUBLIC_SITE + path for path in WEB_PATHS}
    for rel in READMES:
        content = read(rel)
        urls = set(re.findall(r"\]\((https://[^)\s]+)\)", content))
        if not public_links <= urls:
            errors.append(f"{rel}: link to all three locale roots on VPS")
        if not any(urlsplit(u).fragment == "download" and u.split("#", 1)[0] in public_links for u in urls):
            errors.append(f"{rel}: link directly to official VPS download section")
        if OLD_SITE in content:
            errors.append(f"{rel}: obsolete Pages URL in live docs")
        if REPO + "/releases" not in urls:
            errors.append(f"{rel}: link to historic GitHub Releases index")
        if re.search(r"/releases/(?:download|tag|latest)\b|GoldenBreeze-FirstInstall-", content):
            errors.append(f"{rel}: pinned or direct installer references in live docs")
    for rel, path in zip(("docs/first-start.md", "docs/uk/first-start.md", "docs/en/first-start.md"), WEB_PATHS):
        t = read(rel)
        if PUBLIC_SITE + path + "#download)" not in t or OLD_SITE in t:
            errors.append(f"{rel}: link to its canonical VPS download section")
        if re.search(r"/releases/(?:download|tag|latest)\b|GoldenBreeze-FirstInstall-", t):
            errors.append(f"{rel}: pinned or direct installer references in live docs")

    for rel in ("docs/index.html", "docs/uk/index.html", "docs/en/index.html", "docs/styles.css",
                "docs/app.js", "docs/sitemap.xml", "CHANGELOG.md", "showcase/approved.json"):
        read(rel)
    for rel in ("showcase.yml", "showcase-release.yml", "showcase-integrity.yml", "publication-guide.md"):
        read(f"archive/github-pages-automation/{rel}")

    active = root / ".github/workflows"
    supported = {"showcase-integrity.yml"}
    actual = {p.name for p in active.iterdir() if p.suffix.lower() in {".yml", ".yaml"}} if active.is_dir() else set()
    if actual != supported:
        errors.append(f"Unexpected active workflow set: {sorted(actual)}")
    cfg = read(".github/workflows/showcase-integrity.yml")
    forbidden = re.compile(
        r"(?im)^\s*(?:workflow_run|release|schedule|repository_dispatch|pull_request_target|push|"
        r"pages|id-token|environment)\s*:|"
        r"actions/(?:deploy-pages|upload-pages-artifact|configure-pages|create-github-app-token)\b|"
        r"(?i:secrets\.|\bwrite-all\b|:\s*write\b|showcase_publish\.py)"
    )
    if forbidden.search(cfg) or "contents: read" not in cfg or "pull_request:" not in cfg:
        errors.append("The only active workflow must be an unprivileged pull-request check")
    if cfg.count("persist-credentials: false") != 2:
        errors.append("Neither checkout may keep credentials")
    if "./candidate/tools/" in cfg or "python3 -I -B candidate/" in cfg:
        errors.append("Run the verifier from the trusted PR base only")
    return errors


if __name__ == "__main__":
    issues = problems(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    if issues:
        print("\n".join(issues), file=sys.stderr)
    else:
        print("VPS-only links, historic files and read-only workflow: OK")
    raise SystemExit(bool(issues))
