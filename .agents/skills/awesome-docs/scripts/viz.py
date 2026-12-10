#!/usr/bin/env python3
"""viz.py: turn a small JSON spec into a themed inline-SVG <figure>.

Every figure is styled only through the template's tokens (the VIZ CSS
block), so it follows the chosen style guide in light, dark and print.

Usage:
    python3 viz.py spec.json            # print the HTML fragment(s)
    python3 viz.py spec.json -o out.html
    python3 viz.py --css                # print the VIZ CSS block
    python3 viz.py --types              # list supported types

A spec file holds one spec object or a list of them. Common keys:
    type, title (required), desc (screen-reader sentence),
    caption ("**Takeaway.** detail"), source, id, compact (bool)

Types
  Diagrams: flowchart, swimlane, sequence, architecture (= flowchart with
            groups), tree, gantt, route, arcs
  Charts:   line, bar, hbar, stacked, waterfall, funnel, rings, heatmap,
            quadrant, scorecard
See references/visuals.md for every type's keys, and assets/viz-examples.json
for a working spec of each.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys

_counter = [0]


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def tw(text: str, size: float = 13, mono: bool = False) -> float:
    """Rough text width in px."""
    return len(str(text)) * size * (0.62 if mono else 0.56)


def uid(spec) -> str:
    if spec.get("id"):
        return re.sub(r"[^a-zA-Z0-9_-]", "-", spec["id"])
    _counter[0] += 1
    base = re.sub(r"[^a-z0-9]+", "-", spec.get("title", "viz").lower()).strip("-")[:24] or "viz"
    return f"v{_counter[0]}-{base}"


def fmt(v, f: dict | None = None) -> str:
    f = f or {}
    if v is None:
        return "–"
    d = f.get("decimals")
    if d is None:
        d = 0 if float(v).is_integer() else 1
    s = f"{abs(v):,.{d}f}"
    sign = "−" if v < 0 else ("+" if f.get("signed") and v > 0 else "")
    return f"{sign}{f.get('prefix', '')}{s}{f.get('suffix', '')}"


def nice_ticks(lo: float, hi: float, n: int = 5):
    if hi == lo:
        hi = lo + 1
    span = hi - lo
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = mag
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if span / step <= n:
            break
    start = math.floor(lo / step) * step
    end = math.ceil(hi / step) * step
    ticks, v = [], start
    while v <= end + step / 1000:
        ticks.append(round(v, 10))
        v += step
    return ticks


def text_lines(x, y, label, cls="", size=13, anchor="middle", lh=None):
    lines = str(label).split("\n")
    lh = lh or size * 1.25
    y0 = y - (len(lines) - 1) * lh / 2
    out = [f'<text x="{x:.1f}" y="{y0:.1f}" text-anchor="{anchor}" dominant-baseline="middle"'
           + (f' class="{cls}"' if cls else "") + ">"]
    for i, ln in enumerate(lines):
        if i == 0:
            out.append(f"<tspan>{esc(ln)}</tspan>")
        else:
            out.append(f'<tspan x="{x:.1f}" dy="{lh:.1f}">{esc(ln)}</tspan>')
    out.append("</text>")
    return "".join(out)


def caption_html(spec) -> str:
    cap = spec.get("caption", "")
    src = spec.get("source", "")
    if not cap and not src:
        return ""
    cap_h = esc(cap)
    cap_h = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", cap_h)
    s = f"<figcaption>{cap_h}"
    if src:
        s += f'<span class="source">{esc(spec.get("sourceLabel", "Source"))}: {esc(src)}</span>'
    return s + "</figcaption>"


def figure(spec, inner: str, W: float, H: float, kind: str, extra_cls: str = "") -> str:
    fid = spec["_id"]
    title = esc(spec.get("title", kind))
    desc = esc(spec.get("desc", spec.get("title", "")))
    compact = " compact" if spec.get("compact") else ""
    wide = " wide" if spec.get("wide") else ""
    return (f'<figure class="figure viz-fig{compact}{wide} {extra_cls}" data-reveal>'
            f'<svg class="viz viz-{kind}" viewBox="0 0 {W:.0f} {H:.0f}" role="img" '
            f'aria-labelledby="{fid}-t {fid}-d" style="--vw:{W:.0f}px">'
            f'<title id="{fid}-t">{title}</title><desc id="{fid}-d">{desc}</desc>'
            f"{inner}</svg>{caption_html(spec)}</figure>")


def markers(fid: str) -> str:
    m = ('<marker id="{id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path class="arrow{cls}" d="M0 0L10 5L0 10z"/></marker>')
    return "<defs>" + m.format(id=f"{fid}-a", cls="") + m.format(id=f"{fid}-on", cls=" on") \
        + m.format(id=f"{fid}-mu", cls=" mu") + "</defs>"


def rounded_path(pts, r=10) -> str:
    """Orthogonal polyline with rounded corners."""
    if len(pts) < 3:
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1 = math.hypot(x1 - x0, y1 - y0)
        l2 = math.hypot(x2 - x1, y2 - y1)
        rr = min(r, l1 / 2, l2 / 2)
        if rr < 0.5:
            d.append(f"L{x1:.1f} {y1:.1f}")
            continue
        ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
        bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
        d.append(f"L{ax:.1f} {ay:.1f} Q{x1:.1f} {y1:.1f} {bx:.1f} {by:.1f}")
    d.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return " ".join(d)


def pill_label(x, y, text, cls="edge-label"):
    w = tw(text, 10.5, mono=True) + 12
    return (f'<g class="{cls}"><rect x="{x - w / 2:.1f}" y="{y - 9:.1f}" width="{w:.1f}" height="18" rx="9"/>'
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central">{esc(text)}</text></g>')


# ---------------------------------------------------------------- diagrams

SHAPES = {
    "process": (136, 54), "decision": (156, 86), "terminal": (130, 46), "state": (140, 50),
    "data": (130, 66), "io": (150, 56), "ext": (150, 56), "start": (20, 20), "end": (24, 24),
    "actor": (130, 56), "note": (160, 56),
}


class Node:
    def __init__(self, d, cx, cy):
        self.d = d
        self.id = d["id"]
        self.shape = d.get("shape", "process")
        w, h = SHAPES.get(self.shape, SHAPES["process"])
        label = str(d.get("label", d["id"]))
        longest = max(len(x) for x in label.split("\n"))
        if self.shape not in ("start", "end", "decision"):
            w = max(w, longest * 7.6 + 32, tw(d.get("sub", ""), 10.5, True) + 28)
        if self.shape == "decision":
            w = max(w, longest * 7.6 + 70)
        lines = len(label.split("\n")) + (1 if d.get("sub") else 0)
        if self.shape not in ("start", "end"):
            h = max(h, 24 + lines * 17)
        self.w, self.h = d.get("w", w), d.get("h", h)
        self.cx, self.cy = cx, cy

    def anchor(self, side):
        return {
            "top": (self.cx, self.cy - self.h / 2), "bottom": (self.cx, self.cy + self.h / 2),
            "left": (self.cx - self.w / 2, self.cy), "right": (self.cx + self.w / 2, self.cy),
        }[side]

    def svg(self, i):
        d, x, y, w, h = self.d, self.cx - self.w / 2, self.cy - self.h / 2, self.w, self.h
        cls = "node " + self.shape + (" key" if d.get("key") else "") + (" muted" if d.get("muted") else "")
        s = self.shape
        if s == "decision":
            shape = (f'<polygon points="{self.cx:.1f},{y:.1f} {x + w:.1f},{self.cy:.1f} '
                     f'{self.cx:.1f},{y + h:.1f} {x:.1f},{self.cy:.1f}"/>')
        elif s == "terminal":
            shape = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}"/>'
        elif s == "state":
            shape = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18"/>'
        elif s == "data":
            e = 9
            shape = (f'<path d="M{x:.1f} {y + e:.1f} A{w / 2:.1f} {e} 0 0 1 {x + w:.1f} {y + e:.1f} V{y + h - e:.1f} '
                     f'A{w / 2:.1f} {e} 0 0 1 {x:.1f} {y + h - e:.1f} Z"/>'
                     f'<path class="lid" d="M{x:.1f} {y + e:.1f} A{w / 2:.1f} {e} 0 0 0 {x + w:.1f} {y + e:.1f}"/>')
        elif s == "io":
            k = 14
            shape = (f'<polygon points="{x + k:.1f},{y:.1f} {x + w:.1f},{y:.1f} {x + w - k:.1f},{y + h:.1f} '
                     f'{x:.1f},{y + h:.1f}"/>')
        elif s == "start":
            return f'<g class="{cls} pop" style="--i:{i}"><circle cx="{self.cx:.1f}" cy="{self.cy:.1f}" r="10"/></g>'
        elif s == "end":
            return (f'<g class="{cls} pop" style="--i:{i}"><circle class="ring-o" cx="{self.cx:.1f}" cy="{self.cy:.1f}" r="12"/>'
                    f'<circle cx="{self.cx:.1f}" cy="{self.cy:.1f}" r="7"/></g>')
        else:
            shape = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8"/>'
        label = str(d.get("label", d["id"]))
        sub = d.get("sub")
        ty = self.cy - (8 if sub else 0)
        t = text_lines(self.cx, ty, label, "", 13, lh=16)
        if sub:
            n = len(label.split("\n"))
            t += (f'<text class="sub" x="{self.cx:.1f}" y="{ty + 8 * n + 10:.1f}" text-anchor="middle" '
                  f'dominant-baseline="middle">{esc(sub)}</text>')
        return f'<g class="{cls} pop" style="--i:{i}">{shape}{t}</g>'


def route_edge(a: Node, b: Node, e: dict, gutter=26):
    fs, ts = e.get("fromSide"), e.get("toSide")
    dr = b.d.get("_row", 0) - a.d.get("_row", 0)
    dc = b.d.get("_col", 0) - a.d.get("_col", 0)
    if not fs or not ts:
        if dr == 0:
            fs, ts = ("right", "left") if dc > 0 else ("left", "right")
        elif dc == 0:
            if dr > 0:
                fs, ts = "bottom", "top"
            else:
                fs, ts = "left", "left"
        elif dr > 0:
            if a.shape == "decision":
                fs, ts = ("right" if dc > 0 else "left"), "top"
            else:
                fs, ts = "bottom", ("left" if dc > 0 else "right")
        else:
            fs, ts = ("right" if dc > 0 else "left"), "bottom"
    s, t = a.anchor(fs), b.anchor(ts)
    hs, ht = fs in ("left", "right"), ts in ("left", "right")
    if hs and not ht:
        pts = [s, (t[0], s[1]), t]
    elif not hs and ht:
        pts = [s, (s[0], t[1]), t]
    elif hs and ht:
        if fs == ts:
            x = (min(s[0], t[0]) - gutter) if fs == "left" else (max(s[0], t[0]) + gutter)
            pts = [s, (x, s[1]), (x, t[1]), t]
        else:
            mx = (s[0] + t[0]) / 2
            pts = [s, (mx, s[1]), (mx, t[1]), t] if abs(s[1] - t[1]) > 0.5 else [s, t]
    else:
        if fs == ts:
            y = (min(s[1], t[1]) - gutter) if fs == "top" else (max(s[1], t[1]) + gutter)
            pts = [s, (s[0], y), (t[0], y), t]
        else:
            my = (s[1] + t[1]) / 2
            pts = [s, (s[0], my), (t[0], my), t] if abs(s[0] - t[0]) > 0.5 else [s, t]
    return pts


def label_pos(pts):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    first = segs[0]
    L = math.hypot(first[1][0] - first[0][0], first[1][1] - first[0][1])
    seg = first if L >= 44 else max(segs, key=lambda sg: math.hypot(sg[1][0] - sg[0][0], sg[1][1] - sg[0][1]))
    return (seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2


def r_flowchart(spec, lanes=None):
    fid = spec["_id"]
    cw, ch = spec.get("cell", [184, 106])
    pad = spec.get("pad", 36)
    lane_w = spec.get("laneWidth", 108) if lanes else 0
    nodes_d = spec["nodes"]
    for n in nodes_d:
        if lanes:
            n["_row"] = lanes.index(n["lane"]) if isinstance(n.get("lane"), str) else n.get("lane", 0)
        else:
            n["_row"] = n.get("row", 0)
        n["_col"] = n.get("col", 0)
    rows = max(n["_row"] for n in nodes_d) + 1
    cols = max(n["_col"] for n in nodes_d) + 1
    if lanes:
        rows = max(rows, len(lanes))
    groups = spec.get("groups", [])
    gpad_top = 30 if groups else 0
    nodes = {}
    for n in nodes_d:
        cx = pad + lane_w + n["_col"] * cw + cw / 2 + n.get("dx", 0)
        cy = pad + gpad_top + n["_row"] * ch + ch / 2 + n.get("dy", 0)
        nodes[n["id"]] = Node(n, cx, cy)
    W = pad * 2 + lane_w + cols * cw
    H = pad * 2 + gpad_top + rows * ch
    out = [markers(fid)]
    if lanes:
        for i, ln in enumerate(lanes):
            y = pad + gpad_top + i * ch
            out.append(f'<rect class="lane{" alt" if i % 2 else ""}" x="{pad / 2:.0f}" y="{y:.1f}" '
                       f'width="{W - pad:.0f}" height="{ch}" rx="6"/>')
            out.append(text_lines(pad / 2 + 16, y + ch / 2, ln, "lane-label", 11, anchor="start", lh=14))
    for g in groups:
        mem = [nodes[i] for i in g["nodes"] if i in nodes]
        if not mem:
            continue
        gp = g.get("pad", 22)
        x0 = min(n.cx - n.w / 2 for n in mem) - gp
        x1 = max(n.cx + n.w / 2 for n in mem) + gp
        y0 = min(n.cy - n.h / 2 for n in mem) - gp - 22
        y1 = max(n.cy + n.h / 2 for n in mem) + gp
        kind = g.get("kind", "group")
        out.append(f'<g class="{kind}"><rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="12"/>'
                   f'<text x="{x0 + 14:.1f}" y="{y0 + 18:.1f}">{esc(g.get("label", ""))}</text></g>')
    labels = []
    out.append('<g class="edges pop" style="--i:%d">' % (len(nodes) + 1))
    for e in spec.get("edges", []):
        a, b = nodes[e["from"]], nodes[e["to"]]
        pts = route_edge(a, b, e)
        cls = "edge" + (" active" if e.get("active") else "") + (" dashed" if e.get("dashed") else "") \
            + (" muted" if e.get("muted") else "")
        mk = "on" if e.get("active") else ("mu" if e.get("muted") else "a")
        both = ' marker-start="url(#%s-%s)"' % (fid, mk) if e.get("both") else ""
        out.append(f'<path class="{cls}" d="{rounded_path(pts)}" marker-end="url(#{fid}-{mk})"{both}/>')
        if e.get("label"):
            lx, ly = label_pos(pts)
            labels.append(pill_label(lx, ly, e["label"]))
    out.append("</g>")
    for i, n in enumerate(nodes.values()):
        out.append(n.svg(i))
    out.append('<g class="pop" style="--i:%d">%s</g>' % (len(nodes) + 2, "".join(labels)))
    return figure(spec, "".join(out), W, H, "flow")


def r_swimlane(spec):
    return r_flowchart(spec, lanes=spec["lanes"])


def r_sequence(spec):
    fid = spec["_id"]
    actors = spec["actors"]
    msgs = spec["messages"]
    cw = spec.get("colWidth", 190)
    pad = 30
    W = pad * 2 + len(actors) * cw
    top = pad
    box_h = 52
    y0 = top + box_h + 34
    step = spec.get("step", 46)
    H = y0 + len(msgs) * step + 30
    xs = {a["id"]: pad + i * cw + cw / 2 for i, a in enumerate(actors)}
    out = [markers(fid)]
    for a in actors:
        x = xs[a["id"]]
        out.append(f'<line class="lifeline" x1="{x:.1f}" x2="{x:.1f}" y1="{top + box_h:.1f}" y2="{H - 14:.1f}"/>')
    for i, a in enumerate(actors):
        x = xs[a["id"]]
        w = min(cw - 24, max(110, tw(a.get("label", a["id"]), 13) + 30))
        cls = "node actor" + (" key" if a.get("key") else "")
        t = text_lines(x, top + box_h / 2 - (7 if a.get("sub") else 0), a.get("label", a["id"]))
        if a.get("sub"):
            t += f'<text class="sub" x="{x:.1f}" y="{top + box_h / 2 + 11:.1f}" text-anchor="middle" dominant-baseline="middle">{esc(a["sub"])}</text>'
        out.append(f'<g class="{cls} pop" style="--i:{i}"><rect x="{x - w / 2:.1f}" y="{top}" width="{w:.1f}" height="{box_h}" rx="8"/>{t}</g>')
    n0 = len(actors)
    num = 0
    for i, m in enumerate(msgs):
        y = y0 + i * step
        kind = m.get("kind", "sync")
        label = m.get("label", "")
        if spec.get("numbered") and kind != "note":
            num += 1
            label = f"{num}. {label}"
        g = [f'<g class="msg-g pop" style="--i:{n0 + i}">']
        if kind == "note":
            over = m.get("over", [actors[0]["id"]])
            xa, xb = min(xs[o] for o in over), max(xs[o] for o in over)
            w = max(xb - xa + 120, tw(label, 11.5) + 28)
            cx = (xa + xb) / 2
            g.append(f'<g class="note"><rect x="{cx - w / 2:.1f}" y="{y - 15:.1f}" width="{w:.1f}" height="30" rx="6"/>'
                     f'<text x="{cx:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central">{esc(label)}</text></g>')
        elif m["from"] == m["to"]:
            x = xs[m["from"]]
            cls = "msg" + (" key" if m.get("key") else "")
            g.append(f'<path class="{cls}" d="M{x:.1f} {y - 10:.1f} H{x + 34:.1f} V{y + 12:.1f} H{x + 3:.1f}" '
                     f'marker-end="url(#{fid}-{"on" if m.get("key") else "a"})"/>')
            g.append(f'<text class="msg-label" x="{x + 42:.1f}" y="{y + 1:.1f}" dominant-baseline="middle">{esc(label)}</text>')
        else:
            xa, xb = xs[m["from"]], xs[m["to"]]
            dirn = 1 if xb > xa else -1
            cls = "msg" + (" return" if kind == "return" else "") + (" key" if m.get("key") else "") \
                + (" async" if kind == "async" else "")
            mk = "on" if m.get("key") else ("mu" if kind == "return" else "a")
            g.append(f'<path class="{cls}" d="M{xa + 4 * dirn:.1f} {y:.1f} H{xb - 4 * dirn:.1f}" marker-end="url(#{fid}-{mk})"/>')
            g.append(f'<text class="msg-label" x="{(xa + xb) / 2:.1f}" y="{y - 9:.1f}" text-anchor="middle">{esc(label)}</text>')
        g.append("</g>")
        out.append("".join(g))
    return figure(spec, "".join(out), W, H, "seq")


def r_tree(spec):
    fid = spec["_id"]
    colw = spec.get("colWidth", 210)
    rowh = spec.get("rowHeight", 42)
    pad = 24
    leaves = []

    def walk(n, depth):
        n["_d"] = depth
        kids = n.get("children", [])
        for k in kids:
            walk(k, depth + 1)
        if not kids:
            n["_y"] = len(leaves) * rowh
            leaves.append(n)
        else:
            n["_y"] = (kids[0]["_y"] + kids[-1]["_y"]) / 2

    root = spec["root"]
    walk(root, 0)
    maxd = [0]
    allnodes = []

    def collect(n):
        allnodes.append(n)
        maxd[0] = max(maxd[0], n["_d"])
        for k in n.get("children", []):
            collect(k)

    collect(root)
    W = pad * 2 + (maxd[0] + 1) * colw
    H = pad * 2 + len(leaves) * rowh
    out = [f'<g class="pop" style="--i:{len(allnodes)}">']

    def box(n):
        x = pad + n["_d"] * colw
        y = pad + n["_y"] + rowh / 2
        w = min(colw - 34, tw(n["label"], 12.5) + 26)
        return x, y, w

    for n in allnodes:
        x, y, w = box(n)
        for k in n.get("children", []):
            kx, ky, _ = box(k)
            mx = (x + w + kx) / 2
            out.append(f'<path class="link" d="M{x + w:.1f} {y:.1f} C{mx:.1f} {y:.1f} {mx:.1f} {ky:.1f} {kx:.1f} {ky:.1f}"/>')
    out.append("</g>")
    for i, n in enumerate(allnodes):
        x, y, w = box(n)
        cls = "node" + (" key" if n.get("key") or n is root else "") + (" muted" if n.get("muted") else "")
        out.append(f'<g class="{cls} pop" style="--i:{i}"><rect x="{x:.1f}" y="{y - 15:.1f}" width="{w:.1f}" height="30" rx="15"/>'
                   f'<text x="{x + w / 2:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" style="font-size:12.5px">{esc(n["label"])}</text></g>')
    return figure(spec, "".join(out), W, H, "tree")


def r_gantt(spec):
    fid = spec["_id"]
    scale = spec["scale"]
    tasks = spec["tasks"]
    ml, mr, mt = spec.get("labelWidth", 200), 24, 44
    rowh = 34
    W = spec.get("width", 860)
    pw = W - ml - mr
    cwid = pw / len(scale)
    H = mt + len(tasks) * rowh + 26
    out = []
    for i, s in enumerate(scale):
        x = ml + i * cwid
        out.append(f'<line class="gridline" x1="{x:.1f}" x2="{x:.1f}" y1="{mt - 10}" y2="{H - 14}"/>')
        out.append(f'<text class="t-mono" x="{x + cwid / 2:.1f}" y="{mt - 20}" text-anchor="middle">{esc(s)}</text>')
    out.append(f'<line class="gridline" x1="{ml + pw:.1f}" x2="{ml + pw:.1f}" y1="{mt - 10}" y2="{H - 14}"/>')
    for i, t in enumerate(tasks):
        y = mt + i * rowh + rowh / 2
        if t.get("group"):
            out.append(f'<text class="t-group" x="0" y="{y:.1f}" dominant-baseline="middle">{esc(t["group"])}</text>')
            continue
        out.append(f'<text class="t-label" x="{ml - 14}" y="{y:.1f}" text-anchor="end" dominant-baseline="middle">{esc(t["label"])}</text>')
        if "at" in t:
            x = ml + t["at"] * cwid
            out.append(f'<g class="pop" style="--i:{i}"><path class="milestone" d="M{x:.1f} {y - 9:.1f} L{x + 9:.1f} {y:.1f} L{x:.1f} {y + 9:.1f} L{x - 9:.1f} {y:.1f}Z"/>'
                       + (f'<text class="t-label" x="{x + 14:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(t["note"])}</text>' if t.get("note") else "") + "</g>")
            continue
        x0 = ml + t["start"] * cwid
        x1 = ml + t["end"] * cwid
        st = t.get("status", "next")
        out.append(f'<rect class="task {st} grow-x" style="--i:{i}" x="{x0 + 2:.1f}" y="{y - 10:.1f}" width="{max(4, x1 - x0 - 4):.1f}" height="20" rx="5"/>')
        if t.get("note"):
            out.append(f'<text class="t-label" x="{x1 + 8:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(t["note"])}</text>')
    if "today" in spec:
        x = ml + spec["today"] * cwid
        out.append(f'<line class="today" x1="{x:.1f}" x2="{x:.1f}" y1="{mt - 8}" y2="{H - 14}"/>'
                   f'<text class="today-label" x="{x + 6:.1f}" y="{H - 16}">Today</text>')
    return figure(spec, "".join(out), W, H, "gantt")


def r_route(spec):
    """Numbered waypoints along a dotted, gently waving route (playbooks, roadmaps, journeys)."""
    fid = spec["_id"]
    stops = spec["stops"]
    W = spec.get("width", 860)
    n = len(stops)
    padx = 70
    amp = spec.get("amplitude", 26)
    extra = 16 * (max(len(s["label"].split("\n")) for s in stops) - 1)
    H = 150 + amp * 2 + (30 if any(s.get("sub") for s in stops) else 0) + extra
    base = 60 + amp

    def ypos(i):
        return base + amp * math.sin((i / max(1, n - 1)) * math.pi * 1.6 + 0.6) * (-1)

    pts = [(padx + i * (W - 2 * padx) / max(1, n - 1), ypos(i)) for i in range(n)]
    ext = [(pts[0][0] - 50, pts[0][1] + 8)] + pts + [(pts[-1][0] + 50, pts[-1][1] - 8)]
    d = f"M{ext[0][0]:.1f} {ext[0][1]:.1f}"
    for i in range(1, len(ext)):
        (x0, y0), (x1, y1) = ext[i - 1], ext[i]
        mx = (x0 + x1) / 2
        d += f" C{mx:.1f} {y0:.1f} {mx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
    done_upto = max([i for i, s in enumerate(stops) if s.get("status") == "done"], default=-1)
    out = [f'<path class="route" d="{d}"/>']
    if done_upto >= 0:
        sub_ext = ext[: done_upto + 2]
        dd = f"M{sub_ext[0][0]:.1f} {sub_ext[0][1]:.1f}"
        for i in range(1, len(sub_ext)):
            (x0, y0), (x1, y1) = sub_ext[i - 1], sub_ext[i]
            mx = (x0 + x1) / 2
            dd += f" C{mx:.1f} {y0:.1f} {mx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
        out.append(f'<path class="route done draw" pathLength="1" d="{dd}"/>')
    if spec.get("traveller", True):
        out.append(f'<circle class="traveller" r="5" style="offset-path:path(\'{d}\')"/>')
    for i, (s, (x, y)) in enumerate(zip(stops, pts)):
        st = s.get("status", "next")
        lines = s["label"].split("\n")
        out.append(f'<g class="stop {st} pop" style="--i:{i}"><circle cx="{x:.1f}" cy="{y:.1f}" r="13"/>'
                   f'<text class="stop-n" x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central">{i + 1}</text>'
                   + "".join(f'<text class="stop-label" x="{x:.1f}" y="{y + 36 + 16 * k:.1f}" text-anchor="middle">{esc(line)}</text>'
                             for k, line in enumerate(lines))
                   + (f'<text class="stop-sub" x="{x:.1f}" y="{y + 54 + 16 * (len(lines) - 1):.1f}" text-anchor="middle">{esc(s["sub"])}</text>' if s.get("sub") else "")
                   + "</g>")
    return figure(spec, "".join(out), W, H, "route")


def r_arcs(spec):
    """Nodes in a row, optionally inside labelled panels, with dotted arcs carrying messages."""
    fid = spec["_id"]
    nodes = spec["nodes"]
    W = spec.get("width", 860)
    n = len(nodes)
    pad = 60
    panels = spec.get("panels", [])
    H = 250 if panels else 220
    base = H - 70
    xs = {nd["id"]: pad + (i + 0.5) * (W - 2 * pad) / n for i, nd in enumerate(nodes)}
    out = []
    for p in panels:
        mem = [xs[i] for i in p["nodes"]]
        x0, x1 = min(mem) - (W - 2 * pad) / n / 2 + 8, max(mem) + (W - 2 * pad) / n / 2 - 8
        out.append(f'<g class="panel"><rect x="{x0:.1f}" y="14" width="{x1 - x0:.1f}" height="{H - 28}" rx="14"/>'
                   f'<text x="{x0 + 16:.1f}" y="38">{esc(p["label"])}</text></g>')
    out.append(f'<path class="sea" d="M10 {base + 34} ' + " ".join(
        f"Q{20 + k * 60 + 15:.0f} {base + 30 if k % 2 else base + 38} {20 + k * 60 + 30:.0f} {base + 34}" for k in range(int(W / 60) + 1)) + '"/>')
    for i, a in enumerate(spec.get("arcs", [])):
        xa, xb = xs[a["from"]], xs[a["to"]]
        h = a.get("height", min(120, 40 + abs(xb - xa) * 0.28))
        d = f"M{xa:.1f} {base - 26:.1f} Q{(xa + xb) / 2:.1f} {base - 26 - h * 2:.1f} {xb:.1f} {base - 26:.1f}"
        cls = "arc" + (" key" if a.get("key") else "")
        out.append(f'<path class="{cls}" d="{d}"/>')
        if a.get("label"):
            out.append(pill_label((xa + xb) / 2, base - 26 - h, a["label"]))
        out.append(f'<circle class="traveller{" key" if a.get("key") else ""}" r="4.5" style="offset-path:path(\'{d}\');animation-delay:{i * 0.7:.1f}s"/>')
    for i, nd in enumerate(nodes):
        x = xs[nd["id"]]
        cls = "node" + (" key" if nd.get("key") else "")
        w = max(96, tw(nd["label"], 13) + 28)
        out.append(f'<g class="{cls} pop" style="--i:{i}"><rect x="{x - w / 2:.1f}" y="{base - 26:.1f}" width="{w:.1f}" height="44" rx="22"/>'
                   f'<text x="{x:.1f}" y="{base - 4:.1f}" text-anchor="middle" dominant-baseline="central">{esc(nd["label"])}</text>'
                   + (f'<text class="sub" x="{x:.1f}" y="{base + 32:.1f}" text-anchor="middle">{esc(nd["sub"])}</text>' if nd.get("sub") else "")
                   + "</g>")
    return figure(spec, "".join(out), W, H, "arcs")


# ------------------------------------------------------------------ charts

def frame(W, H, ml, mr, mt, mb):
    return ml, mt, W - ml - mr, H - mt - mb


def y_axis(ticks, ymap, ml, pw, f, out):
    for t in ticks:
        y = ymap(t)
        out.append(f'<line class="gridline" x1="{ml}" x2="{ml + pw:.1f}" y1="{y:.1f}" y2="{y:.1f}"/>')
        out.append(f'<text class="t-label" x="{ml - 8}" y="{y:.1f}" text-anchor="end" dominant-baseline="middle">{esc(fmt(t, f))}</text>')


def r_line(spec):
    xs_l = spec["x"]
    series = spec["series"]
    f = spec.get("format", {})
    W, H = spec.get("width", 760), spec.get("height", 340)
    ml, mt, pw, ph = frame(W, H, 52, 130, 34, 34)
    allv = [v for s in series for v in s["values"] if v is not None]
    if spec.get("target"):
        allv.append(spec["target"]["value"])
    lo = spec.get("yMin", min(0, min(allv)))
    hi = spec.get("yMax", max(allv))
    ticks = nice_ticks(lo, hi, 5)
    lo, hi = ticks[0], ticks[-1]
    ymap = lambda v: mt + ph - (v - lo) / (hi - lo) * ph
    n = len(xs_l)
    xmap = lambda i: ml + (i * pw / (n - 1) if n > 1 else pw / 2)
    out = []
    y_axis(ticks, ymap, ml, pw, f, out)
    for i, xl in enumerate(xs_l):
        if n <= 14 or i % math.ceil(n / 12) == 0:
            out.append(f'<text class="t-label" x="{xmap(i):.1f}" y="{H - 10}" text-anchor="middle">{esc(xl)}</text>')
    for a in spec.get("annotations", []):
        i = xs_l.index(a["x"]) if a["x"] in xs_l else a["x"]
        x = xmap(i)
        out.append(f'<g class="pop" style="--i:8"><line class="annot" x1="{x:.1f}" x2="{x:.1f}" y1="{mt - 4}" y2="{mt + ph:.1f}"/>'
                   f'<text class="t-annot" x="{x + 6:.1f}" y="{mt + 6}">{esc(a["text"])}</text></g>')
    if spec.get("target"):
        tv = spec["target"]
        y = ymap(tv["value"])
        out.append(f'<line class="ref" x1="{ml}" x2="{ml + pw:.1f}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="t-label" x="{ml + pw + 8:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(tv.get("label", "Target"))}</text>')
    ends = []
    for si, s in enumerate(series):
        cls = "key" if s.get("key") else ("alt" if s.get("alt") else "")
        pts = [(xmap(i), ymap(v)) for i, v in enumerate(s["values"]) if v is not None]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        if s.get("area"):
            out.append(f'<path class="area pop" style="--i:6" d="{d} L{pts[-1][0]:.1f} {mt + ph:.1f} L{pts[0][0]:.1f} {mt + ph:.1f}Z"/>')
        out.append(f'<path class="series {cls} draw" pathLength="1" style="--i:{si}" d="{d}"/>')
        out.append(f'<circle class="dot {cls} pop" style="--i:{si + 6}" cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4"/>')
        last = [v for v in s["values"] if v is not None][-1]
        ends.append([pts[-1][1], s["name"], fmt(last, f), cls])
    ends.sort(key=lambda e: e[0])
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i - 1][0] < 30:
            ends[i][0] = ends[i - 1][0] + 30
    for y, name, val, cls in ends:
        out.append(f'<g class="pop" style="--i:9"><text class="t-end {cls}" x="{ml + pw + 10:.1f}" y="{y - 6:.1f}">{esc(name)}</text>'
                   f'<text class="t-endv" x="{ml + pw + 10:.1f}" y="{y + 10:.1f}">{esc(val)}</text></g>')
    out.append(f'<line class="baseline" x1="{ml}" x2="{ml + pw:.1f}" y1="{mt + ph:.1f}" y2="{mt + ph:.1f}"/>')
    return figure(spec, "".join(out), W, H, "line")


def r_bar(spec):
    xs_l = spec["x"]
    vals = spec["values"]
    f = spec.get("format", {})
    hl = set(spec.get("highlight", []))
    W, H = spec.get("width", 760), spec.get("height", 320)
    ml, mt, pw, ph = frame(W, H, 52, 92 if spec.get("target") else 24, 30, 34)
    allv = vals + ([spec["target"]["value"]] if spec.get("target") else [])
    ticks = nice_ticks(min(0, min(allv)), max(allv), 5)
    lo, hi = ticks[0], ticks[-1]
    ymap = lambda v: mt + ph - (v - lo) / (hi - lo) * ph
    band = pw / len(vals)
    bw = band * 0.58
    out = []
    y_axis(ticks, ymap, ml, pw, f, out)
    for i, (xl, v) in enumerate(zip(xs_l, vals)):
        x = ml + i * band + (band - bw) / 2
        y0, y1 = ymap(max(0, v)), ymap(min(0, v))
        cls = "bar" + (" key" if i in hl else "")
        out.append(f'<rect class="{cls} grow" style="--i:{i}" x="{x:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(1, y1 - y0):.1f}" rx="2"/>')
        out.append(f'<text class="t-value pop{" key" if i in hl else ""}" style="--i:{i + 4}" x="{x + bw / 2:.1f}" y="{y0 - 7:.1f}" text-anchor="middle">{esc(fmt(v, f))}</text>')
        out.append(f'<text class="t-label" x="{x + bw / 2:.1f}" y="{H - 10}" text-anchor="middle">{esc(xl)}</text>')
    if spec.get("target"):
        tv = spec["target"]
        y = ymap(tv["value"])
        out.append(f'<line class="ref" x1="{ml}" x2="{ml + pw:.1f}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="t-label ref-label" x="{ml + pw + 8:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(tv.get("label", "Target"))}</text>')
    out.append(f'<line class="baseline" x1="{ml}" x2="{ml + pw:.1f}" y1="{ymap(0):.1f}" y2="{ymap(0):.1f}"/>')
    return figure(spec, "".join(out), W, H, "bar")


def r_hbar(spec):
    items = spec["items"]
    f = spec.get("format", {})
    W = spec.get("width", 760)
    ml = spec.get("labelWidth", 180)
    mr, mt = 80, 10
    rowh = 36
    H = mt + len(items) * rowh + 10
    pw = W - ml - mr
    mx = max(i["value"] for i in items) or 1
    out = []
    for i, it in enumerate(items):
        y = mt + i * rowh + rowh / 2
        w = it["value"] / mx * pw
        cls = "bar" + (" key" if it.get("key") else "")
        out.append(f'<text class="t-label strong-if{" key" if it.get("key") else ""}" x="{ml - 12}" y="{y:.1f}" text-anchor="end" dominant-baseline="middle">{esc(it["label"])}</text>')
        out.append(f'<rect class="{cls} grow-x" style="--i:{i}" x="{ml}" y="{y - 11:.1f}" width="{max(2, w):.1f}" height="22" rx="3"/>')
        out.append(f'<text class="t-value pop" style="--i:{i + 3}" x="{ml + w + 8:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(fmt(it["value"], f))}</text>')
    out.append(f'<line class="baseline" x1="{ml}" x2="{ml}" y1="{mt}" y2="{H - 10}"/>')
    return figure(spec, "".join(out), W, H, "hbar")


def r_stacked(spec):
    xs_l = spec["x"]
    series = spec["series"]
    f = spec.get("format", {})
    pct = spec.get("percent", False)
    W, H = spec.get("width", 760), spec.get("height", 330)
    ml, mt, pw, ph = frame(W, H, 52, 130, 24, 34)
    n = len(xs_l)
    totals = [sum(s["values"][i] for s in series) for i in range(n)]
    if pct:
        f = {"suffix": "%", "decimals": 0}
        hi = 100
        ticks = [0, 25, 50, 75, 100]
    else:
        ticks = nice_ticks(0, max(totals), 5)
        hi = ticks[-1]
    ymap = lambda v: mt + ph - v / hi * ph
    band = pw / n
    bw = band * 0.6
    out = []
    y_axis(ticks, ymap, ml, pw, f, out)
    last_mid = {}
    for i in range(n):
        x = ml + i * band + (band - bw) / 2
        acc = 0
        for si, s in enumerate(series):
            v = s["values"][i]
            if pct:
                v = v / totals[i] * 100 if totals[i] else 0
            y0, y1 = ymap(acc + v), ymap(acc)
            out.append(f'<rect class="seg f{si + 1} grow" style="--i:{i}" x="{x:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(0, y1 - y0 - 1):.1f}"/>')
            if y1 - y0 > 18 and bw > 34:
                out.append(f'<text class="t-in f{si + 1}-ink pop" style="--i:{i + 4}" x="{x + bw / 2:.1f}" y="{(y0 + y1) / 2:.1f}" text-anchor="middle" dominant-baseline="central">{esc(fmt(v, f))}</text>')
            if i == n - 1:
                last_mid[si] = (y0 + y1) / 2
            acc += v
        out.append(f'<text class="t-label" x="{x + bw / 2:.1f}" y="{H - 10}" text-anchor="middle">{esc(xs_l[i])}</text>')
    lab = sorted(last_mid.items(), key=lambda kv: kv[1])
    ys = [y for _, y in lab]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + 18)
    for (si, _), y in zip(lab, ys):
        out.append(f'<g class="pop" style="--i:9"><rect class="f{si + 1}" x="{ml + pw + 12:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="2"/>'
                   f'<text class="t-label strong" x="{ml + pw + 28:.1f}" y="{y:.1f}" dominant-baseline="middle">{esc(series[si]["name"])}</text></g>')
    out.append(f'<line class="baseline" x1="{ml}" x2="{ml + pw:.1f}" y1="{mt + ph:.1f}" y2="{mt + ph:.1f}"/>')
    return figure(spec, "".join(out), W, H, "stacked")


def r_waterfall(spec):
    steps = spec["steps"]
    f = spec.get("format", {})
    good = spec.get("good", "up")
    W, H = spec.get("width", 760), spec.get("height", 340)
    ml, mt, pw, ph = frame(W, H, 52, 20, 30, 46)
    run, bars = 0, []
    for s in steps:
        if s.get("type") == "total":
            v = s.get("value", run)
            bars.append((s["label"], 0, v, "total", v))
            run = v
        else:
            bars.append((s["label"], run, run + s["value"], "delta", s["value"]))
            run += s["value"]
    allv = [b[1] for b in bars] + [b[2] for b in bars]
    ticks = nice_ticks(min(0, min(allv)), max(allv), 5)
    lo, hi = ticks[0], ticks[-1]
    ymap = lambda v: mt + ph - (v - lo) / (hi - lo) * ph
    band = pw / len(bars)
    bw = band * 0.6
    out = []
    y_axis(ticks, ymap, ml, pw, f, out)
    for i, (label, a, b, kind, v) in enumerate(bars):
        x = ml + i * band + (band - bw) / 2
        y0, y1 = ymap(max(a, b)), ymap(min(a, b))
        if kind == "total":
            cls = "neutral"
            txt = fmt(v, f)
        else:
            is_good = (v > 0) == (good == "up")
            cls = "good" if is_good else "bad"
            txt = fmt(v, {**f, "signed": True})
        out.append(f'<rect class="wf {cls} grow" style="--i:{i}" x="{x:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(1, y1 - y0):.1f}" rx="2"/>')
        out.append(f'<text class="t-value pop" style="--i:{i + 3}" x="{x + bw / 2:.1f}" y="{y0 - 7:.1f}" text-anchor="middle">{esc(txt)}</text>')
        out.append(text_lines(x + bw / 2, H - 26, label, "t-label", 12, lh=14))
        if i < len(bars) - 1:
            yb = ymap(b)
            out.append(f'<line class="connector" x1="{x + bw:.1f}" x2="{x + band:.1f}" y1="{yb:.1f}" y2="{yb:.1f}"/>')
    out.append(f'<line class="baseline" x1="{ml}" x2="{ml + pw:.1f}" y1="{ymap(0):.1f}" y2="{ymap(0):.1f}"/>')
    return figure(spec, "".join(out), W, H, "waterfall")


def r_funnel(spec):
    stages = spec["stages"]
    f = spec.get("format", {})
    W = spec.get("width", 760)
    ml, mr = spec.get("labelWidth", 170), 110
    rowh = 50
    H = len(stages) * rowh + 16
    pw = W - ml - mr
    mx = stages[0]["value"] or 1
    out = []
    for i, s in enumerate(stages):
        y = 8 + i * rowh + rowh / 2
        w = s["value"] / mx * pw
        x = ml + (pw - w) / 2
        op = 1 - i * (0.55 / max(1, len(stages) - 1))
        out.append(f'<text class="t-label strong" x="{ml - 14}" y="{y:.1f}" text-anchor="end" dominant-baseline="middle">{esc(s["label"])}</text>')
        out.append(f'<rect class="funnel{" key" if s.get("key") else ""} grow-c" style="--i:{i};fill-opacity:{op:.2f}" x="{x:.1f}" y="{y - 17:.1f}" width="{max(2, w):.1f}" height="34" rx="4"/>')
        out.append(f'<text class="t-value pop" style="--i:{i + 2}" x="{ml + pw / 2:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central">{esc(fmt(s["value"], f))}</text>')
        if i > 0:
            prev = stages[i - 1]["value"]
            conv = s["value"] / prev * 100 if prev else 0
            out.append(f'<text class="t-conv{" bad" if s.get("leak") else ""} pop" style="--i:{i + 2}" x="{W - mr + 14:.1f}" y="{y:.1f}" dominant-baseline="middle">{conv:.0f}% of previous</text>')
    return figure(spec, "".join(out), W, H, "funnel")


def r_rings(spec):
    items = spec["items"]
    cw = spec.get("cellWidth", 190)
    W = max(cw * len(items), 380)
    H = 210
    r = 56
    out = []
    off = (W - cw * len(items)) / 2
    for i, it in enumerate(items):
        cx = off + i * cw + cw / 2
        cy = 86
        v = max(0, min(100, it["value"]))
        cls = "ring" + (" key" if it.get("key", True) else " alt") + (" bad" if it.get("status") == "bad" else "") \
            + (" good" if it.get("status") == "good" else "")
        out.append(f'<circle class="track" cx="{cx:.1f}" cy="{cy}" r="{r}" pathLength="100"/>')
        out.append(f'<circle class="{cls}" style="--i:{i}" cx="{cx:.1f}" cy="{cy}" r="{r}" pathLength="100" '
                   f'stroke-dasharray="{v:.1f} 100" transform="rotate(-90 {cx:.1f} {cy})"/>')
        if it.get("target") is not None:
            a = (it["target"] / 100) * 2 * math.pi - math.pi / 2
            x1, y1 = cx + (r - 11) * math.cos(a), cy + (r - 11) * math.sin(a)
            x2, y2 = cx + (r + 11) * math.cos(a), cy + (r + 11) * math.sin(a)
            out.append(f'<line class="ring-target" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        out.append(f'<text class="t-ring" x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central">{esc(it.get("display", fmt(it["value"], {"suffix": "%"})))}</text>')
        out.append(text_lines(cx, cy + r + 30, it["label"], "t-label strong", 12.5, lh=15))
    return figure({**spec, "compact": spec.get("compact", True)}, "".join(out), W, H, "rings")


def r_heatmap(spec):
    rows, cols, vals = spec["rows"], spec["cols"], spec["values"]
    f = spec.get("format", {})
    W = spec.get("width", 760)
    ml, mt = spec.get("labelWidth", 110), 34
    cw = (W - ml - 10) / len(cols)
    ch = spec.get("cellHeight", 32)
    H = mt + len(rows) * ch + 10
    flat = [v for r in vals for v in r if v is not None]
    lo, hi = spec.get("min", min(flat)), spec.get("max", max(flat))
    out = []
    for j, c in enumerate(cols):
        out.append(f'<text class="t-mono" x="{ml + j * cw + cw / 2:.1f}" y="{mt - 12}" text-anchor="middle">{esc(c)}</text>')
    for i, rl in enumerate(rows):
        y = mt + i * ch
        out.append(f'<text class="t-label" x="{ml - 12}" y="{y + ch / 2:.1f}" text-anchor="end" dominant-baseline="middle">{esc(rl)}</text>')
        for j, v in enumerate(vals[i]):
            x = ml + j * cw
            if v is None:
                out.append(f'<rect class="cell-empty" x="{x + 1:.1f}" y="{y + 1:.1f}" width="{cw - 2:.1f}" height="{ch - 2:.1f}" rx="3"/>')
                continue
            t = (v - lo) / (hi - lo) if hi > lo else 1
            out.append(f'<rect class="cell pop" style="--i:{i + j};fill-opacity:{0.08 + 0.92 * t:.2f}" x="{x + 1:.1f}" y="{y + 1:.1f}" width="{cw - 2:.1f}" height="{ch - 2:.1f}" rx="3"/>')
            out.append(f'<text class="t-cell{" inv" if t > 0.55 else ""}" x="{x + cw / 2:.1f}" y="{y + ch / 2:.1f}" text-anchor="middle" dominant-baseline="central">{esc(fmt(v, f))}</text>')
    return figure(spec, "".join(out), W, H, "heat")


def r_quadrant(spec):
    pts = spec["points"]
    W, H = spec.get("width", 760), spec.get("height", 460)
    ml, mt, pw, ph = frame(W, H, 60, 30, 20, 50)
    q = spec.get("quadrants", ["", "", "", ""])  # tl, tr, bl, br
    hot = spec.get("hot", "tr")
    out = []
    for k, (qx, qy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        key = ["tl", "tr", "bl", "br"][k]
        x, y = ml + qx * pw / 2, mt + qy * ph / 2
        out.append(f'<rect class="quad{" hot" if key == hot else ""}" x="{x + 2:.1f}" y="{y + 2:.1f}" width="{pw / 2 - 4:.1f}" height="{ph / 2 - 4:.1f}" rx="8"/>')
        if q[k]:
            tx = x + 16 if qx == 0 else x + pw / 2 - 16
            out.append(f'<text class="t-quad{" hot" if key == hot else ""}" x="{tx:.1f}" y="{y + 26:.1f}" text-anchor="{"start" if qx == 0 else "end"}">{esc(q[k])}</text>')
    xa, ya = spec.get("xAxis", {}), spec.get("yAxis", {})
    out.append(f'<text class="t-label strong" x="{ml + pw / 2:.1f}" y="{H - 12}" text-anchor="middle">{esc(xa.get("label", ""))} →</text>')
    out.append(f'<text class="t-label" x="{ml}" y="{H - 30}">{esc(xa.get("low", "Low"))}</text><text class="t-label" x="{ml + pw:.1f}" y="{H - 30}" text-anchor="end">{esc(xa.get("high", "High"))}</text>')
    out.append(f'<text class="t-label strong" transform="translate(22 {mt + ph / 2:.1f}) rotate(-90)" text-anchor="middle">{esc(ya.get("label", ""))} →</text>')
    for i, p in enumerate(pts):
        x = ml + p["x"] / 10 * pw
        y = mt + ph - p["y"] / 10 * ph
        cls = "pt" + (" key" if p.get("key") else "")
        anchor = "end" if p["x"] > 8 else "start"
        dx = -12 if anchor == "end" else 12
        out.append(f'<g class="pop" style="--i:{i}"><circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{p.get("r", 7)}"/>'
                   f'<text class="t-pt{" key" if p.get("key") else ""}" x="{x + dx:.1f}" y="{y:.1f}" text-anchor="{anchor}" dominant-baseline="middle">{esc(p["label"])}</text></g>')
    return figure(spec, "".join(out), W, H, "quad")


def sparkline(values, key=True, w=120, h=30):
    vs = [v for v in values if v is not None]
    lo, hi = min(vs), max(vs)
    rng = (hi - lo) or 1
    pts = [(4 + i * (w - 8) / (len(values) - 1), h - 4 - (v - lo) / rng * (h - 8)) for i, v in enumerate(values)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<svg class="viz spark" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">'
            f'<path class="series{" key" if key else ""} draw" pathLength="1" d="{d}"/>'
            f'<circle class="dot{" key" if key else ""}" cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.6"/></svg>')


def r_scorecard(spec):
    rows = spec["rows"]
    cap = esc(spec.get("title", ""))
    out = [f'<div class="table-wrap scorecard" data-reveal><table class="data"><caption>{cap}</caption><thead><tr>'
           '<th scope="col">Metric</th><th scope="col">Trend</th><th scope="col" class="n">Now</th>'
           '<th scope="col" class="n">Target</th><th scope="col">Status</th></tr></thead><tbody>']
    words = {"good": "On track", "warn": "At risk", "bad": "Off track"}
    for r in rows:
        st = r.get("status", "good")
        out.append(f'<tr><th scope="row">{esc(r["label"])}</th><td>{sparkline(r["values"], st != "bad")}</td>'
                   f'<td class="n"><strong>{esc(r["now"])}</strong></td><td class="n">{esc(r.get("target", "–"))}</td>'
                   f'<td><span class="chip {st}">{esc(r.get("statusText", words.get(st, st)))}</span></td></tr>')
    out.append("</tbody></table>")
    if spec.get("source"):
        out.append(f'<p class="source-line">{esc(spec.get("sourceLabel", "Source"))}: {esc(spec["source"])}</p>')
    out.append("</div>")
    return "".join(out)


RENDERERS = {
    "flowchart": r_flowchart, "architecture": r_flowchart, "swimlane": r_swimlane, "sequence": r_sequence,
    "tree": r_tree, "gantt": r_gantt, "route": r_route, "arcs": r_arcs,
    "line": r_line, "bar": r_bar, "hbar": r_hbar, "stacked": r_stacked, "waterfall": r_waterfall,
    "funnel": r_funnel, "rings": r_rings, "heatmap": r_heatmap, "quadrant": r_quadrant, "scorecard": r_scorecard,
}


def render(spec) -> str:
    t = spec.get("type")
    if t not in RENDERERS:
        raise SystemExit(f"Unknown type {t!r}. Types: {', '.join(RENDERERS)}")
    spec = json.loads(json.dumps(spec))
    spec["_id"] = uid(spec)
    return RENDERERS[t](spec)


VIZ_CSS = r"""
/* VIZ:START — generated figures (scripts/viz.py). Colours come from tokens only. */
.viz{font-family:var(--font-body);overflow:visible}
.figure.compact svg{min-width:0;max-width:var(--vw,100%);margin-inline:auto}
.figure.viz-fig svg{min-width:min(560px,var(--vw,560px));max-width:var(--vw,100%);margin-inline:auto}
.viz text{fill:var(--ink-2);font-size:12px}
.viz .t-label{fill:var(--muted);font-size:12px}
.viz .t-label.strong,.viz .t-label.key{fill:var(--ink);font-weight:600}
.viz .t-mono,.viz .lane-label,.viz .t-group{font-family:var(--font-mono);font-size:11px;fill:var(--muted);letter-spacing:.06em;text-transform:uppercase}
.viz .t-group{fill:var(--ink);font-weight:600}
.viz .t-value{fill:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.viz .t-value.key{fill:var(--chart-1)}
.viz .t-end{font-weight:600;fill:var(--ink-2)} .viz .t-end.key{fill:var(--chart-1)} .viz .t-end.alt{fill:var(--chart-2)}
.viz .t-endv{fill:var(--muted);font-variant-numeric:tabular-nums}
.viz .t-annot{fill:var(--ink-2);font-size:11.5px;font-style:italic}
.viz .t-in{font-size:11px;font-weight:600;fill:var(--bg)}
.viz .t-conv{fill:var(--muted);font-size:12px} .viz .t-conv.bad{fill:var(--bad);font-weight:600}
.viz .t-ring{font-family:var(--font-display);font-size:26px;fill:var(--ink);font-weight:var(--display-weight);letter-spacing:-.02em}
.viz .t-cell{font-size:11px;font-weight:600;fill:var(--ink);font-variant-numeric:tabular-nums} .viz .t-cell.inv{fill:var(--bg)}
.viz .t-quad{font-family:var(--font-mono);font-size:11px;letter-spacing:.08em;text-transform:uppercase;fill:var(--muted)} .viz .t-quad.hot{fill:var(--accent)}
.viz .t-pt{fill:var(--ink-2);font-size:12px} .viz .t-pt.key{fill:var(--ink);font-weight:600}
.viz .gridline{stroke:var(--line);stroke-width:1}
.viz .baseline{stroke:var(--line-strong);stroke-width:1}
.viz .series{fill:none;stroke:var(--chart-3);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.viz .series.key{stroke:var(--chart-1);stroke-width:3} .viz .series.alt{stroke:var(--chart-2);stroke-width:2.5}
.viz .area{fill:var(--chart-1);opacity:.12}
.viz .dot{fill:var(--chart-3)} .viz .dot.key{fill:var(--chart-1)} .viz .dot.alt{fill:var(--chart-2)}
.viz .ref{stroke:var(--ink-2);stroke-dasharray:4 4;stroke-width:1.25;fill:none}
.viz .annot{stroke:var(--line-strong);stroke-width:1;stroke-dasharray:2 3}
.viz .bar{fill:var(--line-strong)} .viz .bar.key{fill:var(--chart-1)}
.viz .f1{fill:var(--chart-1)} .viz .f2{fill:var(--chart-2)} .viz .f3{fill:var(--chart-3)} .viz .f4{fill:var(--chart-4)} .viz .f5{fill:var(--chart-5)}
.viz .wf.good{fill:var(--good)} .viz .wf.bad{fill:var(--bad)} .viz .wf.neutral{fill:var(--ink-2)}
.viz .connector{stroke:var(--line-strong);stroke-dasharray:2 3}
.viz .funnel{fill:var(--chart-1)} .viz-funnel .t-value{fill:var(--ink);paint-order:stroke;stroke:var(--surface);stroke-width:4px;stroke-linejoin:round}
.viz .track{fill:none;stroke:var(--surface-2);stroke-width:12}
.viz .ring{fill:none;stroke:var(--chart-1);stroke-width:12;stroke-linecap:round;transition:stroke-dasharray 1.2s var(--ease);transition-delay:calc(var(--i,0)*120ms)}
.viz .ring.alt{stroke:var(--chart-2)} .viz .ring.good{stroke:var(--good)} .viz .ring.bad{stroke:var(--bad)}
.viz .ring-target{stroke:var(--ink);stroke-width:2}
.viz .cell{fill:var(--chart-1)} .viz .cell-empty{fill:none;stroke:var(--line);stroke-dasharray:2 3}
.viz .quad{fill:var(--surface-2)} .viz .quad.hot{fill:var(--accent-soft)}
.viz .pt{fill:var(--chart-3);stroke:var(--surface);stroke-width:2} .viz .pt.key{fill:var(--chart-1)}
/* diagrams */
.viz .node rect,.viz .node polygon,.viz .node path,.viz .node circle{fill:var(--surface-2);stroke:var(--line-strong);stroke-width:1.25}
.viz .node .lid{fill:none}
.viz .node.key rect,.viz .node.key polygon,.viz .node.key path{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.75}
.viz .node.ext rect{fill:none;stroke-dasharray:5 4}
.viz .node.decision polygon{fill:var(--surface)}
.viz .node.start circle,.viz .node.end circle{fill:var(--ink);stroke:none} .viz .node.end .ring-o{fill:none;stroke:var(--ink);stroke-width:1.5}
.viz .node text{fill:var(--ink);font-size:13.5px;font-weight:600}
.viz .node text.sub{fill:var(--muted);font-family:var(--font-mono);font-size:10.5px;font-weight:400}
.viz .node.muted text{fill:var(--muted)}
.viz .edge{fill:none;stroke:var(--line-strong);stroke-width:1.5}
.viz .edge.muted{stroke:var(--line)}
.viz .edge.dashed{stroke-dasharray:5 4}
.viz .edge.active{stroke:var(--accent);stroke-width:2;stroke-dasharray:6 7;animation:flow 1.4s linear infinite}
.viz .arrow{fill:var(--line-strong)} .viz .arrow.on{fill:var(--accent)} .viz .arrow.mu{fill:var(--muted)}
.viz .edge-label rect{fill:var(--surface);stroke:var(--line)} .viz .edge-label text{fill:var(--ink-2);font-family:var(--font-mono);font-size:10.5px}
.viz .lane{fill:var(--surface-2);stroke:none} .viz .lane.alt{fill:none;stroke:var(--line);stroke-dasharray:2 4}
.viz .group rect{fill:none;stroke:var(--line-strong);stroke-dasharray:3 4}
.viz .group text,.viz .boundary text,.viz .panel text{font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;fill:var(--muted);font-weight:600}
.viz .boundary rect{fill:var(--bad-soft);fill-opacity:.45;stroke:var(--bad);stroke-dasharray:6 4}
.viz .boundary text{fill:var(--bad)}
.viz .panel rect{fill:var(--surface-2);stroke:var(--line)} .viz .panel text{fill:var(--ink)}
.viz .lifeline{stroke:var(--line-strong);stroke-dasharray:3 5}
.viz .msg{fill:none;stroke:var(--ink-2);stroke-width:1.4} .viz .msg.return{stroke:var(--muted);stroke-dasharray:5 4}
.viz .msg.async{stroke-dasharray:1 4;stroke-linecap:round} .viz .msg.key{stroke:var(--accent);stroke-width:2}
.viz .msg-label{fill:var(--ink-2);font-size:11.5px}
.viz .note rect{fill:var(--warn-soft);stroke:var(--warn);stroke-width:1} .viz .note text{fill:var(--ink);font-size:11.5px}
.viz .link{fill:none;stroke:var(--line-strong);stroke-width:1.5}
.viz .task{fill:var(--line-strong)} .viz .task.done{fill:var(--chart-1);opacity:.45} .viz .task.now{fill:var(--chart-1)}
.viz .task.risk{fill:var(--bad)} .viz .milestone{fill:var(--ink)}
.viz .today{stroke:var(--accent);stroke-width:1.5;stroke-dasharray:3 3} .viz .today-label{fill:var(--accent);font-family:var(--font-mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.08em}
.viz .route{fill:none;stroke:var(--line-strong);stroke-width:1.5;stroke-dasharray:2 6;stroke-linecap:round}
.viz .route.done{stroke:var(--accent);stroke-width:2}
.viz .stop circle{fill:var(--surface);stroke:var(--line-strong);stroke-width:1.5}
.viz .stop.done circle{fill:var(--accent);stroke:var(--accent)} .viz .stop.now circle{fill:var(--accent-soft);stroke:var(--accent);stroke-width:2}
.viz .stop-n{font-family:var(--font-mono);font-size:11px;font-weight:600;fill:var(--ink)} .viz .stop.done .stop-n{fill:var(--accent-ink)}
.viz .stop-label{fill:var(--ink);font-size:12.5px;font-weight:600} .viz .stop-sub{fill:var(--muted);font-family:var(--font-mono);font-size:10px;letter-spacing:.06em;text-transform:uppercase}
.viz .arc{fill:none;stroke:var(--line-strong);stroke-width:1.5;stroke-dasharray:2 5;stroke-linecap:round} .viz .arc.key{stroke:var(--accent)}
.viz .sea{fill:none;stroke:var(--line);stroke-width:1.25}
.viz .traveller{fill:var(--accent-2);offset-rotate:0deg;animation:travel 3.2s var(--ease) infinite}
.viz .traveller.key{fill:var(--accent)}
@keyframes travel{0%{offset-distance:0%;opacity:0}10%{opacity:1}90%{opacity:1}100%{offset-distance:100%;opacity:0}}
.viz.spark{display:inline-block;min-width:0!important;vertical-align:middle}
.scorecard th[scope="row"]{font-weight:600;color:var(--ink);text-transform:none;letter-spacing:0;font-size:inherit}
.source-line{font-size:.75rem;color:var(--muted);margin-top:.5rem}
/* motion: everything is in its final state without JS, in print and under reduced motion */
.viz .draw{stroke-dasharray:1 1;stroke-dashoffset:0;transition:stroke-dashoffset 1.4s var(--ease);transition-delay:calc(var(--i,0)*160ms)}
html.js .figure:not(.is-in) .viz .draw,html.js .scorecard:not(.is-in) .viz .draw{stroke-dashoffset:1}
.viz .pop{transition:opacity .55s var(--ease),transform .55s var(--ease);transition-delay:calc(var(--i,0)*60ms + 120ms)}
html.js .figure:not(.is-in) .viz .pop{opacity:0;transform:translateY(6px)}
.viz .grow,.viz .grow-x,.viz .grow-c{transform-box:fill-box;transition:transform .9s var(--ease);transition-delay:calc(var(--i,0)*70ms)}
.viz .grow{transform-origin:50% 100%} .viz .grow-x{transform-origin:0 50%} .viz .grow-c{transform-origin:50% 50%}
html.js .figure:not(.is-in) .viz .grow{transform:scaleY(0)}
html.js .figure:not(.is-in) .viz .grow-x,html.js .figure:not(.is-in) .viz .grow-c{transform:scaleX(0)}
html.js .figure:not(.is-in) .viz .ring{stroke-dasharray:0 100}
@media (prefers-reduced-motion:reduce){
  .viz .pop,.viz .grow,.viz .grow-x,.viz .grow-c,.viz .ring,.viz .draw{transition:none!important;opacity:1!important;transform:none!important}
  html.js .viz .draw{stroke-dashoffset:0!important}
  .viz .traveller{display:none} .viz .edge.active{animation:none;stroke-dasharray:none}
}
@media print{
  .viz .pop,.viz .grow,.viz .grow-x,.viz .grow-c{opacity:1!important;transform:none!important}
  .viz .draw{stroke-dashoffset:0!important}
  .viz .traveller{display:none}
}
/* VIZ:END */
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--css", action="store_true", help="print the VIZ CSS block")
    ap.add_argument("--types", action="store_true")
    a = ap.parse_args()
    if a.css:
        print(VIZ_CSS)
        return
    if a.types:
        print("\n".join(RENDERERS))
        return
    if not a.spec:
        ap.error("spec file required")
    data = json.load(open(a.spec, encoding="utf-8")) if a.spec != "-" else json.load(sys.stdin)
    specs = data if isinstance(data, list) else [data]
    html_out = "\n".join(render(s) for s in specs)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(html_out + "\n")
    else:
        print(html_out)


if __name__ == "__main__":
    main()
