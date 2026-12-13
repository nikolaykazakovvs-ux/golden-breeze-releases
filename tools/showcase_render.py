"""Render public Golden Breeze materials from verified installer facts and approved copy."""

import argparse
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from html import escape
import json
from pathlib import Path
import re
import sys

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from showcase_input import ApprovedItem, load_approved_state


RELEASES = "https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases"
PLATFORMS = {"win-x64": "Windows x64", "mac-arm64": "macOS (Apple Silicon)",
             "mac-x64": "macOS (Intel)"}
ALIASES = {"win-x64": "win", "mac-arm64": "arm", "mac-x64": "intel"}
READMES = {"en": "README.md", **{lang: f"README.{lang}.md"
           for lang in ("ru", "uk", "es", "pt-BR", "zh-CN")}}
DOCS = {"en": "docs/en", "ru": "docs", "uk": "docs/uk"}
TARGETS = {file: (lang, "readme") for lang, file in READMES.items()}
TARGETS.update({f"{directory}/{name}": (lang, kind)
                for lang, directory in DOCS.items()
                for name, kind in (("index.html", "site"), ("first-start.md", "guide"),
                                   ("roadmap.md", "roadmap"))})

TAG = re.compile(r"v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[a-zA-Z0-9]+(?:[.-][a-zA-Z0-9]+)*)?", re.ASCII)
SHA256 = re.compile(r"[a-fA-F0-9]{64}")
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
FIELD = re.compile(r"\{\{([a-z][a-z0-9_]*)\}\}")
MARK = re.compile(r"(?m)^(?P<indent> *)<!-- showcase:(?P<name>[a-z0-9-]+) -->\n"
                  r"(?P<body>(?:(?! *<!-- /?showcase:)[^\n]*\n)*)"
                  r"(?P=indent)<!-- /showcase:(?P=name) -->$")
HISTORY = re.compile(rf"(?m)^## \[(?P<tag>{TAG.pattern})\]"
                     rf"\({re.escape(RELEASES)}/tag/(?P=tag)\) — (?P<date>\d{{4}}-\d{{2}}-\d{{2}})$")
HISTORY_DETAILS = re.compile(r"<!-- showcase-release-details -->\n.*?\n<!-- /showcase-release-details -->", re.S)
SECTIONS = ("Added", "Changed", "Fixed", "Updating an existing installation")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


@dataclass(frozen=True)
class Installer:
    platform: str
    tag: str
    filename: str
    size: int
    sha256: str
    published_at: datetime

    @property
    def download(self):
        return f"{RELEASES}/download/{self.tag}/{self.filename}"


def read_installers(path):
    data = read_json(path)
    values = data.get("platforms") if isinstance(data, dict) else None
    require(isinstance(values, dict) and values.keys() == PLATFORMS.keys(),
            "Input must provide verified installers for win-x64, mac-arm64 and mac-x64")
    installers = {}
    for platform in PLATFORMS:
        value = values[platform]
        require(isinstance(value, dict), f"{platform}: expected installer metadata")
        tag = value.get("tag")
        require(isinstance(tag, str) and TAG.fullmatch(tag), f"{platform}: invalid tag")
        suffix = ".exe" if platform == "win-x64" else f"-{platform}.dmg"
        filename = f"GoldenBreeze-FirstInstall-{tag[1:]}{suffix}"
        require(value.get("filename") == filename, f"{platform}: filename does not match platform and tag")
        size, checksum, stamp = (value.get(key) for key in ("size", "sha256", "published_at"))
        require(type(size) is int and size > 0, f"{platform}: invalid size")
        require(isinstance(checksum, str) and SHA256.fullmatch(checksum), f"{platform}: invalid SHA-256")
        require(isinstance(stamp, str) and STAMP.fullmatch(stamp), f"{platform}: invalid publication timestamp")
        installers[platform] = Installer(platform, tag, filename, size, checksum.lower(), datetime.fromisoformat(stamp))
    require(len({item.sha256 for item in installers.values()}) == len(PLATFORMS),
            "Installer SHA-256 checksums must be distinct")
    return installers


def check_lines(lines, where, *, empty=False):
    """Allow prose with Markdown emphasis/code and exclude active markup and block syntax."""
    require(isinstance(lines, list) and (empty or lines), f"{where}: expected a list of text lines")
    for line in lines:
        require(isinstance(line, str) and bool(line.strip()) and line == line.strip()
                and not any(ord(char) < 32 or char in "\x7f\u2028\u2029" for char in line)
                and not re.search(r"[<>]|\]\s*[(:\[]|^\[[^]]+\]:|\{\{|https?://", line)
                and not re.match(r"(?:#|>|[-+*] |\d+\. |```|~~~)", line),
                f"{where}: expected safe text with optional emphasis and inline code")


def check_copy(translations, locales, where, *, empty=False):
    require(isinstance(translations, dict) and translations.keys() == locales.keys(),
            f"{where}: expected exactly {', '.join(locales)}")
    for lang, lines in translations.items():
        check_lines(lines, f"{where}/{lang}", empty=empty)
    require(len({len(lines) for lines in translations.values()}) == 1,
            f"{where}: locales must contain the same number of items")


def read_notes(path):
    notes = read_json(path)
    require(isinstance(notes, dict), "releases.json: expected notes keyed by tag")
    for tag, entry in notes.items():
        require(TAG.fullmatch(tag) and isinstance(entry, dict)
                and {"platforms", "highlights"} <= entry.keys() <= {"platforms", "highlights", "warning", "history"},
                f"{tag}: invalid release notes record")
        scope = entry["platforms"]
        require(isinstance(scope, list) and scope and all(isinstance(p, str) and p in PLATFORMS for p in scope)
                and len(set(scope)) == len(scope), f"{tag}: invalid platform scope")
        check_copy(entry["highlights"], READMES, f"{tag}/highlights")
        if "warning" in entry:
            check_copy(entry["warning"], READMES, f"{tag}/warning")
        if "history" in entry:
            history = entry["history"]
            require(isinstance(history, dict) and history and history.keys() <= set(SECTIONS),
                    f"{tag}/history: invalid headings")
            for section, lines in history.items():
                check_lines(lines, f"{tag}/history/{section}")
    return notes


COPY_SECTIONS = {
    "readme": {"start": "steps", "stop-intro": "paragraphs", "stop": "bullets", "features": "bullets",
               "requirements": "bullets", "roadmap": "bullets"},
    "guide": {"windows-requirements": "steps4", "mac-requirements": "steps", "setup": "steps",
              "stop": "paragraphs", "updates": "paragraphs"},
    "roadmap": {"available": "bullets", "planned": "bullets", "in-design": "bullets", "deferred": "bullets"},
}
STATUSES = ("released", "planned", "deferred")


def read_project(path):
    project = read_json(path)
    require(isinstance(project, dict) and project.keys() == {
        "matrix_as_of", "labels", "copy", "matrix", "cards", "faq", "macos_requirement"},
        "project.json: invalid top-level fields")
    read_date(project["matrix_as_of"])
    check_copy(project["macos_requirement"], READMES, "macos_requirement")
    require(all(len(lines) == 1 for lines in project["macos_requirement"].values()),
            "macos_requirement: provide one line per locale")
    label_names = {"release_notes", "published", "stable_installers", "alpha", "all",
                   "released", "planned", "deferred", "showing"}
    require(isinstance(project["labels"], dict) and project["labels"].keys() == READMES.keys(),
            "project labels: expected all six locales")
    for lang, labels in project["labels"].items():
        require(isinstance(labels, dict) and labels.keys() == label_names, f"labels/{lang}: invalid labels")
        check_lines(list(labels.values()), f"labels/{lang}")
    require(isinstance(project["copy"], dict) and project["copy"].keys() == COPY_SECTIONS.keys(),
            "project copy: invalid groups")
    for kind, sections in COPY_SECTIONS.items():
        values = project["copy"][kind]
        require(isinstance(values, dict) and values.keys() == sections.keys(), f"copy/{kind}: invalid sections")
        for name, translations in values.items():
            check_copy(translations, READMES if kind == "readme" else DOCS, f"copy/{kind}/{name}")
    for name in ("matrix", "cards", "faq"):
        rows = project[name]
        require(isinstance(rows, list) and rows, f"{name}: expected a list of items")
        ids = set()
        for row in rows:
            fields = {"id", "text"} if name == "faq" else {"id", "text", "status"}
            require(isinstance(row, dict) and row.keys() == fields and isinstance(row["id"], str)
                    and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["id"]) and row["id"] not in ids,
                    f"{name}: invalid or duplicate item ID")
            ids.add(row["id"])
            check_copy(row["text"], DOCS, f"{name}/{row['id']}")
            require(all(len(lines) == 2 for lines in row["text"].values()), f"{name}/{row['id']}: expected title and text")
            if name != "faq":
                require(row["status"] in STATUSES, f"{row['id']}: unknown status")
    return project


def read_date(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value),
            "Expected a date in YYYY-MM-DD format")
    return date.fromisoformat(value)


def semver_key(tag):
    require(isinstance(tag, str) and TAG.fullmatch(tag), f"Invalid version tag: {tag}")
    core, _, pre = tag[1:].partition("-")
    major, minor, patch = (int(part) for part in core.split("."))
    if not pre:
        return (major, minor, patch, 1, ())
    parts = tuple((0, int(tok)) if tok.isdigit() else (1, tok) for tok in pre.split("."))
    return (major, minor, patch, 0, parts)


def select_approved_items(items: tuple[ApprovedItem, ...], installers):
    by_status: dict[str, list[ApprovedItem]] = {status: [] for status in STATUSES}
    platform_keys = {platform: semver_key(installers[platform].tag) for platform in PLATFORMS}
    for item in items:
        if item.status == "released":
            assert item.tag is not None
            target = semver_key(item.tag)
            if all(platform_keys[platform] >= target for platform in PLATFORMS):
                by_status["released"].append(item)
        else:
            by_status[item.status].append(item)
    return by_status


def format_approved_bullet(title: str, desc: str, lang: str, status_label: str | None = None) -> str:
    if lang == "zh-CN":
        clean_title = title.rstrip("。！？：；.!?:;") or title
        if status_label:
            return f"**{clean_title}（{status_label}）：**{desc}"
        return f"**{clean_title}：**{desc}"
    if status_label:
        clean_title = title.rstrip(".!?:;") or title
        return f"**{clean_title} ({status_label}).** {desc}"
    suffix = "" if title[-1] in ".!?:;" else "."
    return f"**{title}{suffix}** {desc}"


def inline_html(line):
    parts = re.split(r"(`[^`]+`|\*\*[^*]+\*\*|(?<!\*)\*[^*]+\*(?!\*))", line)
    result = [escape(parts[0])]
    for index in range(1, len(parts), 2):
        token = parts[index]
        tag, cut = ("code", 1) if token.startswith("`") else ("strong", 2) if token.startswith("**") else ("em", 1)
        result.extend((f"<{tag}>{escape(token[cut:-cut])}</{tag}>", escape(parts[index + 1])))
    return "".join(result)


def groups_for(installers):
    groups = {}
    for item in installers:
        groups.setdefault(item.tag, []).append(item)
    return groups


def describe(tag, group):
    return f"{tag} · " + ", ".join(PLATFORMS[item.platform] for item in group)


def render_notes(groups, notes, label, lang, html):
    result = []
    for tag, group in groups.items():
        url = f"{RELEASES}/tag/{tag}"
        entry = notes.get(tag)
        covered = [item for item in group if entry and item.platform in entry["platforms"]]
        uncovered = [item for item in group if item not in covered]
        if covered:
            title = describe(tag, covered)
            warning = entry.get("warning", {}).get(lang, [])
            highlights = entry["highlights"][lang]
            if html:
                result.append(f'          <p><strong><a href="{url}">{escape(title)}</a></strong></p>')
                result.extend(f"          <p>{inline_html(line)}</p>" for line in warning)
                result.extend(f"          <p>{inline_html(line)}</p>" for line in highlights)
            else:
                result.extend((f"**[{title}]({url})**", ""))
                for line in warning:
                    result.extend((f"> {line}", ""))
                result.extend(f"- {line}" for line in highlights)
                result.append("")
        if uncovered:
            title = f"{label} · {describe(tag, uncovered)}"
            if html:
                result.append(f'          <p><a href="{url}">{escape(title)}</a></p>')
            else:
                result.extend((f"[{title}]({url})", ""))
    return "\n".join(result).rstrip()


def number_fields(size, lang):
    mib = f"{Decimal(size) / 1048576:.1f}"
    octets = f"{size:,}"
    if lang in {"ru", "uk", "pt-BR"}:
        mib = mib.replace(".", ",")
        octets = octets.replace(",", "." if lang == "pt-BR" else " ")
    return mib, octets


def date_label(date_value, lang):
    return date_value.isoformat() if lang in {"en", "zh-CN"} else date_value.strftime("%d.%m.%Y")


def fact_fields(installers, notes, project, lang, kind):
    html = kind == "site"
    labels = project["labels"][lang]
    groups = groups_for(installers.values())
    mac_groups = groups_for(item for item in installers.values() if item.platform != "win-x64")

    def links(selection, as_list=False):
        result = []
        for tag, group in selection.items():
            url = f"{RELEASES}/tag/{tag}"
            label = describe(tag, group)
            if html:
                anchor = f'<a href="{url}">{escape(label)}</a>'
                result.append(f"            <li>{anchor}</li>" if as_list else anchor)
            else:
                result.append(f"[{label}]({url})")
        return "\n".join(result) if as_list else " · ".join(result)

    def summary(separator):
        return separator.join(describe(tag, group) for tag, group in groups.items())

    fields = {
        "release_links": links(groups), "mac_links": links(mac_groups), "release_items": links(groups, as_list=True),
        "release_summary": summary(" / "),
        "latest_date": date_label(max(item.published_at.date() for item in installers.values()), lang),
        "matrix_date": date_label(read_date(project["matrix_as_of"]), lang),
        "release_notes": render_notes(groups, notes, labels["release_notes"], lang, html),
        "short_win_tag": re.sub(r"^(v\d+\.\d+)\.\d+", r"\1", installers["win-x64"].tag),
        "stage_badge": escape(labels["alpha"]) if all("-alpha" in tag for tag in groups) else "FirstInstall",
        "macos_requirement": (inline_html(project["macos_requirement"][lang][0]) if html
                              else project["macos_requirement"][lang][0]),
        "stable_installers": labels["stable_installers"],
        "published": escape(labels["published"]) if html else labels["published"],
    }
    for platform, item in installers.items():
        alias = ALIASES[platform]
        mib, octets = number_fields(item.size, lang)
        fields.update({f"{alias}_{key}": value for key, value in {
            "tag": item.tag, "file": item.filename, "mib": mib, "bytes": octets,
            "date": date_label(item.published_at.date(), lang), "sha": item.sha256,
        }.items()})
    return fields


def project_fields(project, approved_by_status, lang, kind):
    if kind != "site":
        result = {}
        raw_labels = project["labels"][lang]
        for name, form in COPY_SECTIONS[kind].items():
            lines = list(project["copy"][kind][name][lang])
            if kind == "readme" and name == "features":
                lines.extend(
                    format_approved_bullet(*item.text[lang], lang)
                    for item in approved_by_status["released"]
                )
            elif kind == "readme" and name == "roadmap":
                lines.extend(
                    format_approved_bullet(*item.text[lang], lang, raw_labels["planned"])
                    for item in approved_by_status["planned"]
                )
                lines.extend(
                    format_approved_bullet(*item.text[lang], lang, raw_labels["deferred"])
                    for item in approved_by_status["deferred"]
                )
            elif kind == "roadmap" and name == "available":
                lines.extend(
                    format_approved_bullet(*item.text[lang], lang)
                    for item in approved_by_status["released"]
                )
            elif kind == "roadmap" and name in ("planned", "deferred"):
                lines.extend(
                    format_approved_bullet(*item.text[lang], lang)
                    for item in approved_by_status[name]
                )
            if form == "paragraphs":
                body = "\n\n".join(lines)
            elif form == "bullets":
                body = "\n".join(f"- {line}" for line in lines)
            else:
                start = 4 if form == "steps4" else 1
                body = "\n".join(f"{i}. {line}" for i, line in enumerate(lines, start))
            result[name.replace("-", "_")] = body
        return result

    labels = {key: escape(value) for key, value in project["labels"][lang].items()}
    base_matrix = project["matrix"]
    approved_matrix = [
        item for status in STATUSES for item in approved_by_status[status]
    ]
    counts = {
        status: sum(row["status"] == status for row in base_matrix) + len(approved_by_status[status])
        for status in STATUSES
    }
    result = {f"count_{status}": str(counts[status]) for status in STATUSES}
    result["count_all"] = str(len(base_matrix) + len(approved_matrix))
    result.update({f"label_{key}": labels[key] for key in (*STATUSES, "all", "showing")})
    rendered_matrix = [
        f'''          <article class="matrix-item" data-status="{row['status']}">
            <div class="matrix-item__head">
              <span class="badge badge--{row['status']}">{labels[row['status']]}</span>
              <h3 class="matrix-item__title">{inline_html(row['text'][lang][0])}</h3>
            </div>
            <p class="matrix-item__text">{inline_html(row['text'][lang][1])}</p>
          </article>''' for row in base_matrix
    ]
    rendered_matrix.extend(
        f'''          <article class="matrix-item" data-status="{item.status}">
            <div class="matrix-item__head">
              <span class="badge badge--{item.status}">{labels[item.status]}</span>
              <h3 class="matrix-item__title">{escape(item.text[lang][0])}</h3>
            </div>
            <p class="matrix-item__text">{escape(item.text[lang][1])}</p>
          </article>''' for item in approved_matrix
    )
    result["matrix"] = "\n\n".join(rendered_matrix)
    cards = []
    for row in project["cards"]:
        title, body = map(inline_html, row["text"][lang])
        status = row["status"]
        badge = "" if status == "released" else f'\n                <span class="badge badge--{status}">{labels[status]}</span>'
        cards.append(f'''          <article class="feature-card">
            <div class="feature-card__top">
              <div class="feature-card__header">
                <h3 class="feature-card__title">{title}</h3>{badge}
              </div>
              <p class="feature-card__desc">{body}</p>
            </div>
          </article>''')
    result["cards"] = "\n\n".join(cards)
    faq = []
    for row in project["faq"]:
        title, body = map(inline_html, row["text"][lang])
        faq.append(f'''          <details class="details-item">
            <summary>{title}</summary>
            <div class="details-item__body">
              {body}
            </div>
          </details>''')
    result["faq"] = "\n\n".join(faq)
    return result


def render_blocks(source, templates, fields, filename):
    seen = set()

    def render(match):
        key = match["name"]
        require(key not in seen and key in templates, f"{filename}: unexpected or duplicate block {key}")
        seen.add(key)

        def get_value(field):
            name = field[1]
            require(name in fields, f"{filename}/{key}: unknown field {name}")
            return fields[name]

        body = FIELD.sub(get_value, "\n".join(templates[key]))
        require("{{" not in body and "<!-- showcase:" not in body and "<!-- /showcase:" not in body,
                f"{filename}/{key}: malformed template")
        return replace_body(match, body)

    rendered = MARK.sub(render, source)
    require(seen == templates.keys() and source.count("<!-- showcase:") == len(seen)
            and source.count("<!-- /showcase:") == len(seen), f"{filename}: missing or malformed blocks")
    return rendered


def replace_body(match, body):
    source = match[0]
    start, end = match.span("body")
    return (source[:start - match.start()] + (body + "\n" if body else "")
            + source[end - match.start():])


ADDITIONAL = re.compile(r"(?m)^\*Additional platforms: ([^\n]+)\.\*$")
PLATFORM_LINE = re.compile(r"(?m)^\*Platforms: ([^\n]+)\*$")


def history_details(tag, notes):
    entry = notes.get(tag, {})
    if not entry:
        return f"[Read the release notes]({RELEASES}/tag/{tag})."
    scope = ", ".join(PLATFORMS[platform] for platform in PLATFORMS if platform in entry["platforms"])
    result = [f"*Applies to: {scope}.*"]
    result.extend(f"> {line}" for line in entry.get("warning", {}).get("en", []))
    history = entry.get("history")
    if history:
        for section in SECTIONS:
            if section in history:
                result.append(f"### {section}\n\n" + "\n".join(f"- {line}" for line in history[section]))
    else:
        result.append("### Release highlights\n\n" + "\n".join(f"- {line}" for line in entry["highlights"]["en"]))
    return "\n\n".join(result)


def platform_history(section, live):
    line = PLATFORM_LINE.search(section)
    require(line is not None, "Changelog release entry is missing its platform line")
    existing = line[1]
    additional = ADDITIONAL.search(section)
    if additional:
        existing += ", " + additional[1]
    recognized = {key for key, value in PLATFORMS.items() if value in existing}
    if "macOS (Apple Silicon, Intel)" in existing:
        recognized.update(("mac-arm64", "mac-x64"))
    missing = [PLATFORMS[key] for key in PLATFORMS if key in live and key not in recognized]
    if not missing:
        return section
    if HISTORY_DETAILS.search(section):
        platforms = ", ".join(value for key, value in PLATFORMS.items() if key in recognized | live)
        return section[:line.start()] + f"*Platforms: {platforms}.*" + section[line.end():]
    values = ([additional[1]] if additional else []) + missing
    replacement = f"*Additional platforms: {', '.join(values)}.*"
    if additional:
        return section[:additional.start()] + replacement + section[additional.end():]
    return section[:line.end()] + "\n\n" + replacement + section[line.end():]


def render_changelog(source, installers, notes):
    matches = list(HISTORY.finditer(source))
    require(matches and len({match["tag"] for match in matches}) == len(matches)
            and len(re.findall(r"(?m)^## \[v", source)) == len(matches), "Invalid or duplicate changelog release headings")
    header = source[:matches[0].start()]
    entries = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        entries[match["tag"]] = (match["date"], source[match.start():end].rstrip("\n"))

    for tag, group in groups_for(installers.values()).items():
        live = {item.platform for item in group}
        if tag in entries:
            stamp, section = entries[tag]
            entries[tag] = stamp, platform_history(section, live)
        else:
            stamp = min(item.published_at.date() for item in group).isoformat()
            platforms = ", ".join(PLATFORMS[item.platform] for item in group)
            section = f"## [{tag}]({RELEASES}/tag/{tag}) — {stamp}\n\n*Platforms: {platforms}.*"
            entries[tag] = stamp, section + f"\n\n<!-- showcase-release-details -->\n{history_details(tag, notes)}\n<!-- /showcase-release-details -->"

    # Once an entry exists, retain its publication date, platform history and legacy prose.
    # Reviewed notes can enrich previously generated entries, including after a rollback.
    for tag in entries:
        stamp, section = entries[tag]
        if tag in notes and HISTORY_DETAILS.search(section):
            detail = history_details(tag, notes)
            section = HISTORY_DETAILS.sub(lambda _: f"<!-- showcase-release-details -->\n{detail}\n<!-- /showcase-release-details -->", section)
            entries[tag] = stamp, section
    ordered = sorted(entries.values(), key=lambda entry: entry[0], reverse=True)
    return header + "\n\n".join(section for _, section in ordered) + "\n"


def render(root, facts_path):
    installers = read_installers(facts_path)
    project = read_project(root / "showcase/project.json")
    notes = read_notes(root / "showcase/releases.json")
    approved_state = load_approved_state(root)
    approved_by_status = select_approved_items(approved_state.items, installers)
    layout = read_json(root / "showcase/layout.json")
    require(isinstance(layout, dict) and layout.keys() == TARGETS.keys(), "layout.json: unexpected target set")
    updates = {}
    for filename in (*TARGETS, "CHANGELOG.md"):
        path = root / filename
        require(path.resolve() == root.resolve() / filename, f"Refusing a redirected output: {filename}")
        previous = path.read_bytes()
        source = previous.decode("utf-8").replace("\r\n", "\n")
        if filename == "CHANGELOG.md":
            rendered = render_changelog(source, installers, notes)
        else:
            lang, kind = TARGETS[filename]
            fields = (
                fact_fields(installers, notes, project, lang, kind)
                | project_fields(project, approved_by_status, lang, kind)
            )
            blocks = layout[filename]
            require(isinstance(blocks, dict) and all(isinstance(lines, list) and all(isinstance(line, str) for line in lines)
                    for lines in blocks.values()), f"{filename}: invalid layout blocks")
            rendered = render_blocks(source, blocks, fields, filename)
        if b"\r\n" in previous:
            rendered = rendered.replace("\n", "\r\n")
        updated = rendered.encode("utf-8")
        if updated != previous:
            updates[path] = previous, updated

    # Validate every source and fragment before modifying any destination.
    written = []
    try:
        for path, (previous, updated) in updates.items():
            require(path.read_bytes() == previous, f"Output changed during rendering: {path.name}")
            written.append(path)
            path.write_bytes(updated)
    except (OSError, ValueError) as exc:
        failed = []
        for path in reversed(written):
            previous, _ = updates[path]
            try:
                if path.read_bytes() != previous:
                    path.write_bytes(previous)
            except OSError:
                failed.append(path.relative_to(root).as_posix())
        if failed:
            raise OSError(f"{exc}. Could not restore: {', '.join(failed)}") from exc
        raise
    return len(updates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON with verified metadata for three installers")
    args = parser.parse_args()
    try:
        changed = render(Path.cwd(), args.input)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Showcase render error: {exc}\n")
    print(f"Updated storefront files: {changed}")


if __name__ == "__main__":
    main()
