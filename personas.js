/* Deterministic persona focus: pick clusters, then propagate through the full graph. */
(() => {
  const hash = text => [...text].reduce((n, ch) => ((n * 31 + ch.charCodeAt(0)) >>> 0), 2166136261);
  const rng = seed => () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = (t + Math.imul(t ^ t >>> 7, 61 | t)) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const pick = (items, count, random) => { const copy = [...items]; for(let i=copy.length-1;i>0;i--){ const j=Math.floor(random()*(i+1)); [copy[i],copy[j]]=[copy[j],copy[i]]; } return copy.slice(0, count); };
  const choices = new Map();
  const clustersFor = (persona, context) => {
    const key = `${context.id}:${persona}`, all = context.clusters || [];
    if (choices.has(key)) return choices.get(key);
    const selected = pick(all, context.kind === 'overview' ? Math.min(4, all.length) : Math.max(1, Math.ceil(all.length / 2)), rng(hash(`${persona}:${context.id}`)));
    choices.set(key, selected); return selected;
  };
  window.getPersonaFocus = (personaId, context) => {
    if (personaId === 'normal') return null;
    const selected = clustersFor(personaId, context);
    const nodes = new Set();
    selected.forEach(cluster => { nodes.add(cluster.id); (cluster.related || []).forEach(id => nodes.add(id)); });
    (context.always || []).forEach(id => nodes.add(id));
    const edges = new Set((context.edges || []).filter(edge => nodes.has(edge.fromId) && nodes.has(edge.toId)).map(edge => edge.id));
    return { nodes, edges, clusters:new Set(selected.map(cluster=>cluster.id)) };
  };
})();
