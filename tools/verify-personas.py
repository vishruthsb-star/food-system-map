"""Persona placeholder interaction coverage. Run: python tools/verify-personas.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent; SHOTS=ROOT/'screenshots'; SHOTS.mkdir(exist_ok=True)
def snapshot(page):
 return page.evaluate("""()=>({
  view:mapView.getState(), positions:Object.values(nodes).map(n=>[n.key,n.x,n.y]),
  nodes:Object.values(nodes).map(n=>[n.key,n.wrap.classList.contains('persona-dim'),getComputedStyle(n.wrap).opacity]),
  edges:edges.map((e,i)=>[i,e.path.classList.contains('persona-dim'),e.fromId,e.toId,getComputedStyle(e.path).opacity])
 })""")
with sync_playwright() as p:
 b=p.chromium.launch(); page=b.new_page(viewport={'width':1440,'height':900}); errors=[]
 page.on('pageerror',lambda e:errors.append(str(e))); page.on('console',lambda m:errors.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
 page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
 page.goto((ROOT/'index.html').as_uri());page.wait_for_function('Object.keys(nodes).length>0')
 base=snapshot(page); assert all(not d and float(o)==1 for _,d,o in base['nodes']) and all(not d and float(o)==1 for _,d,_,_,o in base['edges'])
 highlighted={}
 for persona in ['policy','farmer','researcher','community']:
  page.evaluate('(x)=>mapState.set({viewAs:x})',persona);page.wait_for_timeout(400); s=snapshot(page)
  bright={k for k,d,_ in s['nodes'] if not d}; dim={k for k,d,o in s['nodes'] if d and float(o)<=.25}; assert bright and dim,(persona,s)
  assert s['positions']==base['positions'] and s['view']==base['view'],persona
  for i,d,a,z,o in s['edges']:
   if not d: assert a in bright and z in bright,(persona,i,a,z)
  highlighted[persona]=bright
 assert all(highlighted[a]!=highlighted[b] for a in highlighted for b in highlighted if a!=b)
 page.evaluate("mapState.set({viewAs:'policy'})");page.wait_for_timeout(400); assert snapshot(page)['nodes'] and {k for k,d,_ in snapshot(page)['nodes'] if not d}==highlighted['policy']
 # Dimmed clusters retain click behavior; hover restores persona dimming.
 dim_cluster=page.evaluate("()=>Object.values(nodes).find(n=>n.kind==='cluster'&&n.wrap.classList.contains('persona-dim')).key")
 page.locator(f'[data-id="{dim_cluster}"] .halo').click();page.wait_for_timeout(1000);assert not page.locator('#detail-layer').get_attribute('hidden')
 assert page.evaluate("()=>document.querySelector('#detail-stage').dataset.focus==='policy'")
 page.screenshot(path=str(SHOTS/'persona-detail-policy.png'));page.locator('#back-to-themes').click();page.wait_for_timeout(800)
 page.evaluate("mapState.set({viewAs:'policy',showAssets:true,showSolutions:true})");page.wait_for_timeout(700);page.screenshot(path=str(SHOTS/'persona-policy.png'))
 page.evaluate("mapState.set({viewAs:'farmer'})");page.wait_for_timeout(400);page.screenshot(path=str(SHOTS/'persona-farmer.png'))
 for persona in ['policy','farmer','researcher','community']:
  for assets,solutions in [(False,False),(True,False),(False,True),(True,True)]:
   page.evaluate('([p,a,s])=>mapState.set({viewAs:p,showAssets:a,showSolutions:s})',[persona,assets,solutions]);page.wait_for_timeout(350);assert not errors,errors
 print('PASS personas', {k:len(v) for k,v in highlighted.items()}, 'screenshots', SHOTS)
 b.close()
