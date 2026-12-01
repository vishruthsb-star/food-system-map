// Shared, SVG-only edge interaction. Views supply their own visual renderer.
function attachEdgeHover(svgLayer, edges, nodes, options = {}) {
  let active = null, pinned = null, leaveTimer = 0, frame = 0, point = null;
  document.querySelectorAll('.edge-tooltip').forEach(el => el.remove());
  const tooltip = document.createElement('div');
  tooltip.className = 'edge-tooltip'; tooltip.hidden = true; document.body.append(tooltip);
  const label = e => e.loop ? `${e.from} reinforces ${e.to}` : `${e.from} → ${e.to}${e.reason ? ` — ${e.reason}` : ''}`;
  const sample = e => { const n = e.path.getTotalLength(); e.samples = []; for (let i = 0; i <= n; i += 4) e.samples.push(e.path.getPointAtLength(i)); };
  const showTip = (e, x, y) => { tooltip.textContent = label(e); tooltip.hidden = false; const r = tooltip.getBoundingClientRect(), pad = 12; tooltip.style.left = `${Math.max(pad, Math.min(innerWidth-r.width-pad, x+12))}px`; tooltip.style.top = `${Math.max(pad, Math.min(innerHeight-r.height-pad, y+12))}px`; };
  const apply = (e, x, y) => { active = e; options.onHighlight?.(e, new Set([e.fromId, e.toId])); showTip(e, x, y); };
  const clear = () => { if (!active && !pinned) return; active = pinned = null; tooltip.hidden = true; options.onClear?.(); };
  const nearest = (x, y) => {
    const q = svgLayer.createSVGPoint(); q.x=x; q.y=y; const p=q.matrixTransform(svgLayer.getScreenCTM().inverse());
    let best, d=Infinity; edges.forEach(e => e.samples.forEach(s => { const v=(s.x-p.x)**2+(s.y-p.y)**2; if(v<d){d=v;best=e;} })); return best;
  };
  edges.forEach((e, i) => {
    const hit = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    hit.setAttribute('d', e.path.getAttribute('d')); hit.setAttribute('class', 'edge-hit'); hit.setAttribute('fill', 'none');
    hit.setAttribute('tabindex', '0'); hit.setAttribute('role', 'button'); hit.setAttribute('aria-label', `Connection: ${e.from} to ${e.to}`);
    e.hit = hit; svgLayer.append(hit); sample(e);
    hit.addEventListener('pointermove', ev => { if (window.viewportIsDragging || options.isNodePinned?.() || pinned) return; point={x:ev.clientX,y:ev.clientY}; if (!frame) frame=requestAnimationFrame(()=>{frame=0; if(point) apply(nearest(point.x,point.y),point.x,point.y);}); });
    hit.addEventListener('pointerenter', ev => { clearTimeout(leaveTimer); if (!options.isNodePinned?.() && !pinned) apply(nearest(ev.clientX,ev.clientY),ev.clientX,ev.clientY); });
    hit.addEventListener('pointerleave', () => { if (!pinned) leaveTimer=setTimeout(()=>{ if (!pinned) clear(); },80); });
    hit.addEventListener('focus', ev => { if (!options.isNodePinned?.()) apply(e, ev.clientX || innerWidth/2, ev.clientY || innerHeight/2); });
    hit.addEventListener('click', ev => { ev.preventDefault(); ev.stopPropagation(); if (options.isNodePinned?.()) return; pinned = e; apply(e, ev.clientX, ev.clientY); });
    hit.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pinned=e; apply(e, innerWidth/2, innerHeight/2); } });
  });
  window.addEventListener('keydown', ev => { if (ev.key === 'Escape') clear(); });
  document.addEventListener('click', ev => { if (pinned && !ev.target.closest('.edge-hit')) clear(); });
  return { clear, isPinned: () => !!pinned };
}
