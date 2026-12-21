"""Compact re-runnable showcase parity check (stdlib only).

Extracts and compares actual release facts and link targets across trilingual
docs sets (RU vs UK vs EN) and all active README language versions:
  - Six required README editions: EN, UK, RU, ES, PT-BR, ZH-CN
  - Three required docs locales: RU (docs/), UK (docs/uk/), EN (docs/en/)
  - FirstInstall versions and download links per platform (Windows .exe,
    macOS .dmg for mac-arm64 / mac-x64); a release may carry any subset
  - Release tag URLs
  - SHA-256 installer checksums (cross-locale parity; exactly one per
    platform that has a download link in the same file, tied to the platform by
    the nearest preceding installer name; a SHA-256 with no installer name
    before it is an error)
  - Installer byte sizes (normalized digits, supporting local notations and '字节')
  - Language switcher mutual links and active language highlighting
  - HTML data-status counts, DOM IDs, lang / hreflang / canonical tags
  - Compact release label matching the version of the platform it refers to
    (data-platform on the label anchor, else the platform of the first download
    link; the version is that platform's first download link, the anchor tag must agree) and alpha status
  - Relative links and anchor validity
  - Minimum macOS version note ('macOS 14.0 (Sonoma)') nearby and before (or inside)
    every macOS .dmg download link across showcase HTML pages, READMEs and docs
  - Prohibition of '/releases/latest' in link targets

Usage: python tools/check_bilingual.py [repo_root]
       python tools/check_bilingual.py --self-test   (rules checked on examples)
Exit 0 = no errors. Prints ERROR/WARN lines and summary.
"""
import re
import sys
import pathlib
import unicodedata
from urllib.parse import urlsplit, unquote

SELF_TEST = "--self-test" in sys.argv[1:]
VPS_ONLY = "--vps-only" in sys.argv[1:]
_args = [a for a in sys.argv[1:] if a not in {"--self-test", "--vps-only"}]
ROOT = pathlib.Path(_args[0] if _args else ".").resolve()

README_LANGS = [
    ("README.md", "English"),
    ("README.uk.md", "Українська"),
    ("README.ru.md", "Русский"),
    ("README.es.md", "Español"),
    ("README.pt-BR.md", "Português (Brasil)"),
    ("README.zh-CN.md", "简体中文"),
]

DOC_TRIPLETS = [
    ("docs/index.html", "docs/uk/index.html", "docs/en/index.html"),
    ("docs/roadmap.md", "docs/uk/roadmap.md", "docs/en/roadmap.md"),
    ("docs/first-start.md", "docs/uk/first-start.md", "docs/en/first-start.md"),
]

# Keep DOC_PAIRS alias for compatibility if imported externally
DOC_PAIRS = [(ru, en) for ru, _uk, en in DOC_TRIPLETS] + [
    (ru, uk) for ru, uk, _en in DOC_TRIPLETS
]

BANNED_EN_CALQUES = [
    r"\bcontours?\b",
    r"\bposition care\b",
    r"\bclock proof\b",
    r"\barming\b",
]
CYR = re.compile(r"[\u0400-\u04FF]")
RU_ONLY_LETTERS = re.compile(r"[ъыэёЪЫЭЁ]")
errors, warns = [], []

existing_readmes = [p for p, _ in README_LANGS if (ROOT / p).exists()]
pending_readmes = [p for p, _ in README_LANGS if not (ROOT / p).exists()]
if pending_readmes:
    errors.append(f"Missing required README translations: {', '.join(pending_readmes)}")

missing_docs = [
    p for triplet in DOC_TRIPLETS for p in triplet if not (ROOT / p).exists()
]
if missing_docs:
    errors.append(f"Missing required docs files: {', '.join(missing_docs)}")


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def slug(h):
    h = re.sub(r"[`*_\[\]()]", "", h.strip().lower())
    h = "".join(
        c
        for c in h
        if c.isalnum() or c in " -" or unicodedata.category(c).startswith("L")
    )
    return h.replace(" ", "-")


def anchors_md(p):
    out, seen = set(), {}
    for line in text(p).splitlines():
        m = re.match(r"^#{1,6}\s+(.*)", line)
        if m:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            seen[s] = n + 1
            out.add(s if n == 0 else f"{s}-{n}")
    return out


def anchors_html(p):
    return set(re.findall(r'\bid="([^"]+)"', text(p)))


def links(p):
    t = text(p)
    if p.endswith(".md"):
        return re.findall(r"\]\(([^)\s]+)", t) + re.findall(r'(?:src|href)="([^"]+)"', t)
    return re.findall(r'(?:href|src)="([^"]+)"', t)


PLATFORM_ORDER = ("win-x64", "mac-arm64", "mac-x64")
INSTALLER_RE = re.compile(
    r"GoldenBreeze-FirstInstall-(?P<v>[0-9a-zA-Z.]+(?:-[0-9a-zA-Z.]+)*?)"
    r"(?:-(?P<mac>mac-arm64|mac-x64)\.dmg|\.exe)"
)
DOWNLOAD_RE = re.compile(
    r"releases/download/v?(?P<tag>[^/\s\"'<>)]+)/" + INSTALLER_RE.pattern
)


def extract_first_install_versions(t):
    return [m.group("v") for m in INSTALLER_RE.finditer(t)]


def platform_versions(t):
    """platform -> set of versions named by installer file names (.exe / .dmg)."""
    out = {}
    for m in INSTALLER_RE.finditer(t):
        out.setdefault(m.group("mac") or "win-x64", set()).add(m.group("v"))
    return out


DMG_TOKEN_RE = re.compile(r"GoldenBreeze-FirstInstall-[0-9A-Za-z._-]*\.dmg(?![0-9A-Za-z_-])")
MACOS_MIN_RE = re.compile(r"macOS\s+14\.0\s*[\(\uff08]Sonoma[\)\uff09]")
HTML_DMG_LINK_RE = re.compile(
    r'<a\b[^>]*\bhref="[^"]*releases/download/[^"]*'
    r'GoldenBreeze-FirstInstall-[^"]*-mac-(?:arm64|x64)\.dmg"[^>]*>(?P<inner>.*?)</a>',
    re.DOTALL,
)
MD_DMG_LINK_RE = re.compile(
    r'\[(?P<inner>[^\]]*)\]\([^)\s]*releases/download/[^)\s]*'
    r'GoldenBreeze-FirstInstall-[^)\s]*-mac-(?:arm64|x64)\.dmg\)'
)


def macos_min_version_errors(name, t, html=False):
    """Every macOS .dmg download link must have 'macOS 14.0 (Sonoma)' nearby before it (or inside the link)."""
    errs = []
    link_re = HTML_DMG_LINK_RE if html else MD_DMG_LINK_RE
    for m in link_re.finditer(t):
        if MACOS_MIN_RE.search(m.group("inner")):
            continue
        before = t[max(0, m.start() - 1000) : m.start()]
        if html:
            before = re.split(
                r"(?i)</section>|<h[2-4]\b|</tr>|</table>|<div\b[^>]*panel-card",
                before,
            )[-1]
            before = re.sub(r"(?is)<a\b[^>]*>.*?</a>", " ", before)
        else:
            before = re.split(r"(?m)^(?:#{1,6}\s|---\s*$)", before)[-1]
            before = re.sub(r"\[[^\]]*\]\([^)\s]+\)", " ", before)
            before = re.sub(r"(?is)<a\b[^>]*>.*?</a>", " ", before)
        if not MACOS_MIN_RE.search(before):
            line_no = t.count("\n", 0, m.start()) + 1
            errs.append(
                f"{name}:{line_no}: macOS .dmg download link missing nearby preceding minimum version note 'macOS 14.0 (Sonoma)'"
            )
    return errs


def download_platforms(t):
    """Platforms that have at least one download link (releases/download/...)."""
    return {m.group("mac") or "win-x64" for m in DOWNLOAD_RE.finditer(t)}


def current_versions(t):
    """platform -> version of the FIRST download link of that platform in document order."""
    out = {}
    for m in DOWNLOAD_RE.finditer(t):
        out.setdefault(m.group("mac") or "win-x64", m.group("v"))
    return out


def sha_map(t):
    """(platform -> set of SHA-256, set of SHA-256 not tied to any installer name).

    A checksum belongs to the platform of the nearest installer file name
    (.exe / .dmg, also inside a .sha256 link) that precedes it in the text.
    """
    marks = [(m.start(), m.group("mac") or "win-x64") for m in INSTALLER_RE.finditer(t)]
    by, orphan = {}, set()
    for m in re.finditer(r"\b[a-fA-F0-9]{64}\b", t):
        prev = [pl for pos, pl in marks if pos < m.start()]
        if prev:
            by.setdefault(prev[-1], set()).add(m.group(0).lower())
        else:
            orphan.add(m.group(0).lower())
    return by, orphan


def facts_errors(name, t, html=False):
    """Intra-file rules for installer facts. Returns a list of error strings."""
    errs = []
    pv = platform_versions(t)
    dl = download_platforms(t)
    by, orphan = sha_map(t)
    for plat in sorted(dl):
        n = len(by.get(plat, ()))
        if n == 0:
            errs.append(f"{name}: missing SHA-256 checksum for {plat} (it has a download link)")
        elif n > 1:
            errs.append(f"{name}: extra SHA-256 checksum: {n} distinct values for {plat}: {sorted(by[plat])}")
    for plat in sorted(set(by) - dl):  # file names mentioned without a link: at most one SHA
        if len(by[plat]) > 1:
            errs.append(f"{name}: extra SHA-256 checksum: {len(by[plat])} distinct values for {plat}: {sorted(by[plat])}")
    if orphan:
        errs.append(f"{name}: SHA-256 checksum not tied to any installer name: {sorted(orphan)}")
    owners = {}
    for plat, vals in by.items():
        for v in vals:
            owners.setdefault(v, set()).add(plat)
    for v, plats in sorted(owners.items()):
        if len(plats) > 1:
            errs.append(f"{name}: the same SHA-256 {v} is given for several platforms {sorted(plats)}")
    for tok in DMG_TOKEN_RE.findall(t):
        if not INSTALLER_RE.fullmatch(tok):
            errs.append(f"{name}: unknown macOS platform in installer name {tok}")
    if not html:
        for plat, vers in pv.items():
            if len(vers) > 1:
                errs.append(f"{name}: multiple conflicting FirstInstall versions for {plat}: {vers}")
    for m in DOWNLOAD_RE.finditer(t):
        if m.group("tag") != m.group("v"):
            errs.append(
                f"{name}: download link tag v{m.group('tag')} does not match file version {m.group('v')}"
            )
    return errs


def parity_errors(ref_name, ref_t, name, t, html_exempt=False):
    """Cross-file parity of platforms, versions and checksums (platform -> SHA)."""
    errs = []
    a, b = platform_versions(ref_t), platform_versions(t)
    if set(a) != set(b):
        errs.append(f"Platform set mismatch between {ref_name} ({sorted(a)}) and {name} ({sorted(b)})")
    for plat in sorted(set(a) & set(b)):
        if a[plat] != b[plat]:
            errs.append(
                f"FirstInstall versions mismatch for {plat} between {ref_name} ({a[plat]}) and {name} ({b[plat]})"
            )
    sa, sb = sha_map(ref_t)[0], sha_map(t)[0]
    if sa != sb:
        errs.append(f"SHA-256 per platform mismatch between {ref_name} ({sa}) and {name} ({sb})")
    return errs


def readme_page_errors(r_name, r_t, p_name, p_t):
    """README vs showcase page: same platforms, same current version and SHA per platform."""
    errs = []
    a, b = current_versions(r_t), current_versions(p_t)
    if set(a) != set(b):
        errs.append(f"Download platform set mismatch between {r_name} ({sorted(a)}) and {p_name} ({sorted(b)})")
    for plat in sorted(set(a) & set(b)):
        if a[plat] != b[plat]:
            errs.append(f"Current {plat} version mismatch between {r_name} ({a[plat]}) and {p_name} ({b[plat]})")
    sa, sb = sha_map(r_t)[0], sha_map(p_t)[0]
    for plat in sorted(set(sa) - set(b)):
        errs.append(f"{r_name} gives a SHA-256 for {plat}, which {p_name} does not offer for download")
    for plat in sorted(set(a) & set(b)):
        if sa.get(plat) != sb.get(plat):
            errs.append(
                f"SHA-256 mismatch for {plat} between {r_name} ({sorted(sa.get(plat, []))}) "
                f"and {p_name} ({sorted(sb.get(plat, []))})"
            )
    return errs


def extract_release_tags(t):
    return re.findall(r"/releases/tag/v?([0-9a-zA-Z.-]+)", t)


def extract_byte_sizes(t):
    sizes = re.finditer(
        r"(?P<ticks>`*)(?P<size>\d[\d\s\u00a0,.]*\d)(?P=ticks)"
        r"\s*(?:байт\w*|bytes?|Б|B|字节)\b",
        t,
        re.IGNORECASE,
    )
    cleaned = set()
    for match in sizes:
        digits = re.sub(r"[\s\u00a0,.]", "", match.group("size"))
        if len(digits) >= 6:  # only substantial file byte counts
            cleaned.add(digits)
    return cleaned


LABEL_ANCHOR_RE = re.compile(
    r"<a\b(?P<attrs>[^>]*)>(?:(?!</a>).)*?"
    r'<span class="header-release-btn__short"[^>]*>(?P<label>[^<]+)</span>',
    re.DOTALL,
)


def extract_compact_label(t):
    m = re.search(r'<span class="header-release-btn__short"[^>]*>([^<]+)</span>', t)
    return m.group(1).strip() if m else None


def label_data_platform(t):
    m = LABEL_ANCHOR_RE.search(t)
    dp = re.search(r'data-platform="([^"]+)"', m.group("attrs")) if m else None
    return dp.group(1) if dp else None


def label_reference(t):
    """Version the compact label must match: (version, description) or (None, error).

    Platform: data-platform on the label anchor, else the platform of the first
    download link in the document. Version: that platform's first download link.
    A release tag in the label anchor must agree with that version.
    """
    cur = current_versions(t)
    m = LABEL_ANCHOR_RE.search(t)
    attrs = m.group("attrs") if m else ""
    dp = re.search(r'data-platform="([^"]+)"', attrs)
    tag = re.search(r'releases/tag/v?([0-9a-zA-Z.-]+)', attrs)
    if dp:
        plat = dp.group(1)
        if plat not in PLATFORM_ORDER:
            return None, f"unknown data-platform {plat!r} on the release label"
        if plat not in cur:
            return None, f"release label is for {plat} but the page has no {plat} download link"
    elif cur:
        first = DOWNLOAD_RE.search(t)
        plat = first.group("mac") or "win-x64"
    else:
        if tag:
            return tag.group(1), "the label link tag"
        fallback = extract_release_tags(t)
        return (fallback[0], "first release tag") if fallback else (None, None)
    ver = cur[plat]
    if tag and tag.group(1) != ver:
        return None, f"label link tag v{tag.group(1)} differs from the {plat} download version {ver}"
    return ver, plat


def label_errors(label, t):
    if not label:
        return ["compact release label not found"]
    errs = []
    ver, why = label_reference(t)
    if ver is None:
        return [why] if why else errs
    m_ver = re.match(r"^v?(\d+\.\d+)", ver)
    if m_ver and not re.match(rf"^v{re.escape(m_ver.group(1))}(?![0-9])", label):
        errs.append(
            f"Compact label '{label}' does not match release prefix 'v{m_ver.group(1)}' (version {ver}, from {why})"
        )
    if "alpha" in ver.lower() and "alpha" not in label.lower():
        errs.append(f"Compact label '{label}' lost alpha designation for prerelease {ver} ({why})")
    return errs


def self_test():
    sha = lambda c: " " + c * 64 + " "
    def dl(tag, name):
        return f'<a href="https://x/releases/download/v{tag}/{name}">d</a>'
    win = lambda v: dl(v, f"GoldenBreeze-FirstInstall-{v}.exe")
    arm = lambda v: dl(v, f"GoldenBreeze-FirstInstall-{v}-mac-arm64.dmg")
    x64 = lambda v: dl(v, f"GoldenBreeze-FirstInstall-{v}-mac-x64.dmg")
    lbl = lambda attrs, text: (
        f'<a {attrs}><span class="header-release-btn__full">f</span>'
        f'<span class="header-release-btn__short">{text}</span></a>'
    )
    fails = []
    def expect(name, errs, want_errors):
        if bool(errs) != want_errors:
            fails.append(f"{name}: errors={errs}")
    V, M = "0.21.1-alpha", "0.22.0-alpha"
    A, B, C = "a", "b", "c"
    W = lambda v, c: win(v) + sha(c)       # Windows download + its checksum
    AR = lambda v, c: arm(v) + sha(c)
    X6 = lambda v, c: x64(v) + sha(c)
    OK, BAD = False, True
    size_cases = [
        ("(`408 608 136` байт / `389,7 МиБ`)", {"408608136"}),
        ("(`408 608 137` байт / `389,7 МиБ`)", {"408608137"}),
        ("`408,608,136` bytes; `389.123.456` B", {"408608136", "389123456"}),
        ("408,608,136 bytes; 389.123.456 Б; 100 000 000 字节; 123 B",
         {"408608136", "389123456", "100000000"}),
    ]
    for sample, expected in size_cases:
        actual = extract_byte_sizes(sample)
        if actual != expected:
            fails.append(f"byte sizes in {sample!r}: got {sorted(actual)}, expected {sorted(expected)}")
    expect("windows-only", facts_errors("w", W(V, A)), OK)
    expect("macos-only", facts_errors("m", AR(M, A) + X6(M, B)), OK)
    expect("macos-arm64-only", facts_errors("m1", AR(M, A)), OK)
    expect("three platforms", facts_errors("all", W(V, A) + AR(M, B) + X6(M, C)), OK)
    expect("extra checksum", facts_errors("x", W(V, A) + sha(B)), BAD)
    expect("extra checksum on mac-only", facts_errors("x2", AR(M, A) + sha(B)), BAD)
    expect("N1 SHA before the first installer name plus the platform's SHA", facts_errors("n1", sha(B) + W(V, A)), BAD)
    expect("N1b lone SHA with no installer name", facts_errors("n1b", sha(B)), BAD)
    expect("N1c orphan next to a full macOS block", facts_errors("n1c", sha(C) + AR(M, A) + X6(M, B)), BAD)
    expect("M2 x64 checksum missing", facts_errors("m2", AR(M, A) + x64(M)), BAD)
    expect("M2c same checksum for two platforms", facts_errors("m2c", AR(M, A) + X6(M, A)), BAD)
    expect("M2d macos without any checksum", facts_errors("m2d", arm(M) + x64(M)), BAD)
    expect("M5 arm64 and x64 checksums swapped in parity",
           parity_errors("a", AR(M, A) + X6(M, B), "b", AR(M, B) + X6(M, A)), BAD)
    expect("W11 .dmg name in text does not lift the Windows limit",
           facts_errors("w11", " GoldenBreeze-FirstInstall-0.22.0-alpha-mac-arm64.dmg " + W(V, A) + sha(B)), BAD)
    expect("M10 unknown macOS platform", facts_errors("m10", AR(V, A) + " GoldenBreeze-FirstInstall-0.22.0-alpha-mac-universal.dmg"), BAD)
    expect("M11 .dmg without platform", facts_errors("m11", W(V, A) + " GoldenBreeze-FirstInstall-0.22.0-alpha.dmg"), BAD)
    expect("tag differs from file version", facts_errors("t", dl(M, f"GoldenBreeze-FirstInstall-{V}.exe") + sha(A)), BAD)
    expect("two versions of one platform", facts_errors("v", W(V, A) + win("0.20.0-alpha")), BAD)
    expect("different versions across platforms", facts_errors("d", W(V, A) + AR(M, B)), OK)
    expect("parity ok", parity_errors("a", W(V, A), "b", W(V, A)), OK)
    expect("parity version differs", parity_errors("a", W(V, A), "b", W("0.20.0-alpha", A)), BAD)
    expect("parity platform missing", parity_errors("a", win(V) + arm(M), "b", win(V)), BAD)
    expect("parity checksum differs", parity_errors("a", AR(M, A), "b", AR(M, B)), BAD)
    # README vs page (M3, M3b)
    expect("readme-page ok", readme_page_errors("r", W(V, A) + AR(M, B), "p", W(V, A) + AR(M, B)), OK)
    expect("M3 readme-page version differs", readme_page_errors("r", W(V, A), "p", W(M, A)), BAD)
    expect("M3b readme-page checksum differs", readme_page_errors("r", W(V, A), "p", W(V, B)), BAD)
    expect("readme-page platform set differs", readme_page_errors("r", W(V, A) + AR(M, B), "p", W(V, A)), BAD)
    expect("readme SHA for a platform without a download link on the page",
           readme_page_errors("r", W(V, A) + " GoldenBreeze-FirstInstall-0.22.0-alpha-mac-arm64.dmg " + sha(B), "p", W(V, A)), BAD)
    expect("page history does not hide the current version",
           readme_page_errors("r", W(V, A), "p", W(V, A) + win("0.20.0-alpha")), OK)
    tag = lambda v: f'class="header-release-btn" href="https://x/releases/tag/v{v}"'
    expect("label windows", label_errors("v0.21-alpha", lbl(tag(V), "v0.21-alpha") + win(V)), OK)
    expect("label macos-only", label_errors("v0.22-alpha", lbl(tag(M), "v0.22-alpha") + arm(M)), OK)
    expect("label stale vs link tag", label_errors("v0.21-alpha", lbl(tag(M), "v0.21-alpha") + arm(M) + win(V)), BAD)
    expect("W6 label and its tag stale, downloads newer",
           label_errors("v0.21-alpha", lbl(tag(V), "v0.21-alpha") + win("0.22.0-alpha")), BAD)
    expect("W6b label stale, no tag, downloads newer",
           label_errors("v0.21-alpha", lbl("", "v0.21-alpha") + win("0.22.0-alpha")), BAD)
    expect("W9 label to /releases uses first download, not the oldest in history",
           label_errors("v0.21-alpha", lbl('href="https://x/releases"', "v0.21-alpha") + win(V) + win("0.11.0-alpha")), OK)
    expect("label by data-platform", label_errors("v0.22-alpha", lbl('data-platform="mac-arm64"', "v0.22-alpha") + win(V) + arm(M)), OK)
    expect("label wrong data-platform", label_errors("v0.22-alpha", lbl('data-platform="win-x64"', "v0.22-alpha") + win(V) + arm(M)), BAD)
    expect("label data-platform absent download", label_errors("v0.22-alpha", lbl('data-platform="mac-x64"', "v0.22-alpha") + arm(M)), BAD)
    expect("label data-platform tag disagrees with that platform",
           label_errors("v0.22-alpha", lbl(f'data-platform="mac-arm64" href="https://x/releases/tag/v{V}"', "v0.22-alpha") + arm(M)), BAD)
    expect("label without platform picks first download", label_errors("v0.21-alpha", lbl("", "v0.21-alpha") + win(V) + arm(M)), OK)
    expect("label lost alpha", label_errors("v0.22", lbl(tag(M), "v0.22") + arm(M)), BAD)
    expect("label empty", label_errors("", lbl(tag(V), "") + win(V)), BAD)
    expect("label None", label_errors(None, win(V)), BAD)
    expect("label prefix boundary 0.2 vs v0.22", label_errors("v0.22-alpha", lbl("", "v0.22-alpha") + win("0.2.1-alpha")), BAD)
    # macOS minimum version note next to / before every .dmg download link
    arm_url = f"https://x/releases/download/v{M}/GoldenBreeze-FirstInstall-{M}-mac-arm64.dmg"
    x64_url = f"https://x/releases/download/v{M}/GoldenBreeze-FirstInstall-{M}-mac-x64.dmg"
    expect("mac-min html missing note", macos_min_version_errors("h1", f'<a href="{arm_url}">Download .dmg</a>', html=True), BAD)
    expect("mac-min html note inside link", macos_min_version_errors("h2", f'<a href="{arm_url}">Download .dmg · macOS 14.0 (Sonoma) or later</a>', html=True), OK)
    expect("mac-min html note in preceding paragraph",
           macos_min_version_errors("h3", f'<p>Requires macOS 14.0 (Sonoma) or later.</p><ul><li><a href="{arm_url}">arm64</a></li><li><a href="{x64_url}">x64</a></li></ul>', html=True), OK)
    expect("mac-min html note only after link",
           macos_min_version_errors("h4", f'<a href="{arm_url}">Download .dmg</a><p>macOS 14.0 (Sonoma) or later</p>', html=True), BAD)
    expect("mac-min html note does not leak from previous link",
           macos_min_version_errors("h5", f'<a href="{arm_url}">arm64 · macOS 14.0 (Sonoma) or later</a><a href="{x64_url}">x64</a>', html=True), BAD)
    expect("mac-min html note does not cross table row",
           macos_min_version_errors("h6", f'<tr><td>macOS 14.0 (Sonoma) or later</td></tr><tr><td><a href="{arm_url}">arm64</a></td></tr>', html=True), BAD)
    expect("mac-min html bare 14.0 without Sonoma",
           macos_min_version_errors("h7", f'<p>macOS 14.0 or later</p><a href="{arm_url}">arm64</a>', html=True), BAD)
    expect("mac-min md missing note", macos_min_version_errors("m1", f"[Download]({arm_url})", html=False), BAD)
    expect("mac-min md note before links",
           macos_min_version_errors("m2", f"<p>Requires macOS 14.0 (Sonoma) or later.</p>\n[arm64]({arm_url}) · [x64]({x64_url})", html=False), OK)
    expect("mac-min md zh fullwidth parens",
           macos_min_version_errors("m3", f"需要 macOS 14.0（Sonoma）或更高版本。\n- [arm64]({arm_url})", html=False), OK)
    expect("mac-min md note only after link",
           macos_min_version_errors("m4", f"[arm64]({arm_url})\nRequires macOS 14.0 (Sonoma) or later.", html=False), BAD)
    expect("mac-min md note separated by heading",
           macos_min_version_errors("m5", f"Requires macOS 14.0 (Sonoma) or later.\n## Downloads\n[arm64]({arm_url})", html=False), BAD)
    for f in fails:
        print("SELF-TEST FAIL", f)
    print(f"self-test: failures={len(fails)}")
    return 1 if fails else 0


if SELF_TEST:
    sys.exit(self_test())

all_docs = sorted(
    set(existing_readmes)
    | {x for triplet in DOC_TRIPLETS for x in triplet if (ROOT / x).exists()}
    | {"docs/github-pages.md", "docs/CONTENT-MAINTENANCE.md"}
)

# 1. Structural link and anchor checks across all docs
for p in all_docs:
    base = (ROOT / p).parent
    for l in links(p):
        if "/releases/latest" in l:
            errors.append(f"{p}: forbidden '/releases/latest' link target {l}")
        u = urlsplit(l)
        if u.scheme or l.startswith("mailto:"):
            continue
        target = (base / unquote(u.path)).resolve() if u.path else (ROOT / p).resolve()
        if u.path:
            if not target.exists():
                errors.append(f"{p}: broken relative link {l}")
                continue
        if (
            p.startswith("docs/")
            and u.path
            and not str(target).startswith(str((ROOT / "docs").resolve()))
        ):
            warns.append(
                f"{p}: link leaves Pages root /docs (works on GitHub, 404 on Pages): {l}"
            )
        if u.fragment and target.is_file():
            rel = target.relative_to(ROOT).as_posix()
            ids = (
                anchors_html(rel)
                if rel.endswith(".html")
                else anchors_md(rel)
                if rel.endswith(".md")
                else None
            )
            if ids is not None and u.fragment not in ids:
                errors.append(f"{p}: missing anchor #{u.fragment} in {rel}")

# 2. Language switcher and mutual links validation in existing READMEs
for p, my_lang in README_LANGS:
    if p not in existing_readmes:
        continue
    t = text(p)
    for target_p, lang_name in README_LANGS:
        if target_p == p:
            if f"<strong>{lang_name}</strong>" not in t and f"<b>{lang_name}</b>" not in t:
                errors.append(f"{p}: active language '{lang_name}' must be formatted with strong/b without link")
        else:
            if f'href="{target_p}"' not in t:
                errors.append(f"{p}: missing link to {target_p} ({lang_name})")

# 3. Dynamic fact parity across all active READMEs
if existing_readmes and not VPS_ONLY:
    ref_r = "README.md" if "README.md" in existing_readmes else existing_readmes[0]
    ref_t = text(ref_r)
    ref_tags = set(extract_release_tags(ref_t))
    ref_bytes = extract_byte_sizes(ref_t)

    for r in existing_readmes:
        tr = text(r)
        errors.extend(facts_errors(r, tr))
        errors.extend(macos_min_version_errors(r, tr, html=False))
        errors.extend(parity_errors(ref_r, ref_t, r, tr))

        r_tags = set(extract_release_tags(tr))
        if r_tags != ref_tags:
            errors.append(f"Release tags mismatch between {r} ({r_tags}) and {ref_r} ({ref_tags})")

        r_bytes = extract_byte_sizes(tr)
        if r_bytes != ref_bytes:
            errors.append(f"Installer byte size mismatch between {r} ({r_bytes}) and {ref_r} ({ref_bytes})")

# 3b. README vs showcase pages: same platforms, current version and SHA per platform
if "README.md" in existing_readmes and not VPS_ONLY:
    for page in DOC_TRIPLETS[0]:
        if (ROOT / page).exists():
            errors.extend(readme_page_errors("README.md", text("README.md"), page, text(page)))

# 4. Dynamic fact parity and consistency across documentation triplets (RU vs UK vs EN)
for ru, uk, en in DOC_TRIPLETS:
    if not ((ROOT / ru).exists() and (ROOT / uk).exists() and (ROOT / en).exists()):
        continue
    tr, tu, te = text(ru), text(uk), text(en)
    locales = [(ru, tr, "ru"), (uk, tu, "uk"), (en, te, "en")]

    # --- Installer facts per platform (versions, SHA-256) ---
    for loc_path, loc_text, _ in locales:
        errors.extend(facts_errors(loc_path, loc_text, html=loc_path.endswith(".html")))
        errors.extend(macos_min_version_errors(loc_path, loc_text, html=loc_path.endswith(".html")))
        if loc_path != ru:
            errors.extend(parity_errors(ru, tr, loc_path, loc_text))

    # --- Release tags & sizes ---
    tags_ru = set(extract_release_tags(tr))
    bytes_ru = extract_byte_sizes(tr)

    for loc_path, loc_text, _ in locales:
        tags_loc = set(extract_release_tags(loc_text))
        if tags_loc != tags_ru:
            errors.append(f"Release tags mismatch between {ru} ({tags_ru}) and {loc_path} ({tags_loc})")

        bytes_loc = extract_byte_sizes(loc_text)
        if bytes_loc != bytes_ru:
            errors.append(f"Installer byte size mismatch between {ru} ({bytes_ru}) and {loc_path} ({bytes_loc})")

    # --- English quality checks (as non-blocking WARN) ---
    te_prose = re.sub(r"<[^>]+>", " ", te) if en.endswith(".html") else te
    for pat in BANNED_EN_CALQUES:
        if re.search(pat, te_prose, flags=re.IGNORECASE):
            warns.append(f"{en}: literal calque/jargon warning matching {pat!r}")

    # --- Ukrainian quality check (Russian-only letters in UK docs) ---
    for i, line in enumerate(tu.splitlines(), 1):
        if (
            RU_ONLY_LETTERS.search(line)
            and 'lang="ru"' not in line
            and "Русск" not in line
        ):
            errors.append(f"{uk}:{i}: Russian-only letters [ъыэё] found in Ukrainian document")

    # --- HTML Structure & Metadata ---
    if ru.endswith(".html"):
        for st in ("released", "inprogress", "planned", "deferred"):
            c_ru = len(re.findall(f'data-status="{st}"', tr))
            c_uk = len(re.findall(f'data-status="{st}"', tu))
            c_en = len(re.findall(f'data-status="{st}"', te))
            if not (c_ru == c_uk == c_en):
                errors.append(f"data-status {st}: RU={c_ru} UK={c_uk} EN={c_en}")

        ids_ru = set(re.findall(r'\bid="([^"]+)"', tr))
        ids_uk = set(re.findall(r'\bid="([^"]+)"', tu))
        ids_en = set(re.findall(r'\bid="([^"]+)"', te))
        if ids_ru != ids_uk:
            errors.append(f"DOM id sets differ between RU and UK index.html: diff={ids_ru ^ ids_uk}")
        if ids_ru != ids_en:
            errors.append(f"DOM id sets differ between RU and EN index.html: diff={ids_ru ^ ids_en}")

        if 'lang="ru"' not in tr[:200] or 'lang="uk"' not in tu[:200] or 'lang="en"' not in te[:200]:
            errors.append("html lang attribute mismatch across RU/UK/EN")

        for req in ('rel="canonical"', 'hreflang="ru"', 'hreflang="uk"', 'hreflang="en"', 'hreflang="x-default"'):
            for loc_path, loc_text, _ in locales:
                if req not in loc_text:
                    errors.append(f"missing {req} in {loc_path}")

        # --- Language Switcher Checks in HTML ---
        for loc_path, loc_text, loc_code in locales:
            for sw_code in ("ru", "uk", "en"):
                if f'data-lang-switch="{sw_code}"' not in loc_text:
                    errors.append(f"{loc_path}: missing data-lang-switch=\"{sw_code}\" in header switcher")

        # --- Dynamic Compact Release Label Validation ---
        label_ru = extract_compact_label(tr)
        label_uk = extract_compact_label(tu)
        label_en = extract_compact_label(te)
        for loc_path, lbl in [(ru, label_ru), (uk, label_uk), (en, label_en)]:
            if not lbl:
                errors.append(f"{loc_path} missing compact release label (.header-release-btn__short)")

        if label_ru and label_uk and label_en:
            if not (label_ru == label_uk == label_en):
                errors.append(f"Compact release label differs: RU='{label_ru}' UK='{label_uk}' EN='{label_en}'")

            for loc_path, loc_text, _ in locales:
                for msg in label_errors(extract_compact_label(loc_text), loc_text):
                    errors.append(f"{loc_path}: {msg}")
            dps = {loc_path: label_data_platform(loc_text) for loc_path, loc_text, _ in locales}
            if len(set(dps.values())) > 1:
                errors.append(f"Release label data-platform differs between locales: {dps}")

    # --- Cyrillic detection in English counterparts ---
    for i, line in enumerate(te.splitlines(), 1):
        if (
            CYR.search(line)
            and 'lang="ru"' not in line
            and 'lang="uk"' not in line
            and "README.ru.md" not in line
            and "README.uk.md" not in line
            and "Русск" not in line
            and "Україн" not in line
        ):
            warns.append(f"{en}:{i}: Cyrillic in EN file")

for e in errors:
    print("ERROR", e)
for w in warns:
    print("WARN ", w)
print(f"errors={len(errors)} warnings={len(warns)}")
sys.exit(1 if errors else 0)
