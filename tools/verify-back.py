"""Regression coverage for overview/detail viewport hand-off at 1440x900."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
CHECK="""() => ({
  state:mapView.getState(), mounted:(window.__viewportInstances||[]).filter(v=>v.mounted).length,
  animations:[...document.querySelectorAll('#overview-stage,#viewport,body,html')].flatMap(e=>e.getAnimations()),
  transforms:[...document.querySelectorAll('#overview-stage,#viewport,body,html')].map(e=>({id:e.id,style:e.style.transform,computed:getComputedStyle(e).transform}))
})"""
def exercise(page, index):
  page.locator('.halo[role="button"]').nth(index).click(); page.wait_for_timeout(300)
  page.locator('#back-to-themes').click(); page.wait_for_timeout(300)
  before=page.evaluate('mapView.getState()')
  page.locator('#viewport').dispatch_event('wheel',{'deltaY':-150,'ctrlKey':True,'clientX':720,'clientY':400});page.wait_for_timeout(40)
  assert page.evaluate('mapView.getState().k') != before['k'], 'wheel zoom did not change k'
  before=page.evaluate('mapView.getState()')
  page.locator('#viewport').dispatch_event('wheel',{'deltaY':120,'deltaX':75});page.wait_for_timeout(40)
  after=page.evaluate('mapView.getState()'); assert after['x']!=before['x'] or after['y']!=before['y'], 'wheel did not pan'
  before=page.evaluate('mapView.getState()')
  page.mouse.move(700,500);page.mouse.down();page.mouse.move(820,580);page.mouse.up();page.wait_for_timeout(40)
  after=page.evaluate('mapView.getState()'); assert after['x']!=before['x'] or after['y']!=before['y'], 'drag did not pan'
  page.locator('[data-action="fit"]').click();page.wait_for_timeout(350)
  result=page.evaluate(CHECK); assert result['mounted']==1,result
  assert not result['animations'],result
  assert all(x['computed']=='none' for x in result['transforms'] if x['id']!='overview-stage'),result

with sync_playwright() as p:
  b=p.chromium.launch(); page=b.new_page(viewport={'width':1440,'height':900}); errors=[]
  page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
  page.emulate_media(reduced_motion='reduce');page.goto((ROOT/'index.html').as_uri());page.wait_for_timeout(700)
  ids=page.evaluate('Object.values(CLUSTER_IDS)'); assert len(ids)==9,ids
  for index in range(len(ids)): exercise(page,index)
  for index in range(5): exercise(page,index)
  page.locator('[data-key="showAssets"]').click();page.locator('[data-key="showSolutions"]').click();page.wait_for_timeout(500)
  for index in range(len(ids)): exercise(page,index)
  assert not errors,errors
  print('PASS back-transition',len(ids),'clusters + 5 repeats + toggles');b.close()
