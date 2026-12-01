"""Detail geometry checks. Run: python tools/verify-detail.py"""
import sys
from pathlib import Path
import struct, zlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent; ok=True
def png_pixels(data):
 w,h,depth,kind=struct.unpack('>IIBB',data[16:26]); assert depth==8 and kind in (2,6); bpp=4 if kind==6 else 3
 pos=8; raw=b''
 while pos<len(data):
  size=struct.unpack('>I',data[pos:pos+4])[0]; tag=data[pos+4:pos+8]; chunk=data[pos+8:pos+8+size]; pos+=12+size
  if tag==b'IDAT': raw+=chunk
 raw=zlib.decompress(raw); stride=w*bpp; rows=[]; prev=[0]*stride; i=0
 for _ in range(h):
  f=raw[i]; cur=list(raw[i+1:i+1+stride]); i+=stride+1
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); cur[x]=(cur[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
  rows.append(cur);prev=cur
 return w,h,bpp,rows
CHECK=r'''n=>{const labels=Array.from({length:n},(_,i)=>DETAIL_DATA.barriers[i%DETAIL_DATA.barriers.length]),proposed=DETAIL_DATA.proposed.map(p=>({...p,barriers:p.barriers.filter(i=>i<n)})).filter(p=>p.barriers.length);DETAIL_DATA={...DETAIL_DATA,barriers:labels,proposed};buildDetail();const l=detailLayout,ps=l.barriers,rs=ps.map(p=>Math.hypot(p.x-l.hub.x,p.y-l.hub.y)),as=ps.map(p=>Math.atan2(p.y-l.hub.y,p.x-l.hub.x)),gaps=as.map((a,i)=>((as[(i+1)%n]-a+Math.PI*2)%(Math.PI*2))*180/Math.PI),sc=(x,y)=>{const q=detailSvg.createSVGPoint();q.x=x;q.y=y;return q.matrixTransform(detailSvg.getScreenCTM())},ad=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))*180/Math.PI;let arcError=0,arcShort=false;document.querySelectorAll('[data-loop-arc]').forEach(p=>{const a=+p.dataset.start,b=+p.dataset.end,z=l.barriers[+p.dataset.loopArc].a;arcShort||=(b-a)*l.r<40-1e-6;for(let i=0;i<=20;i++){const t=a+(b-a)*i/20;arcError=Math.max(arcError,Math.abs(Math.hypot(D.cx+l.r*Math.cos(z+t)-l.hub.x,D.cy+l.r*Math.sin(z+t)-l.hub.y)-l.r))}});const heads=[...document.querySelectorAll('[data-loop-arrowhead]')].map(h=>{const p=document.querySelector(`[data-loop-arc="${h.dataset.loopArrowhead}"]`),hl=h.getTotalLength(),pl=p.getTotalLength(),tip=h.getPointAtLength(hl/2),end=p.getPointAtLength(pl),before=p.getPointAtLength(pl-1),s=sc(tip.x,tip.y);return{d:Math.hypot(tip.x-end.x,tip.y-end.y),a:ad(Math.atan2(tip.y-before.y,tip.x-before.x),Math.atan2(end.y-before.y,end.x-before.x)),card:!!document.elementFromPoint(s.x,s.y)?.closest('.detail-card'),s}});const lines=[...document.querySelectorAll('[data-structural="vision"],[data-structural="asset"]')].map(p=>{const z=p.getTotalLength(),a=p.getPointAtLength(0),b=p.getPointAtLength(z);let d=0;for(let i=0;i<=20;i++){const q=p.getPointAtLength(z*i/20),t=((q.x-a.x)*(b.x-a.x)+(q.y-a.y)*(b.y-a.y))/((b.x-a.x)**2+(b.y-a.y)**2);d=Math.max(d,Math.hypot(q.x-(a.x+t*(b.x-a.x)),q.y-(a.y+t*(b.y-a.y))))}return{t:p.dataset.structural,d,e:Math.abs(Math.hypot(b.x-l.hub.x,b.y-l.hub.y)-l.discR),a:Math.atan2(a.y-l.hub.y,a.x-l.hub.x)}}),space=t=>{const a=lines.filter(x=>x.t===t).map(x=>x.a).sort((x,y)=>x-y),ds=a.slice(1).map((x,i)=>(x-a[i])*180/Math.PI);return ds.length<2?0:Math.max(...ds)-Math.min(...ds)};return{radius:Math.max(...rs)-Math.min(...rs),angle:Math.max(...gaps)-Math.min(...gaps),arcError,arcShort,heads,lines,vs:space('vision'),xs:space('asset'),bg:getComputedStyle(document.body).backgroundColor}}'''
with sync_playwright() as p:
 b=p.chromium.launch()
 for font in ['Arial','Georgia']:
  for n in [5,7,8,10]:
   page=b.new_page(viewport={'width':1600,'height':1000},device_scale_factor=2); errors=[]; page.on('console',lambda m:errors.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None);page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=''));page.goto((ROOT/'index.html').as_uri()+'#cluster-small-farm-viability');page.add_style_tag(content=f'.pn{{font-family:{font}!important}}');page.evaluate('document.fonts.ready');page.wait_for_timeout(400);r=page.evaluate(CHECK,n);page.wait_for_timeout(350);tips=page.evaluate("""()=>[...document.querySelectorAll('[data-loop-arrowhead]')].map(h=>{const q=h.getPointAtLength(h.getTotalLength()/2),p=detailSvg.createSVGPoint();p.x=q.x;p.y=q.y;const s=p.matrixTransform(detailSvg.getScreenCTM());return{x:s.x,y:s.y}})""");iw,ih,bpp,im=png_pixels(page.screenshot())
   def red(s):
    x,y=map(round,(s['x']*2,s['y']*2));return any(im[j][i*bpp]>80 and im[j][i*bpp+1]<35 and im[j][i*bpp+2]<45 for i in range(max(0,x-12),min(iw,x+13)) for j in range(max(0,y-12),min(ih,y+13)))
   arrows=len(r['heads'])==n and all(h['d']<=2 and h['a']<=5 and not h['card'] and red(tips[i]) for i,h in enumerate(r['heads']));lines=all(x['d']<.5 and x['e']<=.5 for x in r['lines']) and r['vs']<=.5 and r['xs']<=.5
   if font=='Arial' and n==7:(ROOT/'screenshots').mkdir(exist_ok=True);page.screenshot(path=str(ROOT/'screenshots'/'detail.png'))
   button=page.evaluate('''()=>{const b=document.getElementById('back-to-themes'),q=b.getBoundingClientRect(),e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2),hint=document.querySelector('.hint')?getComputedStyle(document.querySelector('.hint')).display:'none';b.click();return{hit:e===b||b.contains(e),hint}}''');page.wait_for_timeout(700);button_good=button['hit'] and button['hint']=='none' and page.evaluate("document.getElementById('detail-layer').hidden")
   good=r['radius']<.5 and r['angle']<.5 and r['arcError']<.5 and not r['arcShort'] and arrows and lines and r['bg']=='rgb(255, 255, 255)' and button_good and not errors;ok&=good;print(('PASS' if good else 'FAIL'),font,n,{'arrows':arrows,'lines':lines,'heads':r['heads'] if not arrows else None},errors);page.close()
 # Drawer interaction and visual-contract checks.
 pg=b.new_page(viewport={'width':1200,'height':800});pg.goto((ROOT/'index.html').as_uri()+'#cluster-small-farm-viability');pg.locator('.detail-node').nth(0).click();pg.wait_for_timeout(350)
 drawer=pg.evaluate("""()=>{const d=document.getElementById('detail-drawer'),h=d.querySelector('.drawer__header'),b=d.querySelector('.drawer__body-region'),x=d.querySelector('.drawer__close').getBoundingClientRect();b.scrollTop=500;return{r:d.getBoundingClientRect(),h:h.getBoundingClientRect(),scroll:b.scrollTop,overflow:b.scrollHeight>b.clientHeight,hit:document.elementFromPoint(x.left+x.width/2,x.top+x.height/2)===d.querySelector('.drawer__close')}}""")
 pg.screenshot(path=str(ROOT/'screenshots'/'detail-drawer-top.png'));pg.evaluate("document.querySelector('.drawer__body-region').scrollTop=9999");pg.screenshot(path=str(ROOT/'screenshots'/'detail-drawer-bottom.png'))
 before=pg.evaluate("document.querySelector('.drawer__body-region').scrollTop");pg.locator('.detail-node').nth(1).click();after=pg.evaluate("document.querySelector('.drawer__body-region').scrollTop")
 pg.keyboard.press('Escape');esc_closed=not pg.evaluate('Drawer.isOpen()');pg.locator('.detail-node').nth(0).click();pg.locator('.drawer__close').click();x_closed=not pg.evaluate('Drawer.isOpen()');pg.locator('.detail-node').nth(0).click();pg.mouse.click(30,500);bg_closed=not pg.evaluate('Drawer.isOpen()');pg.locator('.detail-node').nth(0).click();pg.mouse.move(30,500);pg.mouse.down();pg.mouse.move(50,500);pg.mouse.up();drag_open=pg.evaluate('Drawer.isOpen()');pg.evaluate('Drawer.close()')
 drawer_good=drawer['r']['width']==422 and drawer['r']['right']==1200 and drawer['r']['height']==800 and drawer['h']['height']==49 and drawer['scroll']==500 and drawer['overflow'] and drawer['hit'] and before>0 and after==0 and esc_closed and x_closed and bg_closed and drag_open
 ok&=drawer_good;print(('PASS' if drawer_good else 'FAIL'),'drawer',drawer);pg.close()
 # The drawer overlays the dock without causing any dock layout or interaction changes.
 for width,height in [(1440,900),(1920,1080)]:
  pg=b.new_page(viewport={'width':width,'height':height});pg.goto((ROOT/'index.html').as_uri()+'#cluster-small-farm-viability');pg.wait_for_timeout(250)
  before=pg.evaluate("""()=>{const box=e=>e.getBoundingClientRect().toJSON(),dock=document.getElementById('dock');return{legend:box(dock.querySelector('[data-dock-part=legend]')),filter:box(dock.querySelector('[data-dock-part=filter]')),toggles:box(dock.querySelector('[data-dock-part=toggles]'))}}""")
  pg.locator('.detail-node').nth(0).click();pg.wait_for_timeout(350)
  overlay=pg.evaluate("""()=>{const box=e=>e.getBoundingClientRect().toJSON(),dock=document.getElementById('dock'),legend=dock.querySelector('[data-dock-part=legend]'),drawer=document.getElementById('detail-drawer'),r=legend.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return{legend:box(legend),filter:box(dock.querySelector('[data-dock-part=filter]')),toggles:box(dock.querySelector('[data-dock-part=toggles]')),hit:hit===drawer||drawer.contains(hit),z:+getComputedStyle(drawer).zIndex>+getComputedStyle(dock).zIndex,drawer:box(drawer)}}""")
  view_before=pg.evaluate("()=>({...detailViewport.view})");pg.mouse.move(width-200,height/2);pg.mouse.wheel(0,120);pg.mouse.down();pg.mouse.move(width-160,height/2+30);pg.mouse.up();pg.wait_for_timeout(100)
  input_good=pg.evaluate("v=>Object.entries(v).every(([k,x])=>Math.abs(detailViewport.view[k]-x)<.01)",view_before)
  pg.locator('.drawer__close').click();pg.wait_for_timeout(250)
  restored=pg.evaluate("""()=>{const legend=document.querySelector('[data-dock-part=legend]'),r=legend.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return{legend:r.toJSON(),hit:hit===legend||legend.contains(hit)}}""")
  same=lambda a,c:all(abs(a[k]-c[k])<.01 for k in ['x','y','width','height'])
  overlay_good=same(before['legend'],overlay['legend']) and same(before['filter'],overlay['filter']) and same(before['toggles'],overlay['toggles']) and overlay['hit'] and overlay['z'] and input_good and same(before['legend'],restored['legend']) and restored['hit']
  ok&=overlay_good;print(('PASS' if overlay_good else 'FAIL'),'drawer overlays dock',f'{width}x{height}',{'hit':overlay['hit'],'z':overlay['z']});pg.close()
 pg=b.new_page(viewport={'width':1000,'height':800});pg.goto((ROOT/'index.html').as_uri()+'#cluster-small-farm-viability');pg.wait_for_timeout(250);pg.locator('.detail-node').nth(0).click();pg.wait_for_timeout(350)
 collapsed_good=pg.evaluate("""()=>{const drawer=document.getElementById('detail-drawer'),pill=document.querySelector('.dock-legend-pill'),r=pill.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return (hit===drawer||drawer.contains(hit))&&+getComputedStyle(drawer).zIndex>+getComputedStyle(document.getElementById('dock')).zIndex}""")
 ok&=collapsed_good;print(('PASS' if collapsed_good else 'FAIL'),'drawer overlays collapsed legend');pg.goto((ROOT/'component-gallery.html').as_uri());pg.screenshot(path=str(ROOT/'screenshots'/'component-gallery.png'));pg.close();b.close()
sys.exit(0 if ok else 1)
