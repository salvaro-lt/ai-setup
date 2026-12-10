#!/usr/bin/env python3
"""Build assets/visuals.html: every viz.py example, switchable across all style guides.

    python3 gallery.py [--out ../assets/visuals.html]
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import viz  # noqa: E402


def guides(md: str):
    out = []
    for m in re.finditer(r"## \d\. ([^\n(]+)\(`(\w+)`\)(.*?)(?=\n## |\Z)", md, re.S):
        name, sid, body = m.group(1).strip(), m.group(2), m.group(3)
        tok = re.search(r"/\* tokens: " + sid + r" \*/\n(.*?)\n```", body, re.S)
        font = re.search(r"Google Fonts: `([^`]+)`", body)
        thesis = re.search(r"\*\*Thesis\*\*: ([^.]+\.)", body)
        sig = re.search(r"/\* signature: " + sid + r" \*/\n(.*?)\n```", body, re.S)
        if tok and font:
            out.append({"id": sid, "name": name, "tokens": tok.group(1), "font": font.group(1),
                        "sig": sig.group(1) if sig else "",
                        "thesis": thesis.group(1).replace("\n", " ") if thesis else ""})
    return out


def prefix_css(css: str, sid: str) -> str:
    """Scope every selector of a signature block to :root[data-style=sid]."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            out.append(css[i:])
            break
        head = css[i:j].strip()
        depth, k = 1, j + 1
        while k < n and depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        if head.startswith("@keyframes"):
            out.append(f"{head}{{{body}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{prefix_css(body, sid)}}}")
        else:
            sels = []
            for sel in head.split(","):
                sel = sel.strip()
                if sel.startswith("html"):
                    sels.append(f'html[data-style="{sid}"]' + sel[4:])
                elif sel.startswith(":root"):
                    sels.append(f':root[data-style="{sid}"]' + sel[5:])
                else:
                    sels.append(f':root[data-style="{sid}"] {sel}')
            out.append(",".join(sels) + "{" + body + "}")
        i = k
    return "\n".join(out)


def scope(tokens: str, sid: str) -> str:
    t = tokens.replace(':root:not([data-theme="light"])', f':root[data-style="{sid}"]:not([data-theme="light"])')
    t = t.replace(':root[data-theme="dark"]', f':root[data-style="{sid}"][data-theme="dark"]')
    t = re.sub(r":root\{", f':root[data-style="{sid}"]{{', t)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "assets", "visuals.html"))
    a = ap.parse_args()
    tpl = open(os.path.join(ROOT, "assets", "template.html"), encoding="utf-8").read()
    md = open(os.path.join(ROOT, "references", "style-guides.md"), encoding="utf-8").read()
    examples = json.load(open(os.path.join(ROOT, "assets", "viz-examples.json"), encoding="utf-8"))
    gs = guides(md)

    style = re.search(r"<style>(.*?)</style>", tpl, re.S).group(1)
    style = re.split(r"/\* =+\n   9\. SIGNATURE", style)[0]
    script = re.findall(r"<script>(.*?)</script>", tpl, re.S)[-1]
    scoped = "\n".join(scope(g["tokens"], g["id"]) + "\n" + prefix_css(g["sig"], g["id"]) for g in gs)
    fonts = "\n".join(f'<link rel="stylesheet" href="{html.escape(g["font"])}">' for g in gs)

    groups: dict[str, list] = {}
    for ex in examples:
        groups.setdefault(ex.get("group", "Other"), []).append(ex)

    nav, sections = [], []
    for gi, (gname, items) in enumerate(groups.items()):
        gid = re.sub(r"[^a-z]+", "-", gname.lower()).strip("-")
        nav.append(f'<li><a href="#{gid}">{html.escape(gname)}</a></li>')
        cards = []
        for ex in items:
            spec = {k: v for k, v in ex.items() if k not in ("group", "bestFor")}
            fig = viz.render(spec)
            pretty = html.escape(json.dumps(spec, indent=2, ensure_ascii=False))
            cards.append(
                f'<article class="vcard" id="{ex["id"]}">'
                f'<header class="vhead"><span class="vtype">{html.escape(ex["type"])}</span>'
                f'<h3>{html.escape(ex["title"])}</h3><p class="vbest">{html.escape(ex.get("bestFor", ""))}</p></header>'
                f'{fig}'
                f'<details class="fold vspec"><summary><span>JSON spec for scripts/viz.py</span></summary><div class="fold-body">'
                f'<div class="code"><div class="code-head"><span>{ex["id"]}.json</span><button class="copy" type="button">Copy</button></div>'
                f'<pre><code>{pretty}</code></pre></div></div></details></article>')
        sections.append(f'<section class="sec" id="{gid}" data-reveal><header class="sec-head"><span class="sec-num">{gi + 1:02d}</span>'
                        f'<h2>{html.escape(gname)}</h2></header><div class="vgrid">{"".join(cards)}</div></section>')

    buttons = "".join(
        f'<button type="button" role="radio" aria-checked="{"true" if i == 0 else "false"}" data-set-style="{g["id"]}" '
        f'title="{html.escape(g["thesis"])}">{html.escape(g["name"])}</button>' for i, g in enumerate(gs))

    page = f'''<!doctype html>
<html lang="en" data-style="{gs[0]["id"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Visual Library</title>
<meta name="description" content="Every flowchart, diagram and chart awesome-docs can generate, in every style guide.">
<meta name="style-guide" content="all">
<script>document.documentElement.classList.add('js');try{{var t=localStorage.getItem('doc-theme');if(t)document.documentElement.setAttribute('data-theme',t);var s=localStorage.getItem('viz-style');if(s)document.documentElement.setAttribute('data-style',s)}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<style>{style}
/* style-scoped tokens */
{scoped}
/* gallery */
body{{transition:background-color .4s var(--ease),color .4s var(--ease)}}
.switch{{display:flex;flex-wrap:wrap;gap:.25rem;padding:.25rem;border:1px solid var(--line);border-radius:999px;background:var(--surface)}}
.switch button{{appearance:none;border:0;background:none;color:var(--muted);font:inherit;font-size:.8rem;font-weight:600;padding:.4rem .85rem;border-radius:999px;cursor:pointer;transition:background .2s var(--ease),color .2s var(--ease)}}
.switch button:hover{{color:var(--ink)}}
.switch button[aria-checked="true"]{{background:var(--ink);color:var(--bg)}}
.topbar .wrap{{height:auto;min-height:3.5rem;padding-block:.5rem;flex-wrap:wrap}}
.topbar .doc-title{{opacity:1;transform:none;flex:0 1 auto;margin-right:auto}}
@media (max-width:760px){{.switch{{flex-wrap:nowrap;overflow-x:auto;max-width:calc(100vw - 6rem);order:3;scrollbar-width:none}}.switch button{{white-space:nowrap}}}}
.vgrid{{display:grid;gap:var(--space-7)}}
.vcard{{min-width:0}}
.vhead{{margin-bottom:var(--space-4);display:grid;gap:.35rem}}
.vtype{{font-family:var(--font-mono);font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:var(--accent)}}
.vhead h3{{font-size:var(--step-2)}}
.vbest{{color:var(--muted);font-size:var(--step--1);margin:0}}
.vspec{{margin-top:var(--space-3);max-width:none}}
.vspec pre{{max-height:340px}}
.style-note{{color:var(--muted);font-size:var(--step--1);margin-top:var(--space-4);min-height:1.5em}}
</style>
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
<header class="topbar"><div class="wrap">
  <span class="doc-title">Visual library</span>
  <div class="switch" role="radiogroup" aria-label="Style guide">{buttons}</div>
  <button class="theme-toggle" type="button" aria-label="Switch colour theme"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/></svg></button>
</div></header>
<main id="content">
  <section class="hero" id="top"><div class="wrap">
    <p class="eyebrow"><b>awesome-docs</b><span>{len(examples)} visuals</span><span>{len(gs)} style guides</span></p>
    <h1 class="display" data-split>Every diagram and chart, <em>in every style</em>.</h1>
    <p class="standfirst">Flowcharts, swimlanes, architecture, sequence, routes, roadmaps and ten chart types, generated from a short JSON spec by <code>scripts/viz.py</code>. Switch the style guide and theme above; every figure follows. All data is example data.</p>
    <p class="style-note" aria-live="polite"></p>
  </div></section>
  <div class="wrap layout">
    <nav class="toc" aria-label="Contents"><p>Contents</p><ol>{"".join(nav)}</ol></nav>
    <article class="doc">{"".join(sections)}</article>
  </div>
</main>
<footer class="foot"><div class="wrap"><p>Generated by <code>scripts/gallery.py</code>. Rebuild after changing a style guide or viz.py.</p><div><strong>Sources</strong><ul><li>Example data only.</li></ul></div></div></footer>
<script>{script}</script>
<script>
(()=>{{
  const root=document.documentElement,btns=[...document.querySelectorAll('[data-set-style]')],note=document.querySelector('.style-note');
  const set=id=>{{root.setAttribute('data-style',id);btns.forEach(b=>b.setAttribute('aria-checked',b.dataset.setStyle===id));
    const b=btns.find(b=>b.dataset.setStyle===id);if(note&&b)note.textContent=b.textContent+': '+b.title;try{{localStorage.setItem('viz-style',id)}}catch(e){{}}}};
  btns.forEach(b=>b.addEventListener('click',()=>set(b.dataset.setStyle)));
  set(root.getAttribute('data-style')||btns[0].dataset.setStyle);
}})();
</script>
</body>
</html>
'''
    open(a.out, "w", encoding="utf-8").write(page)
    print(f"wrote {a.out} ({len(page) // 1024} KB, {len(examples)} visuals, {len(gs)} styles)")


if __name__ == "__main__":
    main()
