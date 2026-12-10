# Charts and diagrams: the rules

`scripts/viz.py` follows these rules already. Read this file before you
hand-draw a chart or diagram that `viz.py` can't express, or before you
change a generated one. `visuals.md` covers which visual to use for which
message; this file covers how to make that visual correct and readable.

## When a picture earns its place

- Draw it when it shows a mechanism, a sequence, a structure or a quantity
  faster than prose can. If a sentence says it as well, write the sentence.
- One message per visual. The caption states that message as a claim
  ("**Revenue doubled after the price change.**"), not a label ("Revenue
  by month").
- No decoration. A shape that carries no information is left out.

## Charts

**Form**
- Compare a few categories with bars, and start them at zero. Show trends
  with lines, and parts of a whole with stacked bars. Use a pie only for
  2-3 slices.
- Named categories go on horizontal bars, sorted by value unless the order
  itself means something (time, stages).
- Never use 3D, dual y-axes, or a chart whose shape depends on a
  truncated axis.
- Small multiples share one scale.

**Colour**
- One highlighted series in `--chart-1` or the accent. Every other series
  is muted (`--chart-3`, `--line-strong`).
- Status colours (`--good`, `--warn`, `--bad`) mean status only, and always
  come with a word, an icon or a shape. Never rely on colour alone.
- Marks need 3:1 contrast against the surface, and text needs 4.5:1. Dark
  mode keeps the same roles with lighter values; it is not an inversion.

**Labels**
- Label directly: series names at the line ends, values on or beside the
  bars. Avoid legends; if one is unavoidable, order it like the data.
- Use few gridlines and round tick values, with units in the axis title or
  the value format.
- Use one annotation for the one insight, placed in empty space with a
  short leader line.
- Numbers use tabular figures and a reference point (vs target, vs last
  period).

**Honesty**
- Use real data only, and name the source under every chart. A missing
  value becomes a gap or an open question, never an invented point.
- `desc` states the finding in a sentence for screen readers.

**Stat tiles and sparklines**
- A stat tile is a value, a label and a reference point ("▲ 12% vs Q2").
- A sparkline has no axes but shows its end value and, if one matters,
  its target.

## Diagrams

**Content**
- Use the real names of services, endpoints, teams and files. Never write
  "Service A".
- Pick one direction (left to right or top to bottom) and keep it for the
  whole diagram.
- Arrows mean one thing per diagram (calls, data or deploys). If you mix
  them, label each edge.
- Highlight one path or one node: the new part, the critical path, the
  thing the reader must approve. Everything else stays neutral.
- Keep it to about 8 nodes per row and 5 columns. A bigger system becomes
  a context diagram plus detail diagrams.
- Label groups and trust boundaries (a dashed box with a label).

**Layout**
- Edges never cross a node. Re-route them or move the node.
- Labels sit on a side no line uses, and edge labels get a background
  patch.
- Leave space between groups so their borders don't touch.
- Text is at least 12px at rendered size. A wide diagram scrolls inside
  its frame on a phone instead of shrinking below that.

**Sequence diagrams**
- Actors go left to right in the order they first act.
- Use solid arrows for calls, dashed for returns and dotted for async
  events. A note spans the actors it is about.
- Number the steps when the text refers to them.

## Inline SVG mechanics (hand-drawn)

- `<svg viewBox="0 0 W H" role="img" aria-labelledby="t d">` with `<title
  id="t">` and `<desc id="d">`.
- Set colours only through tokens (`fill:var(--surface-2)`,
  `stroke:var(--line-strong)`), so light, dark and print all work. Never
  hard-code hex.
- Define arrowheads once in `<defs>` as `<marker>`, with one marker per
  colour.
- `text-anchor` and `dominant-baseline` centre labels.
- Use `paint-order:stroke; stroke:var(--surface); stroke-width:4px` for
  any label that crosses a line.
- Lay out on a 10 or 20px grid. Wrap the figure in `.figure`, which has
  `overflow-x:auto`.
- Motion is optional and one-shot: draw-in on reveal. Show the final state
  without JS, in print and under reduced motion.
