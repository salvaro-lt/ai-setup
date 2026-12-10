#!/usr/bin/env python3
"""Static checker for awesome-docs HTML documents.

Usage:
    python3 check_doc.py <file.html> [--audience exec] [--json]

Exits 1 when any ERROR is found. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser

ALLOWED_SCRIPT_HOSTS = ("cdnjs.cloudflare.com", "cdn.jsdelivr.net", "unpkg.com")
ALLOWED_STYLE_HOSTS = ("fonts.googleapis.com",)
REQUIRED_TOKENS = [
    "--font-display", "--font-body", "--font-mono",
    "--bg", "--bg-alt", "--surface", "--surface-2",
    "--ink", "--ink-2", "--muted", "--line", "--line-strong",
    "--accent", "--accent-ink", "--accent-soft", "--accent-2",
    "--good", "--warn", "--bad", "--radius", "--ease",
]
CONTRAST_PAIRS = [  # (fg, bg, minimum)
    ("--ink", "--bg", 7.0), ("--ink-2", "--bg", 4.5), ("--muted", "--bg", 4.5),
    ("--muted", "--surface", 4.5), ("--accent", "--bg", 4.5), ("--accent-ink", "--accent", 4.5),
    ("--good", "--good-soft", 4.5), ("--warn", "--warn-soft", 4.5), ("--bad", "--bad-soft", 4.5),
]
FILLER = [
    "seamless", "seamlessly", "robust", "leverage", "leveraging", "cutting-edge", "revolutionary",
    "game-changing", "game changer", "world-class", "best-in-class", "unlock", "empower",
    "synergy", "delve", "elevate", "holistic", "next-generation", "state-of-the-art",
    "award-winning",
]
PLACEHOLDERS = [
    r"lorem ipsum", r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b", r"\bXXX\b", r"\{\{", r"\}\}",
    r"\bService [AB]\b", r"sample document", r"sample data", r"replace with",
]
LABEL_HEADINGS = {
    "overview", "background", "introduction", "summary", "options", "risks", "timeline",
    "next steps", "conclusion", "context", "details", "analysis", "results", "appendix",
}
CLAIM_AUDIENCES = {"exec", "board", "product", "sales", "customer", "finance"}
WORD_BUDGET = {"exec": 900, "board": 1500, "sales": 900, "customer": 700, "product": 1600, "finance": 1500,
               "architect": 1500, "engineering": 2200, "risk": 1600, "ops": 1800, "onboarding": 1400, "design": 1400}
MAX_SECTIONS = 6      # after the hero
MAX_FOLDS = 2
VISUAL_DEVICES = r'<figure\b|<table\b|class="[^"]*\b(?:kpis|compare|options|decisions|timeline|journey|steps|code|scorecard)\b'

STANDFIRST_MAX = 45


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, dict]] = []
        self.text: list[str] = []
        self.hero_text: list[str] = []
        self.standfirst: list[str] = []
        self.headings: list[tuple[int, str]] = []
        self._heading: list | None = None
        self.css: list[str] = []
        self.scripts_src: list[str] = []
        self.links: list[dict] = []
        self.imgs: list[dict] = []
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.metas: dict[str, str] = {}
        self.html_attrs: dict = {}
        self.has_doctype = False
        self.title = ""
        self.svg_img_without_title = 0
        self.figures = 0
        self.figcaptions = 0
        self.tables = 0
        self.tables_with_th = 0
        self.tabpanels_hidden = 0
        self._svg: list = []
        self._in_style = self._in_script = self._in_title = False

    def handle_decl(self, decl):
        if decl.lower().startswith("doctype html"):
            self.has_doctype = True

    def _classes(self, attrs):
        return (attrs.get("class") or "").split()

    def in_class(self, cls):
        return any(cls in self._classes(a) for _, a in self.stack)

    def handle_starttag(self, tag, attrs_list):
        a = {k: (v or "") for k, v in attrs_list}
        if tag == "html":
            self.html_attrs = a
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "meta":
            if a.get("name"):
                self.metas[a["name"].lower()] = a.get("content", "")
            if "charset" in a:
                self.metas["charset"] = a["charset"]
        elif tag == "link":
            self.links.append(a)
        elif tag == "script":
            self._in_script = True
            if a.get("src"):
                self.scripts_src.append(a["src"])
        elif tag == "style":
            self._in_style = True
        elif tag == "title":
            self._in_title = True
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        elif tag == "figure":
            self.figures += 1
        elif tag == "figcaption":
            self.figcaptions += 1
        elif tag == "table":
            self.tables += 1
            self._table_has_th = False
        elif tag == "th":
            if getattr(self, "_table_has_th", None) is False:
                self._table_has_th = True
                self.tables_with_th += 1
        elif tag == "svg":
            self._svg.append({"role": a.get("role"), "title": False})
        elif tag == "title" and self._svg:
            self._svg[-1]["title"] = True
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading = [int(tag[1]), []]
        if a.get("role") == "tabpanel" and "hidden" in a:
            self.tabpanels_hidden += 1
        if tag not in ("meta", "link", "img", "br", "hr", "input", "source", "path", "rect", "line",
                       "circle", "use", "stop", "col", "wbr"):
            self.stack.append((tag, a))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False
        elif tag == "style":
            self._in_style = False
        elif tag == "title":
            self._in_title = False
        elif tag == "svg" and self._svg:
            s = self._svg.pop()
            if s["role"] == "img" and not s["title"]:
                self.svg_img_without_title += 1
        if self._heading and tag == f"h{self._heading[0]}":
            self.headings.append((self._heading[0], " ".join("".join(self._heading[1]).split())))
            self._heading = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self._in_style:
            self.css.append(data)
            return
        if self._in_script:
            return
        if self._in_title:
            if self._svg:
                self._svg[-1]["title"] = True
            else:
                self.title += data
            return
        self.text.append(data)
        if self._heading:
            self._heading[1].append(data)
        if self.in_class("hero") and not self.in_class("kpis"):
            self.hero_text.append(data)
        if self.in_class("standfirst"):
            self.standfirst.append(data)


def words(s: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][\w'’%.$-]*", s)


def hex_to_rgb(h: str):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return None
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(rgb):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse_tokens(block: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", block)}


def css_blocks(css: str):
    """Return (light_root, dark_root) token dicts."""
    light: dict[str, str] = {}
    for m in re.finditer(r"(?<![\w\]\)])\:root\s*\{([^{}]*)\}", css):
        light.update(parse_tokens(m.group(1)))
    dark: dict[str, str] = {}
    m = re.search(r':root\[data-theme="dark"\]\s*\{([^{}]*)\}', css)
    if m and "--bg" in m.group(1):
        dark = parse_tokens(m.group(1))
    else:
        m = re.search(r"prefers-color-scheme:\s*dark\)\s*\{\s*:root[^{]*\{([^{}]*)\}", css)
        if m:
            dark = parse_tokens(m.group(1))
    return light, dark


def strip_media(css: str, name: str, at: str = "@media") -> str:
    out, i = [], 0
    pat = re.compile(at + r"[^{]*" + name + r"[^{]*\{")
    while True:
        m = pat.search(css, i)
        if not m:
            out.append(css[i:])
            break
        out.append(css[i:m.start()])
        depth, j = 1, m.end()
        while j < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        i = j
    return "".join(out)


def check(path: str, audience_override: str | None):
    raw = open(path, encoding="utf-8").read()
    d = Doc()
    d.feed(raw)
    css = "\n".join(d.css)
    text = " ".join(" ".join(d.text).split())
    errors, warns, info = [], [], []
    E, W = errors.append, warns.append

    # document basics
    if not d.has_doctype:
        E("Missing <!doctype html>.")
    if not d.html_attrs.get("lang"):
        E("<html> has no lang attribute.")
    if "charset" not in d.metas:
        E("Missing <meta charset>.")
    if "viewport" not in d.metas:
        E("Missing <meta name=viewport>.")
    title = d.title.strip()
    if not title:
        E("Missing <title>.")
    elif len(title.split()) > 6 or ":" in title:
        W(f"<title> should be a short name (2-4 words): {title!r}.")
    size = os.path.getsize(path)
    if size > 16 * 1024 * 1024:
        E(f"File is {size/1e6:.1f} MB; keep it under 16 MB.")
    elif size > 2 * 1024 * 1024:
        W(f"File is {size/1e6:.1f} MB; consider smaller images.")

    audience = (audience_override or d.metas.get("audience", "")).strip().lower()
    style = d.metas.get("style-guide", "").strip().lower()
    if not audience:
        W('No <meta name="audience">; audience checks skipped.')
    if not style:
        W('No <meta name="style-guide">.')

    # external resources
    for src in d.scripts_src:
        if src.startswith(("http:", "https:", "//")):
            host = re.sub(r"^(https?:)?//", "", src).split("/")[0]
            if host not in ALLOWED_SCRIPT_HOSTS:
                E(f"Script from non-allowed host: {src}")
            if not re.search(r"@\d+\.\d+\.\d+|/\d+\.\d+\.\d+/", src):
                E(f"Script version not pinned (use an exact x.y.z): {src}")
    for ln in d.links:
        rel, href = ln.get("rel", "").lower(), ln.get("href", "")
        if "stylesheet" in rel and href.startswith(("http:", "https:", "//")):
            host = re.sub(r"^(https?:)?//", "", href).split("/")[0]
            if host not in ALLOWED_STYLE_HOSTS:
                E(f"Stylesheet from non-allowed host (fonts.googleapis.com only): {href}")
            elif "display=swap" not in href:
                W("Google Fonts URL without display=swap.")

    # tokens, themes, motion, print
    light, dark = css_blocks(css)
    missing = [t for t in REQUIRED_TOKENS if t not in light]
    if missing:
        E("Missing tokens on :root: " + ", ".join(missing))
    if "prefers-color-scheme" not in css or 'data-theme="dark"' not in css:
        E('Dark mode needs both @media (prefers-color-scheme: dark) and :root[data-theme="dark"].')
    if not dark:
        W("Could not read a dark token block; dark contrast not checked.")
    animated = re.search(r"\b(transition|animation)\s*:", css) or "requestAnimationFrame" in raw
    if animated and "prefers-reduced-motion" not in css:
        E("Has motion but no prefers-reduced-motion handling.")
    if "@media print" not in css:
        E("No @media print stylesheet.")

    for name, toks in (("light", light), ("dark", dark)):
        for fg, bg, minimum in CONTRAST_PAIRS:
            a, b = toks.get(fg), toks.get(bg)
            if not a or not b:
                continue
            ra, rb = hex_to_rgb(a), hex_to_rgb(b)
            if not ra or not rb:
                continue
            c = contrast(ra, rb)
            if c < minimum:
                E(f"Contrast {name}: {fg} {a} on {bg} {b} is {c:.2f}:1 (needs {minimum}:1).")

    # content visible without JS
    body_css = strip_media(strip_media(strip_media(css, "print"), "prefers-reduced-motion"), "", "@keyframes")
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", body_css):
        sel, decl = m.group(1).strip(), m.group(2)
        if re.search(r"opacity\s*:\s*0(?![.\d])", decl) and ".js" not in sel and ":not(" not in sel \
                and not re.search(r":(hover|focus|active)|::(before|after)|\.is-|\[aria-|doc-title", sel):
            E(f"'{sel}' sets opacity:0 without html.js scoping; content would be invisible without JS.")
    if d.tabpanels_hidden:
        E("A role=tabpanel has the hidden attribute in markup; it stays hidden without JS. Let the script hide it.")

    # hex colours outside token blocks
    no_tokens = re.sub(r":root[^{]*\{[^{}]*\}", "", strip_media(strip_media(css, "print"), "prefers-color-scheme"))
    stray = sorted(set(re.findall(r"#[0-9a-fA-F]{3,8}\b", no_tokens)))
    if stray:
        W(f"{len(stray)} hex colour(s) outside token blocks ({', '.join(stray[:6])}); prefer tokens.")
    inline_hex = re.findall(r'style="[^"]*#[0-9a-fA-F]{3,6}', raw)
    if inline_hex:
        W(f"{len(inline_hex)} inline style(s) with hex colours; use tokens.")

    # structure
    h1s = [h for h in d.headings if h[0] == 1]
    if len(h1s) != 1:
        E(f"Expected exactly one <h1>, found {len(h1s)}.")
    prev = 0
    for lvl, txt in d.headings:
        if prev and lvl > prev + 1:
            W(f"Heading level skips from h{prev} to h{lvl}: {txt[:60]!r}")
        prev = lvl
    dupes = sorted({i for i in d.ids if d.ids.count(i) > 1})
    if dupes:
        E("Duplicate ids: " + ", ".join(dupes))
    for h in d.hrefs:
        if h.startswith("#") and len(h) > 1 and h[1:] not in d.ids:
            E(f"Link to missing anchor {h}")
    for img in d.imgs:
        if "alt" not in img:
            E(f"<img> without alt: {img.get('src', '')[:60]}")
    if d.svg_img_without_title:
        E(f"{d.svg_img_without_title} <svg role=img> without <title>.")
    if d.figures and d.figcaptions < d.figures:
        W(f"{d.figures - d.figcaptions} figure(s) without a figcaption stating the takeaway.")
    if d.tables and d.tables_with_th < d.tables:
        W(f"{d.tables - d.tables_with_th} table(s) without header cells.")

    # copy quality
    for pat in PLACEHOLDERS:
        for m in re.finditer(pat, text, re.I):
            ctx = text[max(0, m.start() - 30): m.end() + 30]
            E(f"Placeholder text: …{ctx}…")
            break
    low = text.lower()
    found = [w for w in FILLER if re.search(r"\b" + re.escape(w) + r"\b", low)]
    if found:
        W("Filler words: " + ", ".join(found))

    if style == "launch" and h1s and len(words(h1s[0][1])) > 6:
        W(f"Launch style needs a hero title of six words or fewer; this one has {len(words(h1s[0][1]))}.")

    # audience checks
    total_words = len(words(text))
    read_min = max(1, round(total_words / 230))
    info.append(f"{total_words} words, about {read_min} min read.")
    sf = len(words(" ".join(d.standfirst)))
    if sf > STANDFIRST_MAX:
        W(f"Standfirst is {sf} words; keep it at {STANDFIRST_MAX} or fewer.")
    if audience:
        budget = WORD_BUDGET.get(audience)
        if budget and total_words > budget:
            W(f"{total_words} words is long for '{audience}' (budget about {budget}). Cut to one idea per section; link to the source for detail.")
        if audience in CLAIM_AUDIENCES:
            for lvl, txt in d.headings:
                if lvl == 2 and (txt.lower().strip(" .") in LABEL_HEADINGS or len(words(txt)) < 4):
                    W(f"h2 reads like a label, not a claim, for '{audience}': {txt!r}")
        if audience in {"exec", "board"}:
            hero_words = len(words(" ".join(d.hero_text)))
            if hero_words > 110:
                W(f"Hero has {hero_words} words; an exec first screen should stay under ~90.")
            if not re.search(r"\d", " ".join(d.hero_text) + " ".join(t for t in d.text)):
                W("No numbers at all; leadership documents need evidence.")

    # focus: one key idea at a time
    body = raw.split("</section>", 1)[1] if 'class="hero"' in raw else raw
    secs = re.split(r'<section\b[^>]*class="[^"]*\bsec\b', body)[1:]
    if len(secs) > MAX_SECTIONS:
        W(f"{len(secs)} sections after the hero; keep at most {MAX_SECTIONS}, one idea each. Cut or split into another document.")
    for s_html in secs:
        h = re.search(r"<h2[^>]*>(.*?)</h2>", s_html, re.S)
        name = re.sub(r"<[^>]+>", "", h.group(1)).strip()[:60] if h else "(untitled section)"
        part = s_html.split("</section>")[0]
        panels = re.split(r'role="tabpanel"', part)[1:] or [part]   # each tab is its own view
        n = max(len(re.findall(VISUAL_DEVICES, p)) for p in panels)
        if n > 1:
            W(f"Section {name!r} has {n} visual devices; one section, one idea, one visual.")
    folds = len(re.findall(r'<details\b', raw))
    if folds > MAX_FOLDS:
        W(f"{folds} folds; keep at most {MAX_FOLDS}. Folded detail is still length: cut it or link to the source.")

    return {"file": path, "audience": audience, "style": style, "errors": errors, "warnings": warns, "info": info}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--audience", help="override <meta name=audience>")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = check(args.file, args.audience)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"awesome-docs check: {res['file']}")
        print(f"  audience={res['audience'] or '-'}  style={res['style'] or '-'}")
        for i in res["info"]:
            print(f"  info   {i}")
        for e in res["errors"]:
            print(f"  ERROR  {e}")
        for w in res["warnings"]:
            print(f"  WARN   {w}")
        print(f"  {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
    sys.exit(1 if res["errors"] else 0)


if __name__ == "__main__":
    main()
