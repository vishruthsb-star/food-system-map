# Atlanta Food System — Visions & Challenge Clusters

A semicircular systems map for the Food System Mapping GRA work (Georgia Tech BBISS).
13 **visions** (pills) sit on the outer arc, 9 **challenge clusters** (red circles) on the
inner arc, joined by soft grey curves for every explicit connection.

Plain HTML, CSS and JavaScript. No build step, no dependencies.

## Run it

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000   # then visit http://localhost:8000
```

## Files

| File | What it does |
|---|---|
| `index.html` | Page shell. Loads the font, `styles.css`, `data.js`, `map.js`. |
| `styles.css` | Pill and circle styles (from Figma), edge styling, hover states. |
| `data.js` | **Content**: the pill and circle names and their order, and the connections. |
| `map.js` | **Layout**: places the pills and circles, draws the curves, handles hover. |
| `dock.js` / `dock.css` | Persistent fixed controls: view toggles, persona filter, and legend. |
| `state.js` | Shared dock state and non-default URL query synchronization. |
| `tools/verify.py` | Headless check: no crossing curves, no curve through a node, no overlapping pills. |
| `tools/order-search.cpp` | Optional: re-finds the best order if the connections change. |
| `CLAUDE.md` | Context for a coding agent. Read this first. |
| `docs/SETUP.md` | Step-by-step: GitHub, Vercel, first agent prompts. |

## Design source

Figma file `Vishruth Workspace` (key `yM76sQblURMYhURdp3QGTt`):
- Vision pill: node `791:3873`
- Challenge cluster circle: node `792:3905`

Font is Proxima Nova Semibold 14px, letter-spacing -3%. It is not on Google Fonts, so the
page falls back to Montserrat until you add the real font (see the note at the top of `styles.css`).

## Controls

Hover or tap a pill or circle to highlight its connections and dim the rest. Hover a connector to isolate it and its
two endpoints; tap/click a connector to pin that isolation. Tap again, or tap
the background, to release.

| Input | Result |
|---|---|
| Scroll / trackpad pinch | Zoom at the pointer |
| Drag empty space | Pan the map |
| Double-click / double-tap | Zoom in at the pointer |
| `+` / `-` / `0` | Zoom in / out / fit to screen |
| Arrow keys | Pan |
| Bottom-right buttons | Zoom in, zoom out, or fit to screen |
| Hover a connector | Isolate that connector and its two endpoints; show its label |
| Tap/click a connector | Pin connector isolation; `Esc` or the background clears it |

## Cluster detail prototype

`detail.html` is the static Small Farm Viability detail screen. `components.js` and
`components.css` provide the barrier, proposed/existing solution, and asset nodes;
`detail-data.js` supplies the dummy content. Open `component-gallery.html` to inspect
the components in isolation. Run `python tools/verify-detail.py` for detail layout checks.

Click any challenge cluster on the overview to open `detail.html?cluster=<cluster-id>`. The detail route
uses the explicit overview links for its vision pills; only Small Farm Viability has non-placeholder detail data.

Cluster navigation is now a single-page hash route (`#cluster-<id>`) with a continuous overview-to-detail transition.

## Persistent dock

The bottom dock is mounted once outside both map transforms, so it remains still during pan, zoom, and the overview/detail transition. Map fitting reserves the dock's measured height plus its 24px bottom margin.
