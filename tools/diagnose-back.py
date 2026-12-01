"""Capture the overview/detail viewport hand-off at 1440x900."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SNAP = """() => {
  const v = window.overviewViewport, d = window.detailViewport;
  const box = e => e ? e.getBoundingClientRect().toJSON() : null;
  const styles = e => e ? { id:e.id || e.className, style:e.getAttribute('style'),
    transform:getComputedStyle(e).transform, transition:getComputedStyle(e).transition,
    animations:e.getAnimations().map(a=>({play:a.playState, name:a.animationName})) } : null;
  const path = e => { const out=[]; for(;e;e=e.parentElement) out.push(styles(e)); return out; };
  const limits = x => x ? x.limits() : null;
  const bounds = x => x ? { area:x.area(), content:x.content(), limits:limits(x) } : null;
  return { overview: v && { state:v.view, bounds:bounds(v), mounted:v.mounted },
    detail: d && { state:d.view, bounds:bounds(d), mounted:d.mounted },
    stage: path(document.querySelector('#overview-stage')),
    detailStage: path(document.querySelector('#detail-stage')),
    instances: window.CanvasViewport && window.__viewportInstances?.length,
    contentBox: box(document.querySelector('#overview-stage')) };
}"""

with sync_playwright() as p:
  browser = p.chromium.launch()
  page = browser.new_page(viewport={"width":1440,"height":900})
  page.on('console', lambda m: print('CONSOLE', m.type, m.text, m.location) if m.type == 'error' else None)
  page.on('pageerror', lambda e: print('PAGEERROR', repr(e)))
  page.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
  page.goto((ROOT/'index.html').as_uri()); page.wait_for_timeout(700)
  print('FIRST', page.evaluate(SNAP))
  page.locator('.halo[role=button]').first.click(); page.wait_for_timeout(1100)
  print('ENTERED', page.evaluate(SNAP))
  page.locator('#back-to-themes').click(); page.wait_for_timeout(800)
  print('BACK', page.evaluate(SNAP))
  browser.close()
