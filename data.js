// ── Data ────────────────────────────────────────────────────────────────
// Order found by search: with evenly spaced pills and circles, every explicit
// connection is short and none of the curves cross or touch another node.
// Pills are numbered 1–13 in this order; circles run left → right.
const VISIONS = [
  "Viable Small Farms",
  "Stronger Institutional Support",
  "Connecting People to Local Food",
  "More Local and Native Food",
  "Affordable, Diverse Local Food",
  "A Connected Food Network",
  "Lasting Government Support",
  "Land for Growing Food",
  "Nourishing Food for Everyone",
  "Stronger Communities Through Food",
  "A Caring Relationship with Nature",
  "Growing and Gathering Your Own Food",
  "A Thriving Local Food Economy"
];
const CLUSTERS = [
  "Small Farm Viability",
  "Fit-for-Purpose Funding",
  "Consumer Education & Engagement",
  "Coordination, Trust & Shared Capacity",
  "Policy Support",
  "Secure Land Access",
  "Community Food Access & Health",
  "Building Capacity for Self-Sufficiency",
  "The Missing Middle"
];
const CLUSTER_IDS = {
  "Policy Support": "policy-support", "Fit-for-Purpose Funding": "fit-for-purpose-funding",
  "Coordination, Trust & Shared Capacity": "coordination-trust-shared-capacity", "Secure Land Access": "secure-land-access",
  "Small Farm Viability": "small-farm-viability", "The Missing Middle": "the-missing-middle",
  "Community Food Access & Health": "community-food-access-health", "Consumer Education & Engagement": "consumer-education-engagement",
  "Building Capacity for Self-Sufficiency": "building-capacity-self-sufficiency"
};
// [vision, cluster, type, why]
const LINKS = [
  ["A Connected Food Network","Coordination, Trust & Shared Capacity","E","The vision appears on this cluster’s poster."],
  ["Lasting Government Support","Policy Support","E","The vision appears on this cluster’s poster."],
  ["Stronger Institutional Support","Fit-for-Purpose Funding","E","The vision appears on this cluster’s poster."],
  ["A Thriving Local Food Economy","The Missing Middle","E","The vision appears on this cluster’s poster."],
  ["Land for Growing Food","Secure Land Access","E","The vision appears on this cluster’s poster."],
  ["Viable Small Farms","Small Farm Viability","E","The vision appears on this cluster’s poster."],
  ["Nourishing Food for Everyone","Community Food Access & Health","E","The vision appears on this cluster’s poster."],
  ["Stronger Communities Through Food","Community Food Access & Health","E","The vision appears on this cluster’s poster."],
  ["A Caring Relationship with Nature","Community Food Access & Health","E","The vision appears on this cluster’s poster."],
  ["A Caring Relationship with Nature","Building Capacity for Self-Sufficiency","E","The same vision also appears on this cluster’s poster."],
  ["Connecting People to Local Food","Consumer Education & Engagement","E","The vision appears on this cluster’s poster."],
  ["More Local and Native Food","Consumer Education & Engagement","E","The vision appears on this cluster’s poster."],
  ["Affordable, Diverse Local Food","Consumer Education & Engagement","E","The vision appears on this cluster’s poster."],
  ["Growing and Gathering Your Own Food","Building Capacity for Self-Sufficiency","E","The vision appears on this cluster’s poster."]
];
