"""Exercise overview viewport gestures after each layout and detail transition."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
WAIT="new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"

def frames(page):
    page.evaluate(WAIT)

def state(page):
    return page.evaluate("mapView.getState()")

def check(page, label):
    page.evaluate("mapView.fitToScreen(); mapView.zoomAt(720,400,2)")
    before=state(page)
    page.locator('#viewport').dispatch_event('wheel',{'deltaY':100})
    frames(page)
    after=state(page)
    assert after['y']!=before['y'],(label,'wheel',before,after)
    page.locator('#viewport').dispatch_event('wheel',{'deltaY':80,'shiftKey':True})
    frames(page)
    moved=state(page)
    assert moved['x']!=after['x'] and moved['y']==after['y'],(label,'shift wheel',after,moved)
    before=moved
    page.locator('#viewport').dispatch_event('wheel',{'deltaY':-25,'ctrlKey':True,'clientX':720,'clientY':400})
    frames(page)
    after=state(page)
    assert after['k']!=before['k'],(label,'zoom',before,after)
    for axis,point in [('x',720),('y',400)]:
        assert abs((point-before[axis])/before['k']-(point-after[axis])/after['k'])*after['k']<1,(label,'anchor',before,after)
    page.mouse.move(700,450);page.mouse.down();page.mouse.move(780,510,steps=4);page.mouse.up();frames(page)
    dragged=state(page)
    assert dragged['x']!=after['x'] and dragged['y']!=after['y'],(label,'drag',after,dragged)
    page.keyboard.press('+'); assert state(page)['k']>dragged['k'],label
    page.keyboard.press('-')
    page.locator('[data-action=fit]').click();frames(page)
    fitted=state(page)
    assert abs(fitted['k']-page.evaluate('overviewViewport.fitScale'))<1e-6,label
    print('PASS',label,flush=True)

with sync_playwright() as p:
    b=p.chromium.launch()
    page=b.new_page(viewport={'width':1440,'height':900})
    page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
    page.goto((ROOT/'index.html').as_uri())
    page.wait_for_function('Object.keys(nodes).length>0')
    for assets,solutions in [(False,False),(True,False),(False,True),(True,True)]:
        page.evaluate('([a,s])=>mapState.set({showAssets:a,showSolutions:s})',[assets,solutions])
        page.wait_for_function('([a,s])=>Boolean(nodes["asset:"+ASSETS[0].id])===a && Boolean(nodes["solution:"+SOLUTIONS[0].id])===s',arg=[assets,solutions])
        check(page,f'assets={assets} solutions={solutions}')
    page.evaluate("mapTransition.open(Object.values(CLUSTER_IDS)[0])")
    page.wait_for_function("!document.querySelector('#detail-layer').hidden && !mapTransition.isAnimating()")
    page.evaluate('mapTransition.close()')
    page.wait_for_function("document.querySelector('#detail-layer').hidden && !mapTransition.isAnimating()")
    check(page,'after back')
    b.close()
