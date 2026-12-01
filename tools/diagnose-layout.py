"""Report calculated-versus-rendered overview placement at 1440x900."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
REPORT="""() => {
 const stage=document.querySelector('#overview-stage'), sr=stage.getBoundingClientRect(), v=mapView.getState();
 const stagePoint=r=>({x:(r.left+r.width/2-sr.left)/v.k,y:(r.top+r.height/2-sr.top)/v.k});
 const rule=e=>[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(err){return[]}}).filter(r=>r.style?.position&&e.matches(r.selectorText)).map(r=>({selector:r.selectorText,position:r.style.position}));
 const node=n=>{const r=n.el.getBoundingClientRect(),actual=stagePoint(r),target={x:n.x,y:n.y};return {id:n.key,kind:n.kind,target,actual,error:{x:actual.x-target.x,y:actual.y-target.y},box:{w:n.w,h:n.h},style:{position:getComputedStyle(n.el).position,left:getComputedStyle(n.el).left,top:getComputedStyle(n.el).top,transform:getComputedStyle(n.el).transform,display:getComputedStyle(n.el).display,opacity:getComputedStyle(n.el).opacity,visibility:getComputedStyle(n.el).visibility},wins:rule(n.el),parent:n.el.parentElement?.id,offsetParent:n.el.offsetParent?.id,hidden:r.width===0||r.height===0||getComputedStyle(n.el).opacity==='0'};};
 const optional=Object.values(nodes).filter(n=>['asset','solution','actor'].includes(n.kind));
 return {layout:window.overviewLayout,stage:{W,H,box:sr.toJSON()},fit:mapView.getState(),nodes:optional.map(node),sample:[...optional.slice(0,1),...optional.filter(n=>n.kind!=='asset').slice(0,1)].map(node),sizers:[...document.querySelectorAll('[data-map-sizer],.map-sizer')].map(e=>({visible:!!e.offsetParent,html:e.outerHTML.slice(0,120)})),invisibleTargets:optional.filter(n=>node(n).hidden).map(n=>n.key)};
}"""
with sync_playwright() as p:
 b=p.chromium.launch()
 for width,height in [(1440,900),(1920,1080)]:
  for query in ('','?assets=1','?solutions=1','?assets=1&solutions=1'):
   page=b.new_page(viewport={'width':width,'height':height});page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''))
   page.goto((ROOT/'index.html').as_uri()+query);page.wait_for_timeout(700)
   report=page.evaluate(REPORT);print(width,height,query,report['stage'],report['layout']['clusterRadius'],report['layout']['outerRadius']);print(*report['nodes'],sep='\n');page.close()
 b.close()
