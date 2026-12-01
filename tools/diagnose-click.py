"""Report what receives a real click at every overview cluster centre."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    log, errors = [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ROOT / "index.html").as_uri()); page.wait_for_timeout(500)
    names = page.evaluate("CLUSTERS")
    for index, name in enumerate(names):
        if index:
            page.goto((ROOT / "index.html").as_uri()); page.wait_for_timeout(350)
        if not index: print("overlays", page.evaluate("""() => [...document.querySelectorAll('#dock,.viewport-scroll-indicator,#overview-stage,#detail-layer')].map(e=>({name:e.id||e.className,events:getComputedStyle(e).pointerEvents,rect:e.getBoundingClientRect().toJSON()}))"""))
        report = page.evaluate("""name => { const el=nodes['c:'+name].el,r=el.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
          window.__clickLog=[]; for(const type of ['pointerdown','pointerup','click']) document.addEventListener(type,e=>window.__clickLog.push([type,e.target.className,e.defaultPrevented]),true);
          const top=document.elementFromPoint(x,y); return {x,y,top:top?.className,cluster:el.className,events:getComputedStyle(el).pointerEvents}; }""", name)
        page.mouse.click(report['x'], report['y'])
        page.wait_for_timeout(50)
        report['log'] = page.evaluate("window.__clickLog")
        report['hash'] = page.evaluate("location.hash")
        print(name, report)
    print("console errors", errors)
    browser.close()
