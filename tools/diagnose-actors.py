from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch();page=b.new_page(viewport={'width':1440,'height':900})
 page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
 page.goto((Path(__file__).resolve().parent.parent/'index.html').as_uri()+'?solutions=1');page.wait_for_timeout(700)
 print(page.evaluate('''() => Object.values(nodes).filter(n=>n.kind==='actor').map(n=>{const u=overviewLayout.solutionRing.items.find(u=>u.chain.includes(n));return {id:n.item.id,solutions:n.item.solutions.map(id=>({id,exists:SOLUTIONS.some(s=>s.id===id),visible:!!nodes['solution:'+id],position:nodes['solution:'+id]&&{x:nodes['solution:'+id].x,y:nodes['solution:'+id].y,cx:nodes['solution:'+id].cx,cy:nodes['solution:'+id].cy}})),size:{w:n.w,h:n.h},cacheKey:n.cacheKey,atPlacement:n.placement,angle:u?.angle,ray:u&&polar(1,u.angle),extent:u&&overviewRingLayout.radial(n,u.angle),radius:n.radius,cx:n.cx,cy:n.cy,x:n.x,y:n.y,firstBad:!Number.isFinite(n.cx)?'placement produced x/y but bounds reads cx/cy':null}})'''))
 b.close()
