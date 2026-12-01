# Overview layout

The overview is a measured, inside-out semicircle. Vision and challenge-space
angles are immutable; only their radii expand when optional rings are visible.

- Assets are the shared `.asset-node` component, including its 140px halo.
- Proposed solutions and existing actors are the shared 208×46 `.detail-card`
  components (`--proposed` and `--existing`). No overview-specific compact
  component is permitted.
- Each solution and all actors that select it as their first visible solution form a unit. Actors chain
  inward on the solution ray with a 24px measured gap and a straight connector.
- Units are sorted by the circular mean of their linked challenge angles. The
  layout projects targets into an ordered arc sequence and grows the radius
  until the measured cards and their inward chains clear one another by 12px.
- Rings are solution units, assets, challenge spaces, then visions. Every next
  ring starts after the prior outer edge and its required clear corridor.

All dimensions are measured after fonts load. `tools/verify.py` remains the
baseline browser check; run it after changing map geometry or component CSS.
