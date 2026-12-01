from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent; out=root/'docs'/'screens'; out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch()
 for size in [(1440,900),(1920,1080)]:
  page=b.new_page(viewport={'width':size[0],'height':size[1]})
  for suffix,name in [('', 'off'),('?assets=1','assets'),('?solutions=1','solutions'),('?assets=1&solutions=1','both')]:
   page.goto((root/'index.html').as_uri()+suffix);page.wait_for_timeout(600)
   print(size,name,page.locator('.overview-node--asset').count(),page.locator('.overview-node--solution').count(),page.locator('.overview-node--actor').count())
   page.screenshot(path=str(out/f'{name}-{size[0]}x{size[1]}.png'))
  page.close()
 b.close()
