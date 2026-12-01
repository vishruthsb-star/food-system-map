# CLAUDE.md — context for coding agents

## What this is
A static, dependency-free web page: a **semicircular systems map**. 13 vision pills on the
outer arc, 9 challenge-cluster circles on the inner arc, grey bezier curves joining each
explicit vision→cluster connection. It is part of a Georgia Tech Food System Mapping GRA
application (Atlanta food systems, BBISS). The owner is a designer who builds with AI
assistance, so keep code simple, commented and easy to read.

## Run / verify
- Open `index.html` directly, or `python3 -m http.server 8000`.
- After ANY change to `map.js`, `styles.css` or `data.js`, run `python3 tools/verify.py`
  (needs `pip install playwright && playwright install chromium`). It must print PASS for all fonts.
- No build step. Do not add a framework or bundler unless asked.

## File map
- `data.js` — `VISIONS` (pill names in order), `CLUSTERS` (circle names in order),
  `LINKS` (`[vision, cluster, "E", reason]`). Names in `LINKS` must match `VISIONS`/`CLUSTERS` exactly.
- `map.js` — everything else. `build()` creates the DOM and computes layout; `render()` applies hover/dim state;
  the view controller translates and scales the stage.
- `styles.css` — component styles taken from Figma, plus edge and hover styles.

## Design tokens (from Figma, do not change without being asked)
- Font: Proxima Nova Semibold (600), 14px, letter-spacing -0.42px, line-height normal.
- Pill (Figma 791:3873): white bg, 0.5px solid `#dcdcdc`, radius 360px, padding 4px 8px 4px 4px, gap 6px.
  Badge: 26×26 circle `#02a08a`, white number. Label: black.
- Circle (Figma 792:3905): halo `#ffdfdf` with 10px padding around a 120×120 core `#870012`;
  white label, text box width 97px, centred.
- Edges: stroke `#c9c9cf`, 2px, round caps; highlighted edge `#9a9aa3`. The owner approved this grey.

## Layout rules (the part that took the effort — preserve these)

Map positions via .map-node wrapper; components never position themselves. Measure in the unscaled sizing container before computing ring and edge coordinates.
1. **Orientation**: flat base at the bottom, arc over the top. Coordinates are relative to the arc centre,
   y negative = up. Then shifted into the stage.
2. **Circles**: 9 circles at **equal angles** from 10° to 170° on radius `R_INNER` (500).
3. **Pills**: 13 pills on the outer arc (`R_OUTER` 640). Each pill's nearest edge touches the arc.
   Angles are solved so the **edge-to-edge gap between every neighbouring pair is identical**
   (bisection on the gap; see `solve()` in `map.js`). Pill widths are **measured from the DOM**,
   so this holds for any font.
4. **Rebuild on font load**: `build()` runs on `document.fonts.ready`, `loadingdone`, and `load`.
   Measuring before the font loads caused overlapping pills once. Do not remove this.
5. **Order matters**: `VISIONS` and `CLUSTERS` are in a searched order that gives short,
   non-crossing curves with both arcs evenly spaced. Pills are numbered 1–13 by that order.
   Do not reorder by hand. If the connections change, re-run `tools/order-search.cpp`.
6. **Curves**: cubic bezier. Starts at the pill edge heading toward the arc centre, ends at the circle
   centre arriving radially from outside (hidden under the halo). Handle length = 0.4 × distance.
   Edges sit in an SVG layer under the nodes.
7. **No crossings, no curve through a node, no overlapping pills.** `tools/verify.py` enforces this.
8. The graph geometry is independent from the viewport transform. Do not fold viewport values into layout coordinates.

## Pan and zoom
- Keep one view object, `{ x, y, k }`, applied only as `translate(x, y) scale(k)` on `#stage` with origin `0 0`.
- `fitToScreen()` centers the stage with about 5% padding. The initial load fits; resize refits only before user interaction.
  A font/layout rebuild must preserve an existing view.
- Wheel/trackpad pinch zooms around the pointer, drag pans only from empty background, and two touch pointers pinch and pan.
  Use Pointer Events and `touch-action: none`; do not replace the DOM/SVG map with a canvas.
- Clamp scale from half to four times fit scale, and clamp translation so at least roughly 25% of the map remains visible.
- Wheel/drag changes are direct. Fit and button/keyboard zooms animate about 250ms unless reduced motion is requested.
- Fixed viewport controls and hint must stay outside `#stage`. Edge paths use `vector-effect: non-scaling-stroke`.
- Keep `window.mapView` (`getState`, `setState`, `fitToScreen`, `zoomAt`) for verification.
- **Viewport lifecycle:** each visible map view owns exactly one mounted `CanvasViewport` controller. Its `mount()` attaches
  input/listeners and computes that view's bounds; `unmount()` removes all of them. Before a detail transition save the
  overview `{x,y,k}`. On return, cancel/clear every FLIP animation and inline transition style on the stage chain, wait
  for overview layout/fonts, recompute its bounds, then restore the saved state clamped (or `fit()` after dock toggles).
  Never leave a `fill: forwards` FLIP transform running on `#overview-stage`.
- Mount the viewport first; initialize features in isolated try/catch blocks; closed overlays are `pointer-events:none`; tweens never block input.
- Pointer capture begins only after the 4px movement threshold. Use one click mechanism per node; a press/release
  below the threshold must retain its native click and focus behaviour.

### Input map
| Gesture | Action |
| --- | --- |
| Two-finger trackpad / mouse wheel | Pan (Shift pans horizontally) |
| Ctrl/Cmd wheel or trackpad pinch | Zoom around cursor |
| Drag, including from a node; Space + drag | Pan the view only |
| One touch | Pan; two touches | Pan and pinch-zoom |
| Arrow keys (Shift for 240px) | Pan; + / - zoom; 0 fits |

## Cluster detail view
- `detail.html` is a static, data-driven cluster detail prototype. Its factory components are in
  `components.js`/`components.css`, data is in `detail-data.js`, and geometry/rendering is in `detail.js`.
- Detail node colours: barrier `#870012`, proposed solution `#8cb200`, existing solution `#00c0bd`,
  asset core `#0052f5` with `rgba(0,82,245,.2)` halo. Keep these CSS variables rethemeable.
- The hub reuses `.halo`; barriers stay at equal angles on a measured circular ring. Never change the
  overview map or its data while working on the detail prototype.
- Proposed solutions use relational polar placement in `computeDetailLayout`: their ideal angle is the circular
  mean of the barriers they address, while vision/asset sectors are reserved. A relaxation pass preserves that
  order, keeps 24px tangential card gaps, and pulls cards back toward their ideal angles. Existing solutions
  stack outward along the proposed solution's radius; solution connector geometry is produced by the renderer
  from the pure layout positions.
- Routing uses `detail.html?cluster=<id>`, with stable name-to-slug values in `CLUSTER_IDS`. Only
  `small-farm-viability` has real dummy-detail content so far; all other routes use that structure with
  their real hub and explicit linked visions, marked as placeholder content.
- Overview and detail now share `index.html`: `#overview-stage` and `#detail-stage` are layered in one viewport.
  Hash routing uses `#cluster-<id>`; `detail.html` is only a compatibility redirect. `transition.js` owns the
  Web Animations API zoom/crossfade and exposes `window.mapTransition` for tests.
- `Drawer` in `components.js` is the reusable right-side detail panel. Call `Drawer.open(content, trigger)`,
  `Drawer.close()`, or `Drawer.isOpen()`. Content uses `text`, `quote`, `group`, and `references` sections;
  temporary `DRAWER_DUMMY` data is in `detail-data.js` until it becomes per-node data. Detail nodes open it;
  the X, Escape, and an empty-map click close it.

## Persistent map dock
- `dock.js` mounts one fixed `#dock` inside the shared app shell. It is never part of either transformed map stage.
- The drawer overlays the dock: the dock (toggles, filter, and both desktop and collapsed legend) never responds to drawer open/close or changes position. The drawer is mounted above the dock in the shared viewport and receives input over any covered dock content.
- `state.js` contains the small shared view state. Toggles reset to the destination page's defaults on every navigation; URL toggle parameters are deep-link-only and are cleaned on in-app navigation.
- `personas.js` deterministically chooses a persona's clusters from the complete cluster list (never visible nodes), then propagates focus through the complete network. On the overview this includes linked visions, assets, proposed solutions, and actors through their home solution; detail uses the selected barriers, their linked nodes, and the hub.
- Persona rendering is reapplied after every layer rebuild. Hover is a separate, temporary state layer and overrides persona dimming: the hovered node, its relevant connections, and direct neighbours are bright while unrelated elements dim.
- Overview and detail fit calculations reserve the dock's measured height plus 24px at the bottom.
- TODO: The designed filtering rules for View Assets, View Solutions, and each persona have not been specified yet;
  the controls currently record state only.

## Network data
- `network-data.js` is the representational, barrier-level source for assets, proposed solutions, and actors.
  Keep its strict relationship model: assets and solutions link only to barriers; actors link only to solutions.
- Detail views derive their barriers, assets, solutions, and actors from `network-data.js` for the opened cluster; `detail-data.js` is a warned fallback only.
- Detail optional layers keep stable positions: Assets reveals assets and their edges; Solutions reveals proposed solutions, actors, and their edges. They animate in/out without moving the base loop.
- Detail fitting uses the shared `CanvasViewport` and reserves the dock/drawer area just like the overview.
- Overview ring order is proposed-solution units, assets, cluster, then visions. Optional overview nodes must reuse
  `createAssetNode` / `createSolutionNode` exactly; `layout.js` receives measured boxes after font loading. Actors
  belong to their first solution unit and chain inward along its ray with a 24px gap.

## Solution placement and routing

- Detail layout rotates the equal-angle barrier ring in 5-degree steps before choosing the lowest side-zone score.
  Proposed solutions are packed only on the left or right side of the disc by their linked barriers' mean y.
- Existing solutions extend outward horizontally as a group. The shared obstacle list contains cards, halo, vision pills,
  assets, back control, and sampled causal-loop arcs for routing/verification.
- Solution links use outer lane arcs followed by radial spokes into their target barrier; vision and asset links are
  straight radial segments terminating exactly on the disc.

## Detail connectors

- Solution lanes were dropped because their long external arcs produced crossings and hooks. Solution links are now
  overview-style flow beziers: a shared inner-card start, horizontal tangents, and a side-aware barrier edge end.
  The renderer may route through a horizontal hub-avoidance waypoint when necessary.
- Vision and asset links are straight radial rays: their nodes sit at equal angular spacing around the top/bottom
  centreline, with a 60px gap from the disc to the node halo/edge, and the connector ends exactly at the disc edge.
  Causal loop arcs remain independent of these structural connectors.

## Detail layout v3

1. The loop interior is reserved for the causal cycle. Solution links terminate at the outside intersection of the
   barrier rectangle with its hub-to-barrier ray, never on the hub-facing side.
2. The barrier disc is tight: its edge is 36px beyond the furthest barrier-card edge. Barrier radius is still solved
   for equal angles and at least 40px of visible causal arc.
3. Proposed solutions are measured cards on an external ring, with their closest edge 64px beyond the disc. Top
   visions and bottom assets reserve their occupied angular sectors plus 10° per side. Solutions retain ideal-angle
   order and use equal-minimum-gap angular relaxation; existing solutions form an outward horizontal group.
4. The barrier ring is co-optimised in 3° rotations. The selected layout logs its angle and score, penalising long
   routes, crossings, loop-interior routes, reserved-sector barriers, and ideal-angle displacement.
5. Links preserve the overview flow-curve character: cubic handles are 0.4× distance and point hubward. Wide
   (>150° barrier span) solutions travel through an external ring waypoint rather than across the disc.
6. Solution links rest at 0.55 opacity while causal arcs remain strong. Hover/tap isolates related solution links,
   existing links, barriers, and (for a barrier) its two loop arcs; all unrelated elements dim to 0.25.
7. Each causal loop arc has an open, 7px-wing red chevron at its clockwise end. The chevron is in the same SVG group
   as its arc so it shares hover/dim/thickness state; its transparent hit path remains headless. Arc trimming leaves
   4px before the target card and the barrier radius grows as needed to keep 40px of visible arc.

This prevents a solution relationship from obscuring the cycle it is intended to address, while keeping the visual
language shared with the overview.

## Line hover
- `interaction.js` is the shared connector interaction layer. It creates an `.edge-hit` path above each visible edge,
  samples visible geometry after layout, and resolves overlapping hit areas to the nearest path.
- A hovered or focused connector isolates itself and its endpoints; clicking/tapping a connector pins it until Escape
  or the background clears it. Node pins take priority. Keep hit paths in the SVG edge layer, below cards.

## Decisions already made (don't undo)
- Only **explicit** connections are drawn. The "proposed" ones were deliberately dropped: with all of them,
  the data has loops that force crossings in any layout with pills outside and circles inside
  (minimum 26 crossings for straight lines on two strict rings).
- Pills are equally spaced; circles are equally spaced. Earlier versions slid circles toward their pills
  for straighter lines, which broke the semicircle shape. Rejected.
- Visions were renumbered 1–13 to follow the searched order; the numbers are not the original list order.

## Common tasks
- **Rename or reword a pill/circle**: edit the string in `VISIONS` / `CLUSTERS` and every matching entry in `LINKS`.
  Then run `tools/verify.py` (a longer name changes pill width).
- **Add or remove a connection**: edit `LINKS`. Re-run `tools/order-search.cpp` and paste the new orders into
  `data.js`, then verify. (Its index lists are in the file header.)
- **Change curve feel**: the `0.4` handle factor in `map.js`. Re-verify after.
- **Add the real font**: `@font-face` in `styles.css`. No other change needed.
- **Embed in the portfolio** (vishruthbalaji.com, Framer): the page is self-contained; embed it as an iframe,
  or port `map.js` into a Framer code component. Ask first which.

## Known limits
- Stage is about 1900×800 px before scaling, so on phones text becomes small. A mobile layout (vertical list or
  zoom/pan) has not been designed.
- `tools/order-search.cpp` hard-codes the 14 explicit links and measured widths for the current data.
