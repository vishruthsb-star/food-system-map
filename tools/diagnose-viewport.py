"""Print viewport mounting, event delivery, camera, and overlay diagnostics."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
WAIT="new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
JS="""() => {
 const v=document.querySelector('#viewport'), points=[[120,120],[720,120],[1320,120],[120,450],[720,450],[1320,450],[120,780],[720,780],[1320,780]];
 const full=[...document.querySelectorAll('#dock,#detail-drawer,.layout-debug,.viewport-scroll-indicator,#map-controls,#detail-layer,#overview-stage,.map-sizer')].map(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return {node:e.id||e.className,pointerEvents:s.pointerEvents,position:s.position,z:s.zIndex,box:[r.x,r.y,r.width,r.height]}});
 return {health:window.__viewportHealth,instances:window.__viewportInstances.map(x=>({mounted:x.mounted,frame:!!x.frame,pending:!!x.pending,view:x.view,fit:x.fitScale,bounds:x.content(),limits:x.limits()})), points:points.map(([x,y])=>({x,y,target:document.elementFromPoint(x,y)?.id||document.elementFromPoint(x,y)?.className})),full};
}"""
with sync_playwright() as p:
 b=p.chromium.launch(); page=b.new_page(viewport={'width':1440,'height':900}); page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body='')); errors=[]
 page.on('console',lambda m: errors.append('console.error '+m.text) if m.type=='error' else None)
 page.on('pageerror',lambda e: errors.append('pageerror '+str(e)))
 page.goto((ROOT/'index.html').as_uri()); page.wait_for_function('window.__viewportHealth'); page.evaluate(WAIT)
 print('OVERVIEW',page.evaluate(JS)); page.locator('#viewport').dispatch_event('wheel',{'deltaY':100}); page.mouse.move(600,400);page.mouse.down();page.mouse.move(660,440);page.mouse.up();page.evaluate(WAIT);print('AFTER INPUT',page.evaluate('window.__viewportHealth'))
 page.evaluate("mapTransition.open(Object.values(CLUSTER_IDS)[0])");page.wait_for_function("!document.querySelector('#detail-layer').hidden && !mapTransition.isAnimating()");page.evaluate(WAIT);print('DETAIL',page.evaluate(JS));print('ERRORS',errors);b.close()
