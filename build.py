"""Build the local HTML wiki from the GitBook repository (French and English).

Usage (from the EoS_Wiki folder):
    python -I build.py [--fr PATH] [--en PATH] [--out site]

The GitBook Markdown stays the source: run this again after every change in the GitBook repository.
Pure Python, no third-party package. Only the pages listed in each SUMMARY.md are built;
the Changelog section and the drafts are left out on purpose.
"""
import argparse
import hashlib
import html
import json
import posixpath
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEME = HERE / "theme"

# Sections of the GitBook SUMMARY.md that the site leaves out.
EXCLUDE_PREFIXES = ("07-Changelog/",)
# Groups that hold a single page are gathered into one menu group (as in the v4 mock-up).
PROJECT_GROUP = {"fr": "Le projet", "en": "The Project"}
# Audience measurement (GoatCounter, no cookies). Put the account code here, for example "exiles"
# for https://exiles.goatcounter.com. Empty: no script at all. Visits from a local file are not counted.
GOATCOUNTER = "castaways"
# Path of the site on GitHub Pages (project site). The root 404 page sends lost visitors there.
PAGES_BASE = "/EoS_Wiki/"
# The GitBook links to site-only pages (legal notice, rules) by their full address: made relative on the site.
SITE_URL = "https://tiisma.github.io" + PAGES_BASE
# Public contact address of the project (given by the user for the legal notice and the footer).
CONTACT = "lesnaufrages.rp@gmail.com"
# Trade pages: GitBook file stem -> wax seal (assets/svg/sceaux). English pages get the seal of
# the French page at the same place in the table of contents.
SEALS_FR = {
    "paysan": "paysan", "eleveur": "eleveur", "boisier": "boisier", "batisseur": "batisseur",
    "mineur": "mineur", "forgeron": "forgeron", "arts-du-feu": "arts-du-feu", "drapier": "drapier",
    "tavernier": "tavernier", "apothicaire": "apothicaire", "lettre-marchand": "lettre",
    "metiers-de-fonction": "fonctions",
}
DISCORD = "https://discord.gg/8EQmAP2DMX"  # given on the GitBook home page

HTML_LANG = {"fr": "fr", "en": "en"}
UI = {
    "fr": {"toc": "Sommaire", "crumbs": "Fil d'Ariane", "pager": "Pages voisines",
           "chaine": ("Qui a besoin de qui", "Ce que les métiers s'achètent les uns aux autres")},
    "en": {"toc": "Contents", "crumbs": "Breadcrumbs", "pager": "Nearby pages", "chaine": None},
}
UI["fr"].update(section="Dans cette section", fin="Fin de la bribe", more="Lire aussi")
UI["en"].update(section="In this section", fin="End of the fragment", more="Read also")
MISSING_TITLE = {"fr": "Page absente du site", "en": "Page not on this site"}

# Illustrations heavier than this are resized and saved as JPEG (Windows: System.Drawing through
# PowerShell). The result is kept in .cache/media, keyed by the content of the source file.
MEDIA_MAX_BYTES = 300_000
MEDIA_WIDTH, MEDIA_QUALITY = 1200, 82
POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")


def heavy(src: Path) -> bool:
    return bool(POWERSHELL) and src.suffix.lower() in (".png", ".jpg", ".jpeg") and src.stat().st_size > MEDIA_MAX_BYTES


def media_name(src: Path) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", src.name)
    return posixpath.splitext(name)[0] + ".jpg" if heavy(src) else name


def copy_media(media: dict, dest: Path):
    """Both languages share one media folder."""
    dest.mkdir(exist_ok=True)
    for name, src in media.items():
        if heavy(src):
            key = hashlib.sha1(src.read_bytes()).hexdigest()[:16]
            cached = HERE / ".cache" / "media" / f"{key}-{MEDIA_WIDTH}-{MEDIA_QUALITY}.jpg"
            if not cached.is_file():
                cached.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
                                str(HERE / "tools" / "optimise-image.ps1"), str(src), str(cached),
                                str(MEDIA_WIDTH), str(MEDIA_QUALITY)], check=True, capture_output=True)
            shutil.copy2(cached, dest / name)
        else:
            shutil.copy2(src, dest / name)


def nbsp_fr(text: str) -> str:
    """French spacing: a narrow no-break space before ; ! ? » and after «, a no-break space before :.
    Only text between tags is touched, never code."""
    out, skip = [], 0
    for part in re.split(r"(<[^>]+>)", text):
        if part.startswith("<"):
            if re.match(r"<(code|pre|script|style)\b", part):
                skip += 1
            elif re.match(r"</(code|pre|script|style)>", part):
                skip -= 1
        elif not skip:
            part = re.sub(r"[  ]([;!?»])", " \\1", part)
            part = re.sub(r" :", " :", part)
            part = re.sub(r"«[  ]", "« ", part)
            part = re.sub(r"(\d) (%|cu|ag|or)(?!\w)", "\\1\u00a0\\2", part)  # 60 %, 12 cu
            part = re.sub(r"(?<=\d) (?=\d{3}\b)", "\u202f", part)  # 1 485
        out.append(part)
    return "".join(out)


def story(content: str, kicker: str, siblings: list, lang: str) -> str:
    """Lore stories: the text leaves its quotation box and is written on the page like a manuscript.
    Drop cap on the first paragraph, spoken passages on a torn fragment, a wax seal at the end and links
    to the other stories. The words themselves are not changed."""
    content = re.sub(r"</?blockquote>\n?", "", content)
    content = re.sub(r"(<h1 [^>]*>)", f'<span class="kicker">{html.escape(kicker)}</span>\n\\1', content, count=1)
    content = re.sub(r"<p>", '<p class="first">', content, count=1)
    # Paragraphs that open with « and run to the closing » are the voice of someone in the story.
    lines, out, run = content.split("\n"), [], []
    for line in lines + [""]:
        is_p = line.startswith("<p>")
        if run or (is_p and re.match(r"<p>«", line)):
            if is_p:
                run.append(line.replace("<p>", '<p class="voice">', 1))
                if re.search(r"»</p>$", line):
                    out.append('<div class="bribe">' + "\n".join(run) + "</div>")
                    run = []
                continue
            out.extend(r.replace('<p class="voice">', "<p>", 1) for r in run)  # never closed: left as it was
            run = []
        out.append(line)
    content = "\n".join(out).rstrip()
    content += (f'\n<div class="fin"><img src="../assets/svg/sceaux/fin.svg" alt="" width="64" height="64"></div>'
                f'\n<p class="fin-caption">{UI[lang]["fin"]}</p>')
    if siblings:
        cards = "".join(f'<a class="card" href="{s["slug"]}.html"><h3>{html.escape(s["title"])}</h3></a>' for s in siblings)
        content += f'\n<h2 id="lire-aussi">{UI[lang]["more"]}</h2>\n<div class="cards story-cards">{cards}</div>'
    return content


def section_index(children: list, lang: str, content: str) -> str:
    """Pages that have sub-pages end with a short table of them: every trade with its seal, and the
    other sub-pages that the text does not link to already."""
    sealed = [c for c in children if c.get("slug") in SEALED]
    linked = lambda c: f'href="{c.get("url") or c["slug"] + ".html"}' in content
    plain_items = [c for c in children if c.get("slug") not in SEALED and not linked(c)]
    if not sealed and not plain_items:
        return ""
    out = [f'<nav class="section-index" aria-label="{UI[lang]["section"]}"><h2 id="dans-cette-section">{UI[lang]["section"]}</h2>']
    if plain_items:
        out.append('<ul class="section-links">' + "".join(
            f'<li><a href="{c.get("url") or c["slug"] + ".html"}">{html.escape(c["title"])}</a>'
            + (f'<span>{html.escape(c["desc"])}</span>' if c.get("desc") else "") + "</li>" for c in plain_items) + "</ul>")
    if sealed:
        out.append('<div class="seals">' + "".join(
            f'<a href="{c["slug"]}.html"><img src="../assets/svg/sceaux/{SEALED[c["slug"]]}.svg" alt="" width="104" height="104">'
            f'<strong>{html.escape(c["title"])}</strong></a>' for c in sealed) + "</div>")
    out.append("</nav>")
    return "\n".join(out)


SEALED = {}  # slug -> seal of the language being built (filled by build_lang)


# ---------------------------------------------------------------- table of contents

def read_summary(src: Path):
    """Return (groups, pages). groups: list of {group, items}; items: {title, md, children}."""
    groups, stack = [], []
    current = {"group": None, "items": []}
    groups.append(current)
    for line in (src / "SUMMARY.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = {"group": line[3:].strip(), "items": []}
            groups.append(current)
            stack = []
            continue
        m = re.match(r"^(\s*)[*-] \[(.+?)\]\((.+?)\)\s*$", line)
        if not m:
            continue
        depth = len(m.group(1).replace("\t", "  ")) // 2
        item = {"title": m.group(2), "md": m.group(3), "children": []}
        if item["md"].startswith(EXCLUDE_PREFIXES):
            continue
        stack = stack[:depth]
        (stack[-1]["children"] if stack else current["items"]).append(item)
        stack.append(item)
    return [g for g in groups if g["items"]]


def walk(items):
    for it in items:
        yield it
        yield from walk(it["children"])


def slug_for(md: str, taken: set) -> str:
    p = posixpath.splitext(md)[0]
    parts = p.split("/")
    base = parts[-2] if parts[-1].lower() == "readme" and len(parts) > 1 else parts[-1]
    if md == "README.md":
        base = "index"
    base = re.sub(r"^\d+-", "", base).lower().replace("_", "-") or "page"
    s, k = base, 2
    while s in taken:
        s = f"{base}-{k}"
        k += 1
    taken.add(s)
    return s


# ---------------------------------------------------------------- Markdown

def anchor(text: str, used: set) -> str:
    t = unicodedata.normalize("NFD", text)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "section"
    a, k = t, 2
    while a in used:
        a = f"{t}-{k}"
        k += 1
    used.add(a)
    return a


class Converter:
    def __init__(self, src: Path, md_path: str, links: dict, media: dict, lang: str = "fr"):
        self.src, self.md_path, self.links, self.media, self.lang = src, md_path, links, media, lang
        self.anchors = set()
        self.title = None
        self.shift = 0

    # --- links and images
    def resolve(self, url: str) -> tuple:
        """Return (href, missing)."""
        if re.match(r"^[a-z]+:", url) or url.startswith("#"):
            return url, False
        path, _, frag = url.partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(self.md_path), path))
        if path.endswith("/") or not posixpath.splitext(target)[1]:
            target = posixpath.join(target, "README.md")
        slug = self.links.get(target)
        if not slug:
            return "#", True
        return f"{slug}.html" + (f"#{frag}" if frag else ""), False

    def image(self, url: str) -> str:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(self.md_path), url))
        src = self.src / target
        if not src.is_file():
            return ""
        name = media_name(src)
        self.media[name] = src
        return f"../media/{name}"

    # --- inline
    # A link target: escaped characters (GitBook writes \( and \)) and balanced parentheses are allowed.
    URL = r"((?:\\.|\([^()\s]*\)|[^()\s\\])+)"

    def inline(self, text: str) -> str:
        kept = []

        def keep(s):
            kept.append(s)
            return f"\x00{len(kept) - 1}\x00"

        text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m.group(1))}</code>"), text)
        text = html.escape(text, quote=False)
        url = lambda s: re.sub(r"\\(.)", r"\1", html.unescape(s))

        def img(m):
            src = self.image(url(m.group(2)))
            return keep(f'<img src="{src}" alt="{m.group(1)}">') if src else ""

        def lnk(m):
            href, missing = self.resolve(url(m.group(2)))
            ext = href.startswith("http")
            attrs = ' data-missing title="' + MISSING_TITLE[self.lang] + '"' if missing else (' rel="noopener"' if ext else "")
            # The opening tag is kept aside, so that emphasis never reads the underscores of an address.
            return keep(f'<a href="{html.escape(href)}"{attrs}>') + m.group(1) + "</a>"

        text = re.sub(r"!\[([^\]]*)\]\(" + self.URL + r"\)", img, text)
        text = re.sub(r"\[([^\]]+)\]\(" + self.URL + r"\)", lnk, text)
        text = re.sub(r"(?<![\"=>\x00])(https?://[^\s<\x00]+[^\s<\x00.,;:!?)])",
                      lambda m: keep(f'<a href="{m.group(1)}" rel="noopener">{m.group(1)}</a>'), text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
        text = re.sub(r"(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])", r"<em>\1</em>", text)
        for _ in range(2):  # a kept link may hold a kept code span
            text = re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m.group(1))], text)
        return text

    # --- blocks
    def convert(self, md: str) -> str:
        md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)  # front matter
        # A page whose sections are all ### (no ##) gets its headings raised by one level.
        if not re.search(r"^##\s", md, re.M) and re.search(r"^###\s", md, re.M):
            self.shift = 1
        return self.blocks(md.splitlines())

    def blocks(self, lines) -> str:
        out, i, n = [], 0, len(lines)
        while i < n:
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue
            m = re.match(r'\{%\s*hint\s+style="(\w+)"\s*%\}', s)
            if m:
                j = i + 1
                while j < n and not re.match(r"\{%\s*endhint\s*%\}", lines[j].strip()):
                    j += 1
                kind = {"info": "info", "success": "tip", "warning": "warning", "danger": "danger"}.get(m.group(1), "info")
                out.append(f'<div class="hint hint-{kind}">{self.blocks(lines[i + 1:j])}</div>')
                i = j + 1
                continue
            if re.match(r"\{%\s*tabs\s*%\}", s):
                # GitBook tabs. Without JS every panel shows under its own title.
                j, depth = i + 1, 0
                tabs, cur = [], None
                while j < n:
                    sj = lines[j].strip()
                    if re.match(r"\{%\s*tabs\s*%\}", sj):
                        depth += 1
                    elif re.match(r"\{%\s*endtabs\s*%\}", sj):
                        if depth == 0:
                            break
                        depth -= 1
                    mt = re.match(r'\{%\s*tab\s+title="([^"]*)"\s*%\}', sj) if depth == 0 else None
                    if mt:
                        cur = [mt.group(1), []]
                        tabs.append(cur)
                    elif depth == 0 and re.match(r"\{%\s*endtab\s*%\}", sj):
                        cur = None
                    elif cur is not None:
                        cur[1].append(lines[j])
                    j += 1
                self.tabset = getattr(self, "tabset", 0) + 1
                k = self.tabset
                btns, panels = [], []
                for x, (title, body) in enumerate(tabs, 1):
                    tid, pid = f"tab-{k}-{x}", f"tabp-{k}-{x}"
                    btns.append(f'<button type="button" role="tab" id="{tid}" aria-controls="{pid}">{self.inline(title)}</button>')
                    panels.append(f'<div class="tab-panel" role="tabpanel" id="{pid}" aria-labelledby="{tid}">'
                                  f'<p class="tab-title">{self.inline(title)}</p>{self.blocks(body)}</div>')
                out.append('<div class="tabs"><div class="tab-list" role="tablist" hidden>' + "".join(btns) + "</div>" + "".join(panels) + "</div>")
                i = j + 1
                continue
            if s.startswith("{%"):
                i += 1  # other GitBook tags: dropped, their inner text stays
                continue
            if s.startswith("<figure"):
                block = s
                while "</figure>" not in block and i + 1 < n:
                    i += 1
                    block += " " + lines[i].strip()
                i += 1
                src = re.search(r'<img[^>]*src="([^"]+)"', block)
                if not src or "inter-text" in src.group(1):
                    out.append("<hr>")
                    continue
                url = self.image(src.group(1))
                cap = re.search(r"<figcaption>(.*?)</figcaption>", block, re.S)
                cap = re.sub(r"<[^>]+>", "", cap.group(1)).strip() if cap else ""
                alt = re.search(r'alt="([^"]*)"', block)
                if url:
                    out.append(f'<figure class="illus"><img src="{url}" alt="{html.escape(alt.group(1) if alt else "")}" loading="lazy">'
                               + (f"<figcaption>{self.inline(cap)}</figcaption>" if cap else "") + "</figure>")
                continue
            m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", s)
            if m:
                level, text = len(m.group(1)), m.group(2)
                if level > 2:
                    level -= self.shift
                if level == 1 and self.title is None:
                    self.title = re.sub(r"[*_`]", "", text)
                a = anchor(text, self.anchors)
                out.append(f'<h{level} id="{a}">{self.inline(text)}</h{level}>')
                i += 1
                continue
            if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
                out.append("<hr>")
                i += 1
                continue
            if s.startswith("|"):
                j = i
                rows = []
                while j < n and lines[j].strip().startswith("|"):
                    rows.append(lines[j].strip())
                    j += 1
                out.append(self.table(rows))
                i = j
                continue
            if s.startswith(">"):
                j = i
                quote = []
                while j < n and lines[j].strip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[j]))
                    j += 1
                out.append(f"<blockquote>{self.blocks(quote)}</blockquote>")
                i = j
                continue
            if re.match(r"^\s*([*+-]|\d+[.)])\s+", line):
                j = i
                chunk = []
                while j < n and (lines[j].strip() == "" and j + 1 < n and re.match(r"^\s*([*+-]|\d+[.)])\s+|^\s{2,}\S", lines[j + 1])
                                 or re.match(r"^\s*([*+-]|\d+[.)])\s+|^\s{2,}\S", lines[j])):
                    chunk.append(lines[j])
                    j += 1
                out.append(self.listing(chunk))
                i = j
                continue
            if s.startswith("<") and not s.startswith("<br"):
                i += 1  # stray HTML tag lines
                continue
            j = i
            para = []
            while j < n and lines[j].strip() and not re.match(r"^(#{1,6}\s|\||>|\{%|<figure|(-{3,}|\*{3,})$)", lines[j].strip()) \
                    and not re.match(r"^\s*([*+-]|\d+[.)])\s+", lines[j]):
                para.append(lines[j])
                j += 1
            text = ""
            for k, p in enumerate(para):
                hard = p.endswith("  ") or p.endswith("\\")
                text += self.inline(p.strip().rstrip("\\")) + ("<br>" if hard and k < len(para) - 1 else " ")
            out.append(f"<p>{text.strip()}</p>")
            i = j
        return "\n".join(out)

    def table(self, rows) -> str:
        def cells(r):
            r = r.strip().strip("|")
            return [c.strip() for c in re.split(r"(?<!\\)\|", r)]
        head = cells(rows[0])
        body = [cells(r) for r in rows[2:]] if len(rows) > 1 and re.match(r"^\|?\s*:?-", rows[1]) else [cells(r) for r in rows[1:]]
        # Columns that hold only numbers (amounts, percentages, coins) are aligned to the right.
        number = re.compile(r"^[\d\s,.  ]*\d[\d\s,.  ]*(\s?(cu|ag|or|%|×|x))?$")
        numeric = {k for k in range(len(head))
                   if any(k < len(r) and r[k] for r in body) and all(k >= len(r) or not r[k] or number.match(plain(self.inline(r[k]))) for r in body)}
        # Short headings (« Auprès de », « Statut »…) stay on one line.
        def th_class(k, c):
            cls = [x for x, ok in (("num", k in numeric), ("nw", len(plain(self.inline(c))) <= 14)) if ok]
            return f' class="{" ".join(cls)}"' if cls else ""
        h = "".join(f"<th{th_class(k, c)}>{self.inline(c)}</th>" for k, c in enumerate(head))
        # On a phone, wide tables become one card per row: each cell carries its column name.
        labels = [html.escape(plain(self.inline(c)), quote=True) for c in head]
        NUM = ' class="num"'
        b = "".join("<tr>" + "".join(f'<td data-label="{labels[k] if k < len(labels) else ""}"{NUM if k in numeric else ""}>{self.inline(c)}</td>'
                                     for k, c in enumerate(r)) + "</tr>" for r in body)
        cls = "table-wrap stack" if len(head) >= 3 else "table-wrap"
        return f'<div class="{cls}"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

    def listing(self, lines) -> str:
        items, base = [], None
        for line in lines:
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip())
            m = re.match(r"^\s*([*+-]|\d+[.)])\s+(.*)$", line)
            if base is None:
                base = indent
            if m and indent <= base + 1:
                items.append({"ordered": m.group(1)[0].isdigit(), "text": m.group(2), "sub": []})
            elif items:
                items[-1]["sub"].append(line[base + 2:] if len(line) > base + 2 else line.strip())
        if not items:
            return ""
        tag = "ol" if items[0]["ordered"] else "ul"
        parts = []
        for it in items:
            sub = ""
            if it["sub"]:
                sub_lines = [l for l in it["sub"]]
                if any(re.match(r"^\s*([*+-]|\d+[.)])\s+", l) for l in sub_lines):
                    sub = self.listing(sub_lines)
                else:
                    sub = " " + self.inline(" ".join(l.strip() for l in sub_lines))
            parts.append(f"<li>{self.inline(it['text'])}{sub}</li>")
        return f"<{tag}>{''.join(parts)}</{tag}>"


def plain(html_text: str) -> str:
    t = re.sub(r"<[^>]+>", " ", html_text)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


# ---------------------------------------------------------------- pages

# ---------------------------------------------------------------- page transforms

WHEEL_IDS = {"paysan", "eleveur", "boisier", "batisseur", "mineur", "forgeron", "arts-du-feu", "drapier",
             "tavernier", "apothicaire", "lettre"}
WHEEL = {
    "fr": {"title": "Qui a besoin de qui", "desc": "Ce que les métiers s'achètent les uns aux autres",
           "link": "Voir ses échanges sur la roue « Qui a besoin de qui »", "section": r"^ce-qu-il-ach"},
    "en": {"title": "Who Needs Whom", "desc": "What the trades buy from one another",
           "link": "See these exchanges on the “Who Needs Whom” wheel", "section": r"^what-they-buy"},
}


def wheel_link(content: str, seal: str, lang: str) -> str:
    """Trade pages: a link to their place on the wheel, at the end of the buy and sell section."""
    if seal not in WHEEL_IDS:
        return content
    m = re.search(r'<h2 id="(' + WHEEL[lang]["section"][1:] + r'[^"]*)"', content)
    if not m:
        return content
    end = re.compile(r"\n(<hr>|<h2 )").search(content, m.end())
    at = end.start() if end else len(content)
    return content[:at] + f'\n<p class="wheel-link"><a href="chaine-ateliers.html#{seal}">{html.escape(WHEEL[lang]["link"])}</a></p>' + content[at:]


def roadmap(content: str) -> str:
    """The Roadmap table (phase, goal, content, status) becomes a time line."""
    def tl(m):
        rows = re.findall(r"<tr>(.*?)</tr>", m.group(0))[1:]
        items = []
        for r in rows:
            c = re.findall(r"<td[^>]*>(.*?)</td>", r)
            if len(c) < 4:
                return m.group(0)
            phase, goal, what, status = c[:4]
            state = "now" if re.search(r"en cours|in progress", plain(status), re.I) else \
                    "done" if re.search(r"disponible|available", plain(status), re.I) else ""
            items.append(f'<div class="tl-item {state}"><span class="when">{status}</span><h3>{phase}</h3>'
                         f'<p class="tl-goal">{goal}</p><p>{what}</p></div>')
        return '<div class="timeline roadmap">' + "".join(items) + "</div>"
    return re.sub(r'<div class="table-wrap[^"]*"><table>.*?</table></div>', tl, content, count=1, flags=re.S)


def link_cards(content: str) -> str:
    """Paragraphs that open with a link followed by its description (« [Titre](page), une description… »)
    are shown as cards."""
    pat = re.compile(r'^<p><a href="([^"]+)">(.+?)</a>, (.+)</p>$')
    out, run = [], []
    for line in content.split("\n") + [""]:
        m = pat.match(line)
        if m:
            run.append(f'<a class="card" href="{m.group(1)}"><h3>{m.group(2)}</h3><p>{m.group(3)}</p></a>')
            continue
        if run:
            out.append('<div class="cards link-cards">' + "".join(run) + "</div>") if len(run) > 1 else out.append(
                re.sub(r'<a class="card" href="([^"]+)"><h3>(.+?)</h3><p>(.+)</p></a>', r'<p><a href="\1">\2</a>, \3</p>', run[0]))
            run = []
        out.append(line)
    return "\n".join(out).rstrip("\n")


def home(content: str) -> str:
    """The home page as a website: an introduction, side-by-side panels for the short news, numbered
    steps to get started, and cards for the sections of the wiki. The words of the README stay as they are."""
    parts = [p.strip() for p in content.split("\n<hr>\n")]
    out, panels = [], []

    def flush():
        if panels:
            out.append('<div class="home-panels">' + "".join(panels) + "</div>")
            panels.clear()

    for k, part in enumerate(parts):
        if not part:
            continue
        has_h2 = part.startswith("<h2")
        if not has_h2:
            flush()
            out.append(f'<section class="home-intro">{part}</section>')
        elif "<table>" in part:
            flush()
            def cards(m):
                rows = re.findall(r"<tr>(.*?)</tr>", m.group(0))[1:]
                items = []
                for r in rows:
                    c = re.findall(r"<td[^>]*>(.*?)</td>", r)
                    a = re.match(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', c[0]) if c else None
                    if not a:
                        return m.group(0)
                    extra = a.group(2)
                    cls = "card card-missing" if "data-missing" in extra else "card"
                    items.append(f'<a class="{cls}" href="{a.group(1)}"{extra}><h3>{a.group(3)}</h3><p>{c[1] if len(c) > 1 else ""}</p></a>')
                return '<div class="cards home-cards">' + "".join(items) + "</div>"
            part = re.sub(r'<div class="table-wrap[^"]*"><table>.*?</table></div>', cards, part, flags=re.S)
            out.append(f'<section class="home-links">{part}</section>')
        elif "<ol>" in part:
            flush()
            out.append('<section class="home-start">' + part.replace("<ol>", '<ol class="steps">', 1) + "</section>")
        else:
            panels.append(f'<section class="home-panel">{part}</section>')
    flush()
    return "\n".join(out)


# ---------------------------------------------------------------- frame (written in every page, no script needed)

CHROME = {
    "fr": {
        "skip": "Aller au contenu", "ribbon": "",  # e.g. "Aperçu · site en préparation"; empty: no strip
        "toc": "Sommaire", "openToc": "Ouvrir le sommaire", "closeToc": "Fermer le sommaire", "menu": "Menu principal",
        "search": "Rechercher…  ( / )", "searchLabel": "Rechercher dans le wiki", "lang": "Langue", "home": "Accueil",
        "prev": "‹ Page précédente", "next": "Page suivante ›", "motto": "« Il ne nous restait que nos noms. Quelqu'un les connaissait. »",
        "langName": {"fr": "Français", "en": "English"},
        "pitch": "Nous n'avons emporté que nos noms. Une terre nouvelle, des métiers à maîtriser, une histoire écrite par ceux qui la vivent.",
        "join": "Rejoindre", "wiki": "Le wiki", "farewell": "Garde ton nom, exilé. On se retrouve sur l'autre rive.",
        "legal": '© 2026 <span lang="en">The Exiles of Shadowland</span> · Tous droits réservés · Projet de fans indépendant, sans lien avec Anego Studios · <a href="legal-site.html">Mentions légales du site</a>',
        "legal_title": "Mentions légales du site", "discord": "Discord", "launcher": "Launcher", "contact": "Contact",
    },
    "en": {
        "skip": "Skip to content", "ribbon": "",  # e.g. "Preview · site in progress"
        "toc": "Contents", "openToc": "Open the contents", "closeToc": "Close the contents", "menu": "Main menu",
        "search": "Search…  ( / )", "searchLabel": "Search the wiki", "lang": "Language", "home": "Welcome",
        "prev": "‹ Previous page", "next": "Next page ›", "motto": "“All we had left were our names. Someone knew them.”",
        "langName": {"fr": "Français", "en": "English"},
        "pitch": "We brought nothing but our names. A new land, trades to master, a story written by those who live it.",
        "join": "Join", "wiki": "The wiki", "farewell": "Keep your name, exile. We'll meet again on the far shore.",
        "legal": '© 2026 The Exiles of Shadowland · All rights reserved · Independent fan project, not affiliated with Anego Studios · <a href="legal-site.html">Site legal notice</a>',
        "legal_title": "Site legal notice", "discord": "Discord", "launcher": "Launcher", "contact": "Contact",
    },
}
# Civilisations: Lore > Civilisations (an index page, theme/civilisations.*.html) and the Ilsharans
# example (theme/ilsharans.*.html), which leads to the Ilsharan sheet and wiki, shown inside the site frame.
CIVS = {
    "fr": {"title": "Civilisations", "desc": "Les peuples de la terre d'arrivée",
           "items": [("Exemple : les Ilsharans", "Une civilisation complète, présentée comme modèle")],
           "hint": "<strong>Un exemple : les Ilsharans.</strong> Pour voir à quoi peut ressembler une proposition complète et détaillée, "
                   'découvre <a href="civilisation-ilsharans.html">l\'exemple des Ilsharans</a> : leur fiche et le wiki de leur civilisation.',
           "banner": ("Exemple de civilisation : ces pages montrent ce qu'il est possible de construire et de développer.",
                      "Présentation de l'exemple"),
           "parts": ("Fiche de civilisation", "Wiki de la civilisation"),
           "lost": ("Page introuvable", "Cette page a été engloutie.",
                    "Le lien que tu as suivi ne mène plus nulle part : la page a été déplacée, renommée, ou n'est pas encore écrite.",
                    "Retourner à l'accueil")},
    "en": {"title": "Civilisations", "desc": "The peoples of the land of arrival",
           "items": [("Example: the Ilsharans", "A complete civilisation, shown as a model")],
           "hint": "<strong>An example: the Ilsharans.</strong> To see what a complete and detailed proposal can look like, "
                   'explore <a href="civilisation-ilsharans.html">the Ilsharans example</a>: their sheet and the wiki of their civilisation.',
           "banner": ("Civilisation example: these pages show what can be built and developed.",
                      "About this example"),
           "banner_fr": "Civilisation example. This page has not been translated yet: it is shown in French.",
           "parts": ("Civilisation sheet", "Civilisation wiki"),
           "lost": ("Page not found", "This page has been swallowed by the sea.",
                    "The link you followed leads nowhere: the page has been moved, renamed or has not been written yet.",
                    "Back to the home page")},
}
# Rules pages written for the site only (theme/discord.*.html, theme/serveur.*.html), in the « Règlements » menu,
# after the GitBook « Règles RP » page, which build_lang moves there.
RULES_PAGES = (("reglement-discord", "discord"), ("regles-serveur", "serveur"))
RULES = {
    "fr": {"group": "Règlements", "pages": {"reglement-discord": "Règlement du Discord", "regles-serveur": "Règles du serveur (hors RP)"}},
    "en": {"group": "Rules", "pages": {"reglement-discord": "Discord rules", "regles-serveur": "Server rules (out of RP)"}},
}
# Discord bots pages (all the project's Discord applications), in the footer after the site legal notice.
BOT_PAGES = ("conditions-bots", "confidentialite-bots")
BOTS = {
    "fr": {"group": "Site et bots", "conditions-bots": "Conditions des bots Discord", "confidentialite-bots": "Confidentialité des bots Discord"},
    "en": {"group": "Site and bots", "conditions-bots": "Discord bots terms", "confidentialite-bots": "Discord bots privacy"},
}
LOST_SVG = (THEME / "lost.svg")
# The Ilsharan pages (self-contained HTML with their own style), copied to site/civilisations/ilsharans/<lang>/.
# French is the reference; the English translation (html-en/, same file names) is used page by page as soon
# as a page exists there, and the English site shows the French page until then.
ILSHARANS = HERE.parent.parent / "conception" / "lore" / "ilsharans" / "html"
ILSHARANS_EN = ILSHARANS.parent / "html-en"


def ilsharan_slug(rel: str) -> str:
    return "ilsharans-" + rel[:-len(".html")].replace("/", "-")


_ILSH = {}


def ilsharan_pages(lang="fr"):
    """The Ilsharan pages in reading order: the sheet, the wiki home, then the wiki pages by folder. Each is
    shown on the site inside the site frame. In English, a page not yet translated stays in French
    ("lang" says which one is used)."""
    if lang not in _ILSH:
        _ILSH[lang] = []
        if ILSHARANS.is_dir():
            rels = sorted(p.relative_to(ILSHARANS).as_posix() for p in ILSHARANS.rglob("*.html"))
            rels.sort(key=lambda r: (r != "fiche.html", r != "wiki/00-accueil.html", r))
            for rel in rels:
                src, used = ILSHARANS / rel, "fr"
                if lang == "en" and (ILSHARANS_EN / rel).is_file():
                    src, used = ILSHARANS_EN / rel, "en"
                page = src.read_text(encoding="utf-8")
                m = re.search(r"<title>(.*?)</title>", page, re.S)
                title = html.unescape(m.group(1)).split(" · ")[0].strip() if m else rel
                main = re.search(r"<main[^>]*>(.*?)</main>", page, re.S)
                intro, sections = ilsharan_sections(main.group(1) if main else page)
                _ILSH[lang].append({"rel": rel, "slug": ilsharan_slug(rel), "title": title, "html": page,
                                    "text": intro, "sections": sections, "lang": used})
    return _ILSH[lang]


def ilsharan_en_hint() -> str:
    """The notice of the English example page, from the state of the translation."""
    total, done = len(ilsharan_pages()), ilsharan_translated()
    if not total or done == total:
        return ""
    missing = [p["rel"] for p in ilsharan_pages("en") if p["lang"] == "fr"]
    if missing == ["fiche.html"]:
        text = ("The Ilsharan wiki is in English. The civilisation sheet has not been translated: it is shown in French.")
        return f'<div class="hint hint-info"><p>{text}</p></div>'
    if done == 0:
        text = ("The English translation of the Ilsharan pages is in progress. For now, the sheet and the wiki "
                "are shown in French; each page will switch to English as soon as it is translated.")
    else:
        text = (f"The English translation of the Ilsharan pages is in progress (translated so far: {done} of {total} pages). "
                "The others are shown in French until they are translated.")
    return f'<div class="hint hint-warning"><p>{text}</p></div>'


def ilsharan_translated() -> int:
    """How many Ilsharan pages exist in English."""
    return sum(p["lang"] == "en" for p in ilsharan_pages("en"))


def ilsharan_sections(body: str):
    """Splits a page at its h2 and h3 titles: (text before the first title, [(anchor, title, text)]).
    The search lists each section on its own and opens the page at that title."""
    parts = re.split(r'<h([23])[^>]*\bid="([^"]*)"[^>]*>(.*?)</h\1>', body, flags=re.S)
    intro, sections = plain(parts[0]), []
    for k in range(1, len(parts) - 3, 4):
        sections.append((html.unescape(parts[k + 1]), plain(parts[k + 2]), plain(parts[k + 3])))
    return intro, sections


def ilsharan_search(lang) -> str:
    """The full text of the Ilsharan pages, by section, for the search. Loaded by site.js the first time
    the search field is used, so the other pages stay light."""
    rows = [{"id": p["slug"], "a": a, "t": title, "x": text}
            for p in ilsharan_pages(lang) for a, title, text in p["sections"]]
    return ("/* Written by build.py from the Ilsharan pages: search index by section. Do not edit by hand. */\n"
            "window.WIKI_MORE = " + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n")


def ilsharan_tree(lang):
    """Menu entries under the Ilsharans example: the sheet, and the wiki home with every wiki page."""
    pages = ilsharan_pages(lang)
    if not pages:
        return []
    names = CIVS[lang]["parts"]
    node = lambda p, title=None: {"title": title or p["title"], "slug": p["slug"], "url": p["slug"] + ".html", "children": []}
    by = {p["rel"]: p for p in pages}
    out = []
    if "fiche.html" in by:
        out.append(node(by["fiche.html"], names[0]))
    if "wiki/00-accueil.html" in by:
        home = node(by["wiki/00-accueil.html"], names[1])
        home["children"] = [node(p) for p in pages if p["rel"].startswith("wiki/") and p["rel"] != "wiki/00-accueil.html"]
        out.append(home)
    return out


def copy_ilsharans(out: Path):
    """Copies the Ilsharan pages once per language to civilisations/ilsharans/<lang>/. Their links open the
    framed page of the site (target _top), so the address bar, the menu and the language stay right."""
    known = {p["rel"]: p["slug"] for p in ilsharan_pages()}
    for lang in ("fr", "en"):
        for p in ilsharan_pages(lang):
            rel = p["rel"]
            up = "../" * (rel.count("/") + 3)  # civilisations/ilsharans/<lang>/ + the page's own folders

            def link(m):
                attrs, href = m.group(1), m.group(2)
                if re.match(r"[a-z]+:|//", href):
                    return m.group(0)
                path, _, frag = href.partition("#")
                target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path)) if path else rel
                if target not in known:
                    return m.group(0)
                new = f'{up}{lang}/{known[target]}.html' + (f"#{frag}" if frag else "")
                return f'<a{attrs}href="{new}" target="_top"'
            page = re.sub(r'<a(\s[^>]*?)href="([^"]*)"', link, p["html"])
            dest = out / "civilisations" / "ilsharans" / lang / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(page, encoding="utf-8", newline="\n")
    return len(known)


# Hidden civilisations: lore in preparation, reachable only by its link, in each language whose pages exist.
# No menu entry, no link from the site, not in the search, and robots are asked not to index it. The key in the
# address keeps it from being guessed; the repository is public, so the pages can still be read there.
_HARTHINGS = HERE.parent.parent / "conception" / "lore" / "harthings"
HIDDEN_CIVS = {
    "harthings": {"key": "337ef13ead6d", "src": {"fr": _HARTHINGS / "html", "en": _HARTHINGS / "html-en"},
                  "strip": {"fr": "Les Harthings : civilisation en préparation.",
                            "en": "The Harthings: civilisation in preparation."},
                  "back": {"fr": "Accueil des Harthings", "en": "Harthings home"}},
}
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
_HID = {}


def hidden_pages(name, lang="fr"):
    """The pages of a hidden civilisation in one language, in reading order (sheet, wiki home, wiki pages).
    A page has the same slug in both languages, so the language switch goes from one to the other."""
    if (name, lang) not in _HID:
        c, pages = HIDDEN_CIVS[name], []
        src = c["src"].get(lang)
        if src and src.is_dir():
            rels = sorted(p.relative_to(src).as_posix() for p in src.rglob("*.html"))
            rels.sort(key=lambda r: (r != "fiche.html", r != "wiki/00-accueil.html", r))
            for rel in rels:
                page = (src / rel).read_text(encoding="utf-8")
                m = re.search(r"<title>(.*?)</title>", page, re.S)
                title = html.unescape(m.group(1)).split(" · ")[0].strip() if m else rel
                slug = f'{name}-{c["key"]}-' + rel[:-len(".html")].replace("/", "-")
                pages.append({"rel": rel, "slug": slug, "title": title, "html": page, "lang": lang})
        _HID[(name, lang)] = pages
    return _HID[(name, lang)]


def copy_hidden(out: Path, name):
    """Copies the pages to civilisations/<name>-<key>/<lang>/; their links open the framed pages (target _top)."""
    c, total = HIDDEN_CIVS[name], {}
    for lang in c["src"]:
        known = {p["rel"]: p["slug"] for p in hidden_pages(name, lang)}
        for p in hidden_pages(name, lang):
            rel = p["rel"]
            up = "../" * (rel.count("/") + 3)

            def link(m):
                attrs, href = m.group(1), m.group(2)
                if re.match(r"[a-z]+:|//", href):
                    return m.group(0)
                path, _, frag = href.partition("#")
                target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path)) if path else rel
                if target not in known:
                    return m.group(0)
                return f'<a{attrs}href="{up}{lang}/{known[target]}.html' + (f"#{frag}" if frag else "") + '" target="_top"'
            page = re.sub(r'<a(\s[^>]*?)href="([^"]*)"', link, p["html"])
            page = page.replace("<head>", "<head>\n" + NOINDEX, 1)
            dest = out / "civilisations" / f'{name}-{c["key"]}' / lang / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(page, encoding="utf-8", newline="\n")
        total[lang] = len(known)
    return total


def hidden_embed_html(name, p, frame):
    """One hidden page inside the site frame, like the Ilsharan example, with a strip back to its home."""
    c, lang = HIDDEN_CIVS[name], p["lang"]
    home = next((q["slug"] for q in hidden_pages(name, lang) if q["rel"] == "wiki/00-accueil.html"), p["slug"])
    page = embed_html(lang, p, frame)
    page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + NOINDEX, 1)
    page = re.sub(r'<p class="embed-strip">.*?</p>',
                  lambda m: f'<p class="embed-strip">{E(c["strip"][lang])} <a href="{home}.html">{E(c["back"][lang])}</a></p>', page, count=1, flags=re.S)
    return page.replace(f"../civilisations/ilsharans/{lang}/", f'../civilisations/{name}-{c["key"]}/{lang}/', 1)


# Fits the frame to the page it shows (same origin on the web; a local file:// copy keeps a scrolling frame),
# and scrolls to the anchor of the address.
EMBED_JS = """<script>
(function () {
  var f = document.getElementById("cadre");
  function doc() { try { return f.contentDocument; } catch (e) { return null; } }
  function fit() { var d = doc(); if (d && d.body) { f.style.height = d.body.scrollHeight + "px"; f.classList.add("fitted"); } }
  function go() {
    var d = doc(), h = decodeURIComponent(location.hash.slice(1)), el = d && h && d.getElementById(h);
    if (el) window.scrollTo(0, f.getBoundingClientRect().top + window.scrollY + el.getBoundingClientRect().top - 12);
  }
  var ready = false;
  function init() {
    var d = doc();
    if (ready || !d || !d.body || d.readyState !== "complete" || d.location.href === "about:blank") return;
    ready = true;
    d.documentElement.style.overflow = "hidden";
    fit(); go();
    setTimeout(function () { fit(); go(); }, 300);  // after web fonts
    if (window.ResizeObserver) new ResizeObserver(fit).observe(d.body);
  }
  f.addEventListener("load", init);
  init();
  window.addEventListener("hashchange", go);
})();
</script>"""


def embed_html(lang, p, frame):
    """One Ilsharan page inside the site frame: the top menu, a strip that marks it as an example, the page."""
    ui = UI[lang]
    top, sidebar, _, _, _, _, bottom = frame
    text, back = CIVS[lang]["banner"]
    if lang == "en" and p["lang"] == "fr":
        text = CIVS["en"]["banner_fr"]
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0d0f14">
<title>{E(p["title"])} · The Exiles of Shadowland</title>
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/themes.css">
<link rel="stylesheet" href="../assets/civ-kit.css">
<link rel="stylesheet" href="../assets/theme-sombreterre.css">
<link rel="stylesheet" href="../assets/wiki.css">
</head>
<body data-page="{p["slug"]}" class="theme-practical civ civ-sombreterre page-embed nav-top">
{top}
<div class="layout">
<nav class="sidebar" id="sommaire" aria-label="{ui["toc"]}">{sidebar}</nav>
<main class="main" id="contenu">
<p class="embed-strip">{E(text)} <a href="civilisation-ilsharans.html">{E(back)}</a></p>
<iframe class="embed-frame" id="cadre" title="{E(p["title"])}" lang="{p["lang"]}" src="../civilisations/ilsharans/{lang}/{p["rel"]}"></iframe>
</main>
</div>
{bottom}
<script src="wiki-data.js"></script>
<script src="../assets/site.js"></script>
{EMBED_JS}{GC_SCRIPT()}
</body>
</html>
"""


# The last group of the GitBook table of contents (legal notices, appendices) lives in the page footer.
FOOT_GROUPS = {"Informations complémentaires", "Additional Information"}
E = html.escape


def page_file(slug: str) -> str:
    return "chaine-ateliers.html" if slug == "chaine" else f"{E(slug)}.html"


def flatten(tree):
    """Every page of the menu tree with its path (groups and parent pages), in reading order."""
    flat = []

    def walk_tree(items, path):
        for it in items:
            if "group" in it:
                walk_tree(it["items"], path + [{"title": it["group"]}])
                continue
            flat.append((it, path))
            if it.get("children"):
                walk_tree(it["children"], path + [it])
    walk_tree(tree, [])
    return flat


def a_link(it, page, cls=""):
    classes = " ".join(c for c in (cls, "current" if it["id"] == page else "") if c)
    seal = (f'<img class="seal-mini" src="../assets/svg/sceaux/{it["seal"]}.svg" alt="" width="22" height="22">'
            if it.get("seal") else "")
    return (f'<a href="{it["url"]}"' + (f' class="{classes}"' if classes else "")
            + (' aria-current="page"' if it["id"] == page else "") + f">{seal}{E(it['title'])}</a>")


def chrome(lang, page, tree, foot, other, launcher, is_home, hero_page):
    """Returns (top, sidebar, crumbs, civ_head, civ_foot, pager, bottom) for one page."""
    T = CHROME[lang]
    menu = [g for g in tree if not g.get("foot")]
    flat = flatten(tree)
    current = next(((it, path) for it, path in flat if it["id"] == page), None)

    def dd_items(items):
        out = ""
        for it in items:
            out += a_link(it, page)
            for c in it.get("children", []):
                if c.get("children"):
                    out += (f'<div class="fly">{a_link(c, page, "sub has-fly")}<div class="fly-menu">'
                            + "".join(a_link(g, page) for g in c["children"]) + "</div></div>")
                else:
                    out += a_link(c, page, "sub")
        return out

    nav = "".join(
        f'<div class="dd"><button type="button" aria-expanded="false">{E(s["group"])}</button><div class="dd-menu">{dd_items(s["items"])}</div></div>'
        if "group" in s else a_link(s, page) for s in menu)
    langs = []
    for l in ("fr", "en"):
        if l == lang:
            langs.append(f'<a class="on" aria-current="true" href="{page_file(page)}" lang="{l}" aria-label="{T["langName"][l]}">{l.upper()}</a>')
        elif other:
            langs.append(f'<a href="../{l}/{page_file(other)}" hreflang="{l}" lang="{l}" aria-label="{T["langName"][l]}">{l.upper()}</a>')
        else:
            langs.append(f'<a href="#" data-noother aria-disabled="true" lang="{l}" aria-label="{T["langName"][l]}">{l.upper()}</a>')
    top = f"""<a class="skip" href="#contenu">{T["skip"]}</a>
{f'<div class="mock-ribbon">{T["ribbon"]}</div>' + chr(10) if T["ribbon"] else ""}<header class="topbar">
<button class="menu-toggle" type="button" aria-label="{T["openToc"]}" aria-expanded="false" aria-controls="sommaire"><span class="bars"></span><span class="label">{T["toc"]}</span></button>
<a class="brand" href="index.html"><img class="emblem" src="../assets/svg/logo/logo-rouge.svg" alt="" width="41" height="44"><span class="brand-text"><span class="brand-name" lang="en">The Exiles of Shadowland</span><span class="brand-motto">{T["motto"]}</span></span></a>
<nav class="topnav" aria-label="{T["menu"]}">{nav}</nav>
<div class="search">
<input type="search" placeholder="{T["search"]}" aria-label="{T["searchLabel"]}" aria-keyshortcuts="/" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="search-list">
<div class="search-results" id="search-list" role="listbox" aria-label="{T["searchLabel"]}" hidden></div>
<div class="sr-only" role="status" aria-live="polite"></div>
</div>
<div class="lang" role="group" aria-label="{T["lang"]}">{"".join(langs)}</div>
</header>"""

    def ul(items):
        return "<ul>" + "".join(f"<li>{a_link(it, page)}{ul(it['children']) if it.get('children') else ''}</li>" for it in items) + "</ul>"
    sidebar = (f'<button class="drawer-close" type="button" aria-label="{T["closeToc"]}">×</button>'
               + "".join(f'<div class="nav-group"><h2 class="nav-title">{E(s["group"])}</h2>{ul(s["items"])}</div>'
                         if "group" in s else f'<div class="top-link">{a_link(s, page)}</div>' for s in menu))

    crumbs = ""
    if current and not hero_page:
        it, path = current
        parts = [f'<a href="index.html">{T["home"]}</a>']
        shown = [p for k, p in enumerate(path)
                 if not (not p.get("url") and (path[k + 1]["title"] if k + 1 < len(path) else it["title"]) == p["title"])]
        for p in shown:
            parts.append(f'<a href="{p["url"]}">{E(p["title"])}</a>' if p.get("url") else f'<span class="crumb-group">{E(p["title"])}</span>')
        if page != "index":
            parts.append(f'<span aria-current="page">{E(it["title"])}</span>')
        crumbs = '<span class="sep" aria-hidden="true">❖</span>'.join(parts)

    # Banner at the top of the sheet: the section, and the parent page as a second line.
    if is_home:
        civ_head = '<header class="civ-head"><div class="civ-frise"></div></header>'
    else:
        section, motto = "The Exiles of Shadowland", ""
        if current:
            it, path = current
            if path:
                section = path[0]["title"]
                motto = path[-1]["title"] if len(path) > 1 else ""
            motto = motto or it.get("desc", "")
            if motto == section:
                motto = ""
        civ_head = (f'<header class="civ-head" aria-hidden="true"><div class="civ-bande"></div>'
                    f'<div class="civ-banner"><span class="emblem"></span><span><span class="people">{E(section)}</span>'
                    + (f'<span class="motto">{E(motto)}</span>' if motto else "") + '</span></div><div class="civ-frise"></div></header>')
    civ_foot = '<footer class="civ-foot"><div class="civ-frise"></div><div class="civ-bande"></div></footer>'

    pager = ""
    flat = [x for x in flat if not x[0].get("lost")]
    k = next((n for n, (it, _) in enumerate(flat) if it["id"] == page), None)
    if k is not None:
        def sec(n):
            it, path = flat[n]
            return path[0]["title"] if path else it["title"]

        def card(n, cls, label):
            it, _ = flat[n]
            change = f'<span class="pager-section">{E(sec(n))}</span>' if sec(n) != sec(k) else ""
            return f'<a class="{cls}" href="{it["url"]}"><span class="label">{label}</span>{change}<span class="title">{E(it["title"])}</span></a>'
        pager = (card(k - 1, "prev", T["prev"]) if k > 0 else "") + (card(k + 1, "next", T["next"]) if k + 1 < len(flat) else "")

    # Footer: the wiki column lists each menu group by name (link to its first page); the rules get their own column.
    rules_group = RULES[lang]["group"]
    firsts = [(s["group"], next((it for it in s["items"] if it.get("url")), None))
              for s in menu if "group" in s and s["group"] != rules_group]
    rules_links = "".join(a_link(it, page) for s in menu if s.get("group") == rules_group for it in s["items"])
    bottom = f"""<footer class="site-footer">
<div class="cols">
<div><h2 class="foot-title" lang="en">The Exiles of Shadowland</h2><p>{T["pitch"]}</p></div>
<div><h2 class="foot-title">{T["join"]}</h2><a href="{E(DISCORD)}" rel="noopener">{T["discord"]}</a>{f'<a href="{E(launcher)}">{T["launcher"]}</a>' if launcher else ""}<a href="mailto:{CONTACT}">{T["contact"]}</a></div>
<div><h2 class="foot-title">{T["wiki"]}</h2><a href="index.html">{T["home"]}</a>{"".join(f'<a href="{p["url"]}">{E(g)}</a>' for g, p in firsts if p)}</div>
{f'<div><h2 class="foot-title">{E(rules_group)}</h2>{rules_links}</div>' if rules_links else ""}
{"".join(f'<div><h2 class="foot-title">{E(g["group"])}</h2>{"".join(a_link(it, page) for it, _ in flatten(g["items"]))}</div>' for g in foot)}
</div>
<p class="farewell">{T["farewell"]}</p>
<div class="legal">{T["legal"]}</div>
</footer>
<div class="drawer-shade"></div>
<div class="toast" role="status"></div>"""
    return top, sidebar, crumbs, civ_head, civ_foot, pager, bottom


def GC_SCRIPT():
    if not GOATCOUNTER:
        return ""
    return f'\n<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'


def page_html(lang, slug, title, body_class, content, frame, extra_scripts="", hero=""):
    ui = UI[lang]
    top, sidebar, crumbs, civ_head, civ_foot, pager, bottom = frame
    crumbs = f'<nav class="crumbs" aria-label="{ui["crumbs"]}">{crumbs}</nav>\n' if crumbs else ""
    if hero:
        hero = hero.replace('<section class="hero">', '<section class="hero">\n<div class="civ-bande" aria-hidden="true"></div>', 1)
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0d0f14">
<title>{html.escape(title)} · The Exiles of Shadowland</title>
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/themes.css">
<link rel="stylesheet" href="../assets/civ-kit.css">
<link rel="stylesheet" href="../assets/theme-sombreterre.css">
<link rel="stylesheet" href="../assets/wiki.css">
</head>
<body data-page="{slug}" class="{body_class} nav-top">
{top}
<div class="layout">
<nav class="sidebar" id="sommaire" aria-label="{ui["toc"]}">{sidebar}</nav>
<main class="main" id="contenu">
{crumbs}{hero}<article class="content">
{civ_head}
{content}
{civ_foot}
</article>
<nav class="pager" aria-label="{ui["pager"]}">{pager}</nav>
</main>
</div>
{bottom}
<script src="wiki-data.js"></script>
<script src="../assets/site.js"></script>{extra_scripts}{GC_SCRIPT()}
</body>
</html>
"""


def build_lang(lang, src: Path, out: Path, pair_seals: dict | None = None):
    """Converts every page of one language. Pages are written later by write_lang, once the language
    pairs are known (the language switch is part of the frame)."""
    groups = read_summary(src)
    taken, links = set(), {}
    pages, parent = [], {}
    for g in groups:
        for it in walk(g["items"]):
            it["slug"] = slug_for(it["md"], taken)
            links[posixpath.normpath(it["md"])] = it["slug"]
            pages.append(it)
            for c in it["children"]:
                parent[id(c)] = it

    # Seals: by file stem in French; by position in English.
    seals = {}
    for k, it in enumerate(pages):
        stem = posixpath.splitext(posixpath.basename(it["md"]))[0]
        seal = SEALS_FR.get(stem) if lang == "fr" else (pair_seals or {}).get(k)
        if seal:
            seals[it["slug"]] = seal
    SEALED.clear()
    SEALED.update(seals)

    # The trade wheel closes the list of trades (after the Functions).
    wheel_parent = next((it for it in pages if seals.get(it["slug"]) == "fonctions"), None)
    wheel_parent = parent.get(id(wheel_parent)) if wheel_parent else None
    if wheel_parent:
        wheel_parent["children"].append({"title": WHEEL[lang]["title"], "slug": "chaine", "url": "chaine-ateliers.html",
                                         "desc": WHEEL[lang]["desc"], "children": []})

    lore_root = next((it for it in pages if posixpath.normpath(it["md"]) == "lore-and-roleplay/01-lore/README.md"), None)
    if lore_root:
        C = CIVS[lang]
        lore_root["children"].append({"title": C["title"], "slug": "civilisations", "url": "civilisations.html", "desc": C["desc"],
                                      "children": [{"title": t, "slug": "civilisation-ilsharans", "url": "civilisation-ilsharans.html",
                                                    "desc": d, "children": ilsharan_tree(lang)} for t, d in C["items"]]})

    dest = out / lang
    dest.mkdir(parents=True, exist_ok=True)
    media, texts, missing_src, built = {}, {}, [], []
    for it in pages:
        f = src / it["md"]
        if not f.is_file():
            missing_src.append(it["md"])
            continue
        conv = Converter(src, posixpath.normpath(it["md"]), links, media, lang)
        content = conv.convert(f.read_text(encoding="utf-8"))
        texts[it["slug"]] = plain(content)[:4000]
        is_home = it["md"] == "README.md"
        lore = "/01-lore/" in "/" + it["md"]
        up = parent.get(id(it))
        if lore and up and posixpath.basename(it["md"]).lower() != "readme.md" and "<blockquote>" in content:
            others = [s for s in up["children"] if s is not it and s.get("md")]
            content = story(content, up["title"], others, lang)
        elif lore:
            content = link_cards(content)
        if posixpath.basename(it["md"]) in ("civilisations_creation.md", "fondation-des-peuples-et-des-origines.md"):
            content, n = re.subn(r'(<h2 id="[^"]*">[^<]*meta lore)', f'<div class="hint hint-tip"><p>{CIVS[lang]["hint"]}</p></div>\n\\1',
                                 content, count=1)
            assert n == 1, "civilisations page: meta lore heading not found"
        if posixpath.dirname(it["md"]).lower().endswith("roadmap"):
            content = roadmap(content)
        if it["children"] and not is_home:
            content += "\n" + section_index(it["children"], lang, content)
        if it["slug"] in seals:
            seal = seals[it["slug"]]
            content = wheel_link(content, seal, lang)
            content = re.sub(r"<h1 id=\"([^\"]+)\">(.*?)</h1>",
                             lambda m: f'<div class="page-head metier"><img class="seal-img" src="../assets/svg/sceaux/{seal}.svg" alt="" width="84" height="84"><h1 id="{m.group(1)}">{m.group(2)}</h1></div>',
                             content, count=1)
        hero = ""
        if is_home:
            content = home(re.sub(r"<h1 [^>]*>.*?</h1>\n?", "", content, count=1))
            hero = (THEME / f"hero.{lang}.html").read_text(encoding="utf-8")
        body_class = "home civ civ-sombreterre" if is_home else ("theme-lore civ civ-sombreterre" if lore else "theme-practical civ civ-sombreterre")
        if lang == "fr":
            content, hero = nbsp_fr(content), nbsp_fr(hero)
        built.append({"slug": it["slug"], "file": f"{it['slug']}.html", "title": conv.title or it["title"],
                      "class": body_class, "content": content, "hero": hero, "home": is_home})

    # Extra page: the trade wheel.
    extra = []
    if wheel_parent:
        trades = src / posixpath.dirname(next(it["md"] for it in pages if seals.get(it["slug"]) == "forgeron"))
        subprocess.run([sys.executable, "-I", str(HERE / "tools" / "chaine.py"), str(trades), str(dest / "chaine-data.js"), lang],
                       check=True, capture_output=True)
        body = (THEME / f"chaine.{lang}.html").read_text(encoding="utf-8")
        texts["chaine"] = plain(body)[:4000]
        built.append({"slug": "chaine", "file": "chaine-ateliers.html", "title": WHEEL[lang]["title"],
                      "class": "theme-practical civ civ-sombreterre page-chaine", "content": nbsp_fr(body) if lang == "fr" else body,
                      "hero": "", "home": False,
                      "scripts": '\n<script src="chaine-data.js"></script>\n<script src="../assets/chaine.js"></script>'})
        extra.append("chaine")

    # Lost page: where every link to a page not written yet leads.
    L = CIVS[lang]["lost"]
    built.append({"slug": "404", "file": "404.html", "title": L[0], "class": "theme-practical civ civ-sombreterre page-lost",
                  "content": f'<div class="lost">{LOST_SVG.read_text(encoding="utf-8")}<h1 id="perdu">{L[1]}</h1><p>{L[2]}</p>'
                             f'<div class="actions"><a class="btn btn-primary" href="index.html">{L[3]}</a></div></div>',
                  "hero": "", "home": False})
    if lang == "fr":
        built[-1]["content"] = nbsp_fr(built[-1]["content"])
    extra.append("404")

    # Civilisations index and the Ilsharans example (written in the theme).
    for slug, tpl, title in (("civilisations", "civilisations", CIVS[lang]["title"]),
                             ("civilisation-ilsharans", "ilsharans", CIVS[lang]["items"][0][0])):
        body = (THEME / f"{tpl}.{lang}.html").read_text(encoding="utf-8").replace("<!--ILSH-EN-->", ilsharan_en_hint())
        texts[slug] = plain(body)[:4000]
        built.append({"slug": slug, "file": f"{slug}.html", "title": title, "class": "theme-practical civ civ-sombreterre",
                      "content": nbsp_fr(body) if lang == "fr" else body, "hero": "", "home": False})
        extra.append(slug)
    for p in ilsharan_pages(lang):
        texts[p["slug"]] = p["text"]

    # Rules written for the site only (not in the GitBook): Discord rules and server rules outside RP.
    for slug, tpl in RULES_PAGES:
        body = (THEME / f"{tpl}.{lang}.html").read_text(encoding="utf-8")
        texts[slug] = plain(body)[:4000]
        built.append({"slug": slug, "file": f"{slug}.html", "title": RULES[lang]["pages"][slug],
                      "class": "theme-practical civ civ-sombreterre", "content": nbsp_fr(body) if lang == "fr" else body,
                      "hero": "", "home": False})
        extra.append(slug)

    # Discord bots terms and privacy policy (theme/conditions-bots.*.html, theme/confidentialite-bots.*.html),
    # listed in the footer with the legal pages.
    for slug in BOT_PAGES:
        body = (THEME / f"{slug}.{lang}.html").read_text(encoding="utf-8")
        texts[slug] = plain(body)[:4000]
        built.append({"slug": slug, "file": f"{slug}.html", "title": BOTS[lang][slug],
                      "class": "theme-practical civ civ-sombreterre", "content": nbsp_fr(body) if lang == "fr" else body,
                      "hero": "", "home": False})
        extra.append(slug)

    # Site legal notice: written in the theme (the GitBook has its own licence page), filled in by hand.
    body = (THEME / f"legal.{lang}.html").read_text(encoding="utf-8")
    texts["legal-site"] = plain(body)[:4000]
    built.append({"slug": "legal-site", "file": "legal-site.html", "title": CHROME[lang]["legal_title"],
                  "class": "theme-practical civ civ-sombreterre", "content": nbsp_fr(body) if lang == "fr" else body,
                  "hero": "", "home": False})
    extra.append("legal-site")

    # Menu tree: single-page groups are gathered into « Le projet »; the last group goes to the footer.
    def node(it):
        n = {"id": it["slug"], "title": it["title"], "url": it.get("url") or f"{it['slug']}.html"}
        if it.get("desc"):
            n["desc"] = it["desc"]
        if it.get("lost"):
            n["lost"] = True
        if it["slug"] in seals:
            n["seal"] = seals[it["slug"]]
        if it["children"]:
            n["children"] = [node(c) for c in it["children"]]
        return n

    tree, project, foot = [], None, []
    for g in groups:
        if g["group"] is None:
            tree.extend(node(it) for it in g["items"])
        elif g["group"] in FOOT_GROUPS:
            foot.append({"group": g["group"], "items": [node(it) for it in g["items"]], "foot": True})
            # Site-only legal pages get their own footer column, so the GitBook one stays short.
            foot.append({"group": BOTS[lang]["group"], "foot": True,
                         "items": [{"id": "legal-site", "title": CHROME[lang]["legal_title"], "url": "legal-site.html"}]
                         + [{"id": s, "title": BOTS[lang][s], "url": f"{s}.html"} for s in BOT_PAGES]})
        elif len(g["items"]) == 1 and not g["items"][0]["children"]:
            if project is None:  # the project group stands where the first single-page group stood
                project = {"group": PROJECT_GROUP[lang], "items": []}
                tree.append(project)
            project["items"].append(node(g["items"][0]))
        else:
            tree.append({"group": g["group"], "items": [node(it) for it in g["items"]]})

    # The rules group stands right after the Roleplay group (or at the end of the menu).
    rules = {"group": RULES[lang]["group"], "items": [{"id": s, "title": RULES[lang]["pages"][s], "url": f"{s}.html"}
                                                      for s, _ in RULES_PAGES]}
    at = next((k + 1 for k, g in enumerate(tree) if g.get("group") in ("Roleplay",)), len(tree))
    tree.insert(at, rules)
    # The GitBook « Règles RP » page moves from the Roleplay group to the head of the rules group.
    for g in tree:
        if g is not rules and "group" in g:
            rp = next((it for it in g["items"] if it["id"] == "regles-rp"), None)
            if rp:
                g["items"].remove(rp)
                rules["items"].insert(0, rp)
                break

    # The launcher guide has its own entry at the end of the top menu, so it is easy to find:
    # a single page leaves « Le projet » and stands alone; a group of pages becomes a dropdown.
    for g in list(tree):
        if "group" not in g or g.get("foot"):
            continue
        lnode = next((it for it in g["items"] if "launcher" in it["id"]), None)
        if not lnode:
            continue
        if g is project:
            g["items"].remove(lnode)
            lnode["title"] = CHROME[lang]["launcher"]
            tree.append(lnode)
            if not g["items"]:
                tree.remove(g)
        else:
            tree.remove(g)
            g["group"] = CHROME[lang]["launcher"]
            tree.append(g)
        break

    launcher = next((it["slug"] + ".html" for it in pages if "launcher" in it["md"].lower()), "")
    return {"tree": tree, "foot": foot, "texts": texts, "pages": pages, "extra": extra, "missing": missing_src,
            "seals_by_pos": {k: SEALS_FR.get(posixpath.splitext(posixpath.basename(it["md"]))[0]) for k, it in enumerate(pages)},
            "launcher": launcher, "media": media, "built": built}


def write_lang(lang, res, out: Path, other: dict):
    tree = res["tree"] + res["foot"]
    # The launcher pages open with a switch between them, so each one leads to the other at a glance.
    lgroup = next((g for g in res["tree"] if g.get("group") == CHROME[lang]["launcher"]), None)
    lslugs = [it["id"] for it in lgroup["items"]] if lgroup else []
    for p in res["built"]:
        if p["slug"] in lslugs and len(lslugs) > 1:
            switch = ('<nav class="page-switch" aria-label="' + E(CHROME[lang]["launcher"]) + '">' + "".join(
                f'<a href="{E(it["url"])}"' + (' aria-current="page"' if it["id"] == p["slug"] else "") + f'>{E(it["title"])}</a>'
                for it in lgroup["items"]) + "</nav>")
            p["content"] = re.sub(r"(</h1>)", lambda m: m.group(1) + "\n" + switch, p["content"], count=1)
        frame = chrome(lang, p["slug"], tree, res["foot"], other.get(p["slug"]), res["launcher"], p["home"], bool(p["hero"]))
        (out / lang / p["file"]).write_text(
            page_html(lang, p["slug"], p["title"], p["class"], p["content"].replace(SITE_URL, "../"), frame, p.get("scripts", ""), p["hero"]),
            encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fr", default=str(HERE.parent / "sombreterre-vintagestory"))
    ap.add_argument("--en", default=str(HERE.parent.parent / "worktrees" / "sombreterre-vintagestory-en"))
    ap.add_argument("--out", default=str(HERE / "site"))
    a = ap.parse_args()
    out = Path(a.out)
    # The folder is emptied rather than removed: it may be open in a file explorer or a terminal.
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    shutil.copytree(THEME / "assets", out / "assets")

    fr = build_lang("fr", Path(a.fr), out)
    en = build_lang("en", Path(a.en), out, pair_seals={k: v for k, v in fr["seals_by_pos"].items() if v})
    copy_media({**fr["media"], **en["media"]}, out / "media")
    civ_pages = copy_ilsharans(out)
    for name in HIDDEN_CIVS:
        print(f"{name} (hidden): {copy_hidden(out, name)} pages")
    print(f"ilsharans: {civ_pages} pages" if civ_pages else "ilsharans: source folder not found, example pages not copied")

    # Language pairs: pages at the same place in both tables of contents (and the wheel).
    fr_slugs = [it["slug"] for it in fr["pages"]]
    en_slugs = [it["slug"] for it in en["pages"]]
    pairs_fr = {f: e for f, e in zip(fr_slugs, en_slugs)} if len(fr_slugs) == len(en_slugs) else {}
    if "chaine" in fr["extra"] and "chaine" in en["extra"]:
        pairs_fr["chaine"] = "chaine"
    pairs_fr["404"] = "404"
    pairs_fr["legal-site"] = "legal-site"
    for slug in [s for s, _ in RULES_PAGES] + list(BOT_PAGES):
        pairs_fr[slug] = slug
    pairs_fr["civilisations"] = "civilisations"
    pairs_fr["civilisation-ilsharans"] = "civilisation-ilsharans"
    for p in ilsharan_pages():
        pairs_fr[p["slug"]] = p["slug"]
    for name in HIDDEN_CIVS:  # only the pages that exist in both languages switch
        en_hidden = {q["slug"] for q in hidden_pages(name, "en")}
        for p in hidden_pages(name, "fr"):
            if p["slug"] in en_hidden:
                pairs_fr[p["slug"]] = p["slug"]
    pairs_en = {e: f for f, e in pairs_fr.items()}

    for lang, res, other in (("fr", fr, pairs_fr), ("en", en, pairs_en)):
        write_lang(lang, res, out, other)
        for p in ilsharan_pages(lang):
            frame = chrome(lang, p["slug"], res["tree"] + res["foot"], res["foot"], other.get(p["slug"]), res["launcher"], False, True)
            (out / lang / f'{p["slug"]}.html').write_text(embed_html(lang, p, frame), encoding="utf-8", newline="\n")
        for name in HIDDEN_CIVS:
            for p in hidden_pages(name, lang):
                frame = chrome(lang, p["slug"], res["tree"] + res["foot"], res["foot"], other.get(p["slug"]), res["launcher"], False, True)
                (out / lang / f'{p["slug"]}.html').write_text(hidden_embed_html(name, p, frame), encoding="utf-8", newline="\n")
        if ilsharan_pages():
            (out / lang / "search-more.js").write_text(ilsharan_search(lang), encoding="utf-8", newline="\n")
        data = {"lang": lang, "tree": res["tree"] + res["foot"], "text": res["texts"]}
        (out / lang / "wiki-data.js").write_text(
            "/* Written by build.py from the GitBook SUMMARY.md: search index. Do not edit by hand. */\nwindow.WIKI = "
            + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8", newline="\n")
    # Root page: the language chosen last time, else the browser's, else French.
    (out / "index.html").write_text(
        '<!DOCTYPE html>\n<meta charset="utf-8">\n<title>The Exiles of Shadowland</title>\n'
        '<script>var l;try{l=localStorage.getItem("wiki-lang")}catch(e){}'
        'l=l||((navigator.language||"").slice(0,2)==="en"?"en":"fr");location.replace(l+"/index.html");</script>\n'
        '<noscript><meta http-equiv="refresh" content="0; url=fr/index.html"></noscript>\n'
        '<a href="fr/index.html">Français</a> · <a href="en/index.html" lang="en">English</a>\n', encoding="utf-8", newline="\n")

    # GitHub Pages serves the root 404.html for any unknown address, at any depth: it forwards to the
    # lost page of the visitor's language. .nojekyll: the files are served as they are.
    (out / "404.html").write_text(
        '<!DOCTYPE html>\n<meta charset="utf-8">\n<title>The Exiles of Shadowland</title>\n'
        '<script>var l;try{l=localStorage.getItem("wiki-lang")}catch(e){}'
        f'l=l||((navigator.language||"").slice(0,2)==="en"?"en":"fr");location.replace("{PAGES_BASE}"+l+"/404.html");</script>\n'
        f'<a href="{PAGES_BASE}fr/404.html">Page introuvable</a> · <a href="{PAGES_BASE}en/404.html" lang="en">Page not found</a>\n',
        encoding="utf-8", newline="\n")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    for lang, res in (("fr", fr), ("en", en)):
        print(f"{lang}: {len(res['pages'])} pages from SUMMARY.md, extra: {res['extra'] or '-'}, media: {len(res['media'])}")
        for m in res["missing"]:
            print(f"  missing source file: {m}")
    if not pairs_fr:
        print("warning: FR and EN tables of contents differ in length; language switch disabled")


if __name__ == "__main__":
    main()
