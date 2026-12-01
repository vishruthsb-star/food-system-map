"""List every sampled curve/node collision in the three optional-ring states."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
with sync_playwright() as p:
 b=p.chromium.launch()
 for query in ('?assets=1','?solutions=1','?assets=1&solutions=1'):
  page=b.new_page(viewport={'width':1440,'height':900})
  page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
  page.goto((ROOT/'index.html').as_uri()+query);page.wait_for_function('Object.keys(nodes).length>0');page.wait_for_timeout(300)
  report=page.evaluate("""() => {
   const all=Object.values(nodes), hits=[];
   for(const e of edges){
    const src=nodes[e.v],dst=nodes[e.c],len=e.path.getTotalLength();
    for(const n of all){
     if(n===src||n===dst)continue;
     let best=Infinity,pt=null,at=0;
     for(let i=0;i<=100;i++){
      const t=len*i/100,q=e.path.getPointAtLength(t);
      const dx=Math.abs(q.x-n.x)-n.w/2,dy=Math.abs(q.y-n.y)-n.h/2;
      const clearance=Math.hypot(Math.max(dx,0),Math.max(dy,0))+Math.min(Math.max(dx,dy),0);
      if(clearance<best){best=clearance;pt=q;at=t}
     }
     if(best>=0)continue;
     const p=e.path.getPointAtLength(Math.max(0,at-1)),q=e.path.getPointAtLength(Math.min(len,at+1));
     const neighbours=all.filter(x=>x!==n&&x.kind===n.kind&&Number.isFinite(x.angle)).map(x=>Math.abs(x.angle-n.angle));
     hits.push({edge:[e.v,e.c],block:n.key,rings:[src.kind,dst.kind,n.kind],crossAngle:Math.atan2(q.y-p.y,q.x-p.x)*180/Math.PI,neighbourGap:Math.min(...neighbours),clearance:best,pattern:src.clusterIds?.length>1?'b':'a or c'});
    }
   }
   return {fit:mapView.getState().k,hits};
  }""")
  print(query,report,flush=True);page.close()
 b.close()
