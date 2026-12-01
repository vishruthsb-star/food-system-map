"""Log fit calls and final state for cold loads with delayed font CSS."""
import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
SOURCE=(ROOT/'viewport.js').read_text(encoding='utf-8')
SOURCE=SOURCE.replace('fit(animated=false){','fit(animated=false){(window.fitLog??=[]).push({time:performance.now(),stage:this.stage.id,fonts:document.fonts.status,dock:!!document.querySelector("#dock"),content:this.content(),area:this.area(),before:this.view});')
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in [(1440,900),(1920,1080)]:
        for delay in (0,300,1500):
            for index in range(30):
                context=browser.new_context(viewport={'width':width,'height':height})
                page=context.new_page()
                page.route('**/viewport.js',lambda route:route.fulfill(status=200,content_type='application/javascript',body=SOURCE))
                def fonts(route):
                    time.sleep(delay/1000)
                    route.fulfill(status=200,content_type='text/css',body='')
                page.route('https://fonts.googleapis.com/**',fonts)
                page.goto((ROOT/'index.html').as_uri())
                page.wait_for_function('window.mapView && Object.keys(nodes).length>0')
                page.evaluate('document.fonts.ready')
                page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                print(json.dumps({'size':[width,height],'delay':delay,'load':index,'calls':page.evaluate('window.fitLog||[]'),'final':page.evaluate('mapView.getState()')}),flush=True)
                context.close()
    browser.close()
