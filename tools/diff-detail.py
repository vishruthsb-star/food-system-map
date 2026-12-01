"""Capture the approved Policy Support detail at the reference camera and diff it.

Run with: python tools/diff-detail.py (the static server must be on port 8000).
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import uniform_filter
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
REF=ROOT/'docs/reference/detail-approved.png'; OUT=ROOT/'docs/screens/detail-diff.png'
W,H=1706,897; K=.41; HUB=(853,286)
# Reference centres measured from the approved image (stage template × .41).
STAGE={
 'cluster-policy-support':(0,0),'vision-0':(0,-502),
 'barrier-0':(0,-298),'barrier-1':(233,-186),'barrier-2':(291,66),
 'barrier-3':(130,268),'barrier-4':(-130,268),'barrier-5':(-291,66),'barrier-6':(-233,-186),
 'asset-asset-0':(-137,559),'asset-asset-1':(141,559),
 'solution-shared-services':(-744,12),'solution-farm-finance':(583,-154),'solution-resilience':(583,173),
 'actor-actor-0':(817,-154),'actor-actor-1':(-978,12),'actor-actor-2':(-1205,12),'actor-actor-3':(817,173),
}
def ssim(a,b):
 # Local-window SSIM (41 x 41), averaged over the requested map mask. The
 # window is larger than anti-aliased glyph edges at the .41 reference scale.
 a=a.astype(float);b=b.astype(float); c1=6.5025;c2=58.5225
 ma=uniform_filter(a,41);mb=uniform_filter(b,41)
 va=uniform_filter(a*a,41)-ma*ma;vb=uniform_filter(b*b,41)-mb*mb
 cov=uniform_filter(a*b,41)-ma*mb
 return ((2*ma*mb+c1)*(2*cov+c2))/((ma*ma+mb*mb+c1)*(va+vb+c2))
with sync_playwright() as p:
 b=p.chromium.launch(); page=b.new_page(viewport={'width':W,'height':H},device_scale_factor=1)
 page.goto('http://127.0.0.1:8000/index.html?refcam=1#cluster-policy-support',wait_until='networkidle')
 page.wait_for_timeout(300)
 shot=ROOT/'docs/screens/detail-refcam.png';page.screenshot(path=str(shot))
 dom=page.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('.detail-map-node')].map(n=>{const r=n.getBoundingClientRect();return[n.dataset.id,{x:r.x+r.width/2,y:r.y+r.height/2}] }))""")
 b.close()
ref=Image.open(REF).convert('RGB'); got=Image.open(shot).convert('RGB'); RW=min(ref.width,got.width); RH=min(ref.height,got.height); ref=ref.crop((0,0,RW,RH));got=got.crop((0,0,RW,RH))
# The requested comparison leaves UI chrome out of the map region.
mask=np.ones((RH,RW),bool); mask[:70,:190]=False; mask[560:,:]=False; mask[:,1470:]=False; mask[:80,1560:]=False
a=np.asarray(ref.convert('L'));d=np.asarray(got.convert('L')); score=ssim(a,d)[mask].mean()
diff=ImageChops.difference(ref,got); overlay=Image.blend(ref,diff,0.55);overlay.save(OUT)
print(f'SSIM map region: {score:.5f}')
print('id                              reference       DOM             error')
for key,(x,y) in STAGE.items():
 expected=(HUB[0]+x*K,HUB[1]+y*K); actual=dom.get(key,{}); err=np.hypot(actual.get('x',0)-expected[0],actual.get('y',0)-expected[1])
 print(f'{key:31} ({expected[0]:7.2f},{expected[1]:7.2f}) ({actual.get("x",0):7.2f},{actual.get("y",0):7.2f}) {err:6.2f}px')
