"""Headless check: no curve crosses another, no curve passes through another
node, no pills overlap. Run from the repo root:

    pip install playwright && playwright install chromium
    python3 tools/verify.py

Exits non-zero if any check fails. Tries a few fonts so the layout is proven
to hold when the real font (Proxima Nova) renders at different widths.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS = ROOT / "screenshots"
FONTS = [None, "Arial", "Georgia", '"Courier New"']   # None = whatever styles.css says

JS = """() => {
  const bz=(P,t)=>{const u=1-t;return [u*u*u*P[0][0]+3*u*u*t*P[1][0]+3*u*t*t*P[2][0]+t*t*t*P[3][0],u*u*u*P[0][1]+3*u*u*t*P[1][1]+3*u*t*t*P[2][1]+t*t*t*P[3][1]];};
  const S=edges.map(e=>({e,pts:Array.from({length:31},(_,i)=>{const p=e.path.getPointAtLength(e.path.getTotalLength()*i/30);return [p.x,p.y]})}));
  const o=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
  const X=(p1,p2,p3,p4)=>o(p3,p4,p1)*o(p3,p4,p2)<0&&o(p1,p2,p3)*o(p1,p2,p4)<0;
  let cross=0,thru=0,overlap=0;
  for(let i=0;i<S.length;i++){
    for(let j=i+1;j<S.length;j++){
      if(S[i].e.v===S[j].e.v||S[i].e.c===S[j].e.c)continue;
      let hit=false;
      for(let a=0;a<30&&!hit;a++)for(let b=0;b<30;b++)
        if(X(S[i].pts[a],S[i].pts[a+1],S[j].pts[b],S[j].pts[b+1])){hit=true;break;}
      if(hit)cross++;
    }
    for(const k in nodes){
      const n=nodes[k]; if(k===S[i].e.v||k===S[i].e.c)continue;
      if(S[i].pts.some(([x,y])=>n.kind==='c'?Math.hypot(x-n.x,y-n.y)<72:(Math.abs(x-n.x)<n.w/2&&Math.abs(y-n.y)<n.h/2)))thru++;
    }
  }
  const ps=Object.values(nodes).filter(n=>n.kind==='v');
  for(let i=0;i<ps.length;i++)for(let j=i+1;j<ps.length;j++){
    const a=ps[i],b=ps[j];
    if(Math.abs(a.x-b.x)<(a.w+b.w)/2&&Math.abs(a.y-b.y)<(a.h+b.h)/2)overlap++;
  }
  return {edges:edges.length,cross,thru,overlap};
}"""

ok = True
with sync_playwright() as p:
    b = p.chromium.launch()
    for fam in FONTS:
        errors = []
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        # Verification is intentionally self-contained; avoid a blocked Google
        # Fonts request being reported as an application console error.
        pg.route("https://fonts.googleapis.com/**", lambda route: route.fulfill(status=200, content_type="text/css", body=""))
        pg.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        pg.on("pageerror", lambda exc: errors.append(str(exc)))
        pg.goto((ROOT / "index.html").as_uri())
        if fam:
            pg.add_style_tag(content=f".pn, .pill, .halo {{ font-family: {fam} !important; }}")
            pg.evaluate("build()")
        pg.wait_for_timeout(700)
        r = pg.evaluate(JS)
        zoom = pg.evaluate("""() => {
          mapView.fitToScreen(false);
          const px=500, py=360, before=mapView.getState();
          const world={x:(px-before.x)/before.k,y:(py-before.y)/before.k};
          mapView.zoomAt(px,py,1.7); const after=mapView.getState();
          const moved=Math.hypot((px-after.x)/after.k-world.x,(py-after.y)/after.k-world.y);
          mapView.zoomAt(px,py,1e9); const max=mapView.getState().k;
          mapView.zoomAt(px,py,1e-9); const min=mapView.getState().k;
          mapView.fitToScreen(false); const fit=mapView.getState().k;
          return {moved,max,min,fit};
        }""")
        zoom_good = zoom["moved"] < 1 and abs(zoom["min"] - zoom["fit"] * .5) < .01 and abs(zoom["max"] - zoom["fit"] * 4) < .01
        routes_good = True
        if fam is None:
            # Route every cluster through the real DOM click path; the detail view
            # must use the explicit overview links rather than dummy visions.
            last_id = None
            for cluster in pg.evaluate("CLUSTERS"):
                expected_id = pg.evaluate("name => CLUSTER_IDS[name]", cluster)
                last_id = expected_id
                expected_visions = pg.evaluate("name => LINKS.filter(([, c]) => c === name).map(([v]) => v)", cluster)
                pg.evaluate("id => mapTransition.open(id)", expected_id)
                pg.wait_for_timeout(980)
                routed = pg.url.endswith(f"index.html#cluster-{expected_id}")
                hub = pg.locator('[data-id^="cluster-"] .halo__label').text_content() if routed else None
                visions = pg.locator('#detail-stage .pill__label').all_text_contents() if routed else []
                routes_good &= routed and hub == cluster and visions == expected_visions and not errors
                pg.evaluate("mapTransition.close()")
                pg.wait_for_timeout(680)
                routes_good &= pg.url.rstrip('#').endswith("index.html") and not errors
            pg.evaluate("nodes['v:' + VISIONS[0]].el.click()")
            pg.wait_for_timeout(180)
            routes_good &= pg.url.rstrip('#').endswith("index.html") and not errors
        if fam is None:
            SCREENSHOTS.mkdir(exist_ok=True)
            pg.evaluate("mapView.fitToScreen(false)")
            pg.screenshot(path=str(SCREENSHOTS / "map-fit.png"))
            pg.evaluate("""() => {
              const n=nodes['c:Consumer Education & Engagement'], fit=mapView.getState().k;
              mapView.setState({k:fit*3, x:800-n.x*fit*3, y:450-n.y*fit*3});
            }""")
            pg.screenshot(path=str(SCREENSHOTS / "map-consumer-education-3x.png"))
            pg.evaluate("""() => {
              mapView.fitToScreen(false); const s=mapView.getState();
              mapView.setState({k:s.k*.5, x:(1600-W*s.k*.5)/2, y:(900-H*s.k*.5)/2});
            }""")
            pg.screenshot(path=str(SCREENSHOTS / "map-min-zoom.png"))
        good = r["cross"] == 0 and r["thru"] == 0 and r["overlap"] == 0 and zoom_good and routes_good and not errors
        ok &= good
        print(("PASS" if good else "FAIL"), fam or "default font", r, "zoom", zoom, "routes", routes_good, "errors", errors)
        pg.close()
    b.close()
import subprocess
matrix = subprocess.run([sys.executable, str(ROOT/'tools/verify-placement.py')])
personas = subprocess.run([sys.executable, str(ROOT/'tools/verify-personas.py')])
sys.exit(0 if ok and matrix.returncode == 0 and personas.returncode == 0 else 1)
