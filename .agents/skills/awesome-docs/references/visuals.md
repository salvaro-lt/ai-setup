# Visuals: which one, and how to make it

Open `assets/visuals.html` in a browser to see every visual below in every
style guide, light and dark. Each one has a working spec in
`assets/viz-examples.json`. Copy the closest one, replace the data with
real data from the source, and render it:

```sh
python3 <skill>/scripts/viz.py my-spec.json            # prints <figure>…</figure>
python3 <skill>/scripts/viz.py specs.json -o figs.html # a list of specs → many figures
```

Paste the output where the outline puts it. The figure reads only tokens,
fades and draws in on reveal, stays complete without JS, in print and
under reduced motion, and scrolls inside its frame on phones. The template
already holds the CSS; for an older document, add `viz.py --css`.

## Pick by message

| The reader needs to see… | Use | Good for |
| --- | --- | --- |
| A process with decisions | `flowchart` | engineering, ops, product |
| Who does which step, across teams | `swimlane` | product, ops, onboarding |
| The states something moves through | `flowchart` with `shape: state`, `start`, `end` | engineering, product |
| What talks to what; what is new | `architecture` (flowchart + `groups`) | architects, engineering, CTO |
| Where data goes; trust boundaries | `architecture` with `kind: boundary` groups | security, legal, compliance |
| The order of calls in one flow | `sequence` | engineering, security |
| Who talks to whom, at a glance | `arcs` (dotted message arcs, optional panels) | exec, product, customers |
| Steps of a plan, and where we are | `route` (numbered waypoints on a dotted route) | exec, product, onboarding |
| What happens when; what is late | `gantt` | product, exec, board |
| How a goal or system breaks down | `tree` | onboarding, product, architects |
| A trend against a target, with the cause | `line` (+ `target`, `annotations`) | board, exec, data |
| A few values, one that matters | `bar` (+ `highlight`, `target`) | everyone |
| Ranked reasons or segments | `hbar` | product, support, sales |
| How a total is made up over time | `stacked` (`percent: true` for shares) | board, finance |
| How we get from one number to another | `waterfall` | finance, exec |
| Where people drop off | `funnel` | product, growth, sales |
| Progress toward a few goals | `rings` | exec, board |
| Patterns across two dimensions | `heatmap` | board, product, data |
| Prioritising options by two criteria | `quadrant` | exec, product |
| Many metrics with trend and status | `scorecard` (a table with sparklines) | board, exec, QBRs |

Rules that apply to all of them:

- One message per visual, stated in `caption` as `"**Takeaway.** detail"`.
- Highlight one thing (`key`, `highlight`, `active`); keep the rest muted.
- `desc` is the sentence a screen reader hears: say the finding, not
  "a chart of".
- `source` on every chart. Real numbers only; a gap becomes an open
  question, not an invented point.
- At most about 8 nodes per row and 5 columns in a diagram; split bigger
  systems into a context diagram plus detail diagrams.

## Common keys (every type)

`type`, `title` (required), `desc`, `caption`, `source`, `sourceLabel`
(default "Source"; translate it for non-English documents), `id` (stable, for
anchors), `compact` (do not stretch), `wide` (break out of the text column
in the `data` style).

## Diagram specs

**flowchart / architecture**: `nodes` and `edges`, laid out on a grid.

- node: `id`, `label` (`\n` for a line break), `sub` (mono second line),
  `row`, `col`, `shape` (`process` default, `decision`, `terminal`,
  `state`, `data` (cylinder), `io`, `ext` (dashed, external), `start`,
  `end`), `key` (highlight), `muted`, `w`/`h`, `dx`/`dy` (nudge).
- edge: `from`, `to`, `label`, `active` (accent, flowing dashes), `dashed`,
  `muted`, `both` (arrow at both ends), `fromSide`/`toSide`
  (`top|bottom|left|right`) to force a route when the automatic one
  crosses a node.
- `groups`: `[{label, nodes:[ids], kind: "group"|"boundary"}]`.
- `cell`: `[width, height]` of a grid cell (default `[184, 106]`).
- Routing: same row → straight; same column → straight; diagonal → one
  elbow (decisions leave from the side). Check the render; if an edge
  crosses a box, set `fromSide`/`toSide` or move a node.

**swimlane**: flowchart keys plus `lanes: ["Team A", …]`; nodes use
`lane` (name) instead of `row`. `laneWidth` (default 108).

**sequence**: `actors: [{id, label, sub, key}]`, `messages: [{from, to,
label, kind: sync|return|async|note, key}]`; a `note` takes `over: [ids]`.
`numbered: true` prefixes 1., 2., ….

**arcs**: `nodes: [{id, label, sub, key}]` in a row, `arcs: [{from, to,
label, key}]`, optional `panels: [{label, nodes:[ids]}]` (machines,
environments). Dots travel along the arcs (static under reduced motion).

**route**: `stops: [{label, sub, status: done|now|next}]` (`\n` in a
label breaks it onto two lines; `width` widens the route, about 140px per
stop keeps labels apart). The finished
part of the route is drawn solid in the accent.

**gantt**: `scale: ["W1", …]`, `tasks: [{label, start, end, status:
done|now|next|risk, note}]`, group headers `{group: "Platform"}`,
milestones `{label, at, note}`, `today` (position in scale units).

**tree**: `root: {label, key, children: [...]}`; leaves can be `muted`.

## Chart specs

- `format`: `{prefix, suffix, decimals, signed}` for value labels.
- **line**: `x: [labels]`, `series: [{name, values, key, alt, area}]`,
  `target: {value, label}`, `annotations: [{x, text}]`, `yMin`, `yMax`.
  Series names are written at the line ends; no legend.
- **bar**: `x`, `values`, `highlight: [indexes]`, `target`.
- **hbar**: `items: [{label, value, key}]` (sort them yourself), `labelWidth`.
- **stacked**: `x`, `series: [{name, values}]` (bottom to top), `percent`.
- **waterfall**: `steps: [{label, value, type: "total"}]` (a total with
  no value closes the running sum), `good: "up"|"down"` (is a rise good?).
- **funnel**: `stages: [{label, value, leak}]` (`leak` marks the worst
  step in red).
- **rings**: `items: [{label, value (0-100), display, target, status:
  good|bad}]`.
- **heatmap**: `rows`, `cols`, `values` (2D, `null` for empty), `min`,
  `max`.
- **quadrant**: `points: [{label, x (0-10), y (0-10), key}]`, `xAxis:
  {label, low, high}`, `yAxis: {label}`, `quadrants: [tl, tr, bl, br]`,
  `hot: "tl"|"tr"|"bl"|"br"`.
- **scorecard**: `rows: [{label, values, now, target, status:
  good|warn|bad, statusText}]`. It renders a table, not a figure.

## Status flags and spec tables

Two small components that pair with roadmaps and systems (from the
`harbor` style, available in every style):

```html
<div class="flags"><span class="flag shipped">Shipped</span> Ready to use
  <span class="flag charted">Charted</span> Being built
  <span class="flag horizon">Horizon</span> On the roadmap</div>

<dl class="spec"><dt>Upstream</dt><dd>pingdotgg/t3code, main branch</dd>
  <dt>Cadence</dt><dd>Weekly sync</dd></dl>
```
