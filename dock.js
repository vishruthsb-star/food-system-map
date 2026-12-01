/* One persistent fixed UI layer, shared by overview and cluster detail views. */
window.mapDock = (() => {
  const personas = [['normal','Normal View'],['policy','Policy Maker'],['farmer','Farmer or Grower'],['researcher','Researcher'],['community','Community Member']];
  let dock;
  const icon = (name) => ({ error: '<path d="M480-280q17 0 28.5-11.5T520-320q0-17-11.5-28.5T480-360q-17 0-28.5 11.5T440-320q0 17 11.5 28.5T480-280Zm-40-120h80v-240h-80v240Zm40 320q-83 0-156-31.5T197-197q-54-54-85.5-127T80-480q0-83 31.5-156T197-763q54-54 127-85.5T480-880q83 0 156 31.5T763-763q54 54 85.5 127T880-480q0 83-31.5 156T763-197q-54 54-127 85.5T480-80Z"/>', sprout: '<path d="M480-80q-33 0-56.5-23.5T400-160v-103q-77-14-128.5-75.5T220-480v-40h40q69 0 121.5 42.5T440-372v-108q0-83 58.5-141.5T640-680h40v40q0 83-58.5 141.5T480-440v280h160v80H480Z"/>', verified: '<path d="m438-240 226-226-56-56-170 170-86-86-56 56 142 142ZM480-80 280-180v-180q0-83 58.5-141.5T480-560q83 0 141.5 58.5T680-360v180L480-80Zm0-89 120-60v-131q0-50-35-85t-85-35q-50 0-85 35t-35 85v131l120 60Z"/>' }[name]);
  const marker = (kind, text) => `<div class="legend-row"><span class="legend-marker legend-marker--${kind}">${kind === 'vision' ? '<span class="legend-badge">1</span>' : kind === 'challenge' ? '<span></span>' : kind === 'barrier' || kind === 'proposed' || kind === 'existing' ? `<svg viewBox="0 -960 960 960" aria-hidden="true">${icon(kind === 'proposed' ? 'sprout' : kind === 'existing' ? 'verified' : 'error')}</svg>` : '<span></span>'}</span><span>${text}</span></div>`;
  const build = () => {
    if (dock) return dock;
    dock = document.createElement('div'); dock.id = 'dock';
    dock.innerHTML = `<div class="dock-toggles" data-dock-part="toggles"><button class="dock-toggle pn" type="button" role="switch" aria-checked="false" data-key="showAssets">View Assets<i></i></button><button class="dock-toggle pn" type="button" role="switch" aria-checked="false" data-key="showSolutions">View Solutions<i></i></button></div><section class="dock-filter" data-dock-part="filter" aria-label="Explore the map as a"><p class="pn">Explore the map as a:</p><div class="dock-filter__row" role="radiogroup">${personas.map(([key,label]) => `<button class="dock-persona pn" type="button" role="radio" aria-checked="${key==='normal'}" data-persona="${key}">${label}</button>`).join('')}</div></section><div class="dock-legend-wrap"><button class="dock-legend-pill pn" type="button" aria-expanded="false">Legend</button><section class="dock-legend" data-dock-part="legend" role="img" aria-label="Legend">${marker('vision','Vision')}${marker('challenge','Challenge Space')}${marker('barrier','Barrier')}${marker('proposed','Proposed Solution')}${marker('existing','Existing Actors')}${marker('asset','Assets')}</section></div>`;
    document.getElementById('viewport').append(dock);
    dock.addEventListener('wheel', e => e.stopPropagation(), { passive: true });
    dock.addEventListener('pointerdown', e => e.stopPropagation());
    dock.querySelectorAll('.dock-toggle').forEach(button => button.addEventListener('click', () => mapState.set({ [button.dataset.key]: !mapState.get()[button.dataset.key] })));
    const choose = key => { if (mapState.get().viewAs !== key) mapState.set({ viewAs: key }); };
    dock.querySelectorAll('.dock-persona').forEach((button, index, all) => { button.addEventListener('click', () => choose(button.dataset.persona)); button.addEventListener('keydown', e => { if (!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)) return; e.preventDefault(); const next = (index + (e.key==='ArrowLeft'||e.key==='ArrowUp' ? -1 : 1) + all.length) % all.length; all[next].focus(); choose(all[next].dataset.persona); }); });
    const legendButton = dock.querySelector('.dock-legend-pill'); legendButton.addEventListener('click', () => { const open = dock.classList.toggle('legend-open'); legendButton.setAttribute('aria-expanded', open); });
    mapState.subscribe(render); render(mapState.get());
    return dock;
  };
  const render = state => { if (!dock) return; dock.querySelectorAll('.dock-toggle').forEach(b => b.setAttribute('aria-checked', String(state[b.dataset.key]))); dock.querySelectorAll('.dock-persona').forEach(b => b.setAttribute('aria-checked', String(state.viewAs === b.dataset.persona))); };
  const getReservedHeight = () => { const el = build(); const parts = [...el.querySelectorAll('[data-dock-part=toggles],[data-dock-part=filter]')].filter(node => getComputedStyle(node).display !== 'none'); const top = Math.min(...parts.map(node => node.getBoundingClientRect().top)); return Number.isFinite(top) ? Math.max(0, innerHeight - 24 - top) : 0; };
  document.addEventListener('DOMContentLoaded', build);
  return { build, getReservedHeight };
})();
