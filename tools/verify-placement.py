from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
GEOMETRY="""() => {
 const ns=Object.values(nodes), problems=[];
 for(let i=0;i<ns.length;i++)for(const b of ns.slice(i+1)){
   const a=ns[i],round=n=>['cluster','asset'].includes(n.kind);
   const dx=Math.abs(a.x-b.x),dy=Math.abs(a.y-b.y);
   const gap=Math.hypot(Math.max(0,dx-(round(a)?0:a.w/2)-(round(b)?0:b.w/2)),Math.max(0,dy-(round(a)?0:a.h/2)-(round(b)?0:b.h/2)))-(round(a)?a.w/2:0)-(round(b)?b.w/2:0);
   if(gap<11.99)problems.push(['clearance',a.key,b.key,gap]);
 }
 const segments=[],cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
 for(const e of edges){
   const p=e.path,len=p.getTotalLength(),nsrc=nodes[e.v],ndst=nodes[e.c];
   for(const [t,n] of [[0,nsrc],[len,ndst]]){
     const pt=p.getPointAtLength(t),dx=Math.abs(pt.x-n.x)-n.w/2,dy=Math.abs(pt.y-n.y)-n.h/2;
     const error=n.kind==='cluster'?Math.abs(Math.hypot(pt.x-n.x,pt.y-n.y)-n.w/2):Math.abs(Math.max(dx,dy));
     if(error>2)problems.push(['endpoint',n.key,error]);
   }
   for(let t=0;t<=len;t+=2){
     const q=p.getPointAtLength(t);
     if(ns.some(n=>n!==nsrc&&n!==ndst&&Math.abs(q.x-n.x)<n.w/2&&Math.abs(q.y-n.y)<n.h/2)){problems.push(['pass-through',e.v,e.c]);break}
   }
   e.points.slice(1).forEach((q,i)=>segments.push([e,e.points[i],q]));
 }
 let crossings=0;
 segments.forEach(([e,a,b],i)=>segments.slice(i+1).forEach(([f,c,d])=>{
   if(e!==f&&cross(a,b,c)*cross(a,b,d)<0&&cross(c,d,a)*cross(c,d,b)<0)crossings++;
 }));
 for(const unit of overviewLayout.solutionRing.items)unit.chain.slice(1).forEach((a,i)=>{
   const prev=unit.chain[i];if(Math.abs(Math.hypot(prev.x-a.x,prev.y-a.y)-prev.extent-a.extent-24)>.01)problems.push(['actor gap',a.key]);
 });
 return {problems,crossings};
}"""
with sync_playwright() as p:
 b=p.chromium.launch()
 for width,height in [(1440,900),(1920,1080)]:
  previous=(0,0)
  for query in ['', '?assets=1','?solutions=1','?assets=1&solutions=1']:
   page=b.new_page(viewport={'width':width,'height':height});page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
   page.goto((ROOT/'index.html').as_uri());page.wait_for_function('Object.keys(nodes).length>0');
   for flag,key in [('assets','showAssets'),('solutions','showSolutions')]:
    if flag in query:page.locator('[data-key='+key+']').click()
   page.wait_for_timeout(650)
   result=page.evaluate('''()=>{const v=mapView.getState(),r=stage.getBoundingClientRect(),ns=Object.values(nodes);return {finite:[W,H,...ns.flatMap(n=>[n.x,n.y,n.w,n.h])].every(Number.isFinite),error:Math.max(...ns.map(n=>{const b=n.el.getBoundingClientRect();return Math.hypot((b.x+b.width/2-r.x)/v.k-n.x,(b.y+b.height/2-r.y)/v.k-n.y)})),sizers:document.querySelectorAll('.map-sizer').length,actors:ns.filter(n=>n.kind==='actor').length,radii:[overviewLayout.clusterRadius,overviewLayout.outerRadius]}}''')
   print(width,height,query,result,flush=True);assert result['finite'] and result['error']<1 and result['sizers']==0
   assert all(a>b for a,b in zip(result['radii'],previous));previous=result['radii'];assert result['actors']==(18 if 'solutions' in query else 0)
   assert page.evaluate("Object.values(nodes).every(n=>[n.wrap,n.el].every(e=>getComputedStyle(e).opacity==='1'&&getComputedStyle(e).visibility==='visible'))")
   if width==1440 and query in ['?assets=1','?solutions=1']:
    (ROOT/'docs/screens').mkdir(parents=True,exist_ok=True);page.screenshot(path=str(ROOT/'docs/screens'/('assets.png' if 'assets' in query else 'solutions.png')))
    page.goto((ROOT/'index.html').as_uri()+query+'&debug=1');page.locator('.layout-debug rect').first.wait_for(state='attached');page.screenshot(path=str(ROOT/'docs/screens'/('assets-debug.png' if 'assets' in query else 'solutions-debug.png')))
   geometry=page.evaluate(GEOMETRY);print(geometry,flush=True);assert not geometry['problems']
   page.close()
 b.close()
