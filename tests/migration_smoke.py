import json, re, threading, functools, http.server, os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
CANONICAL=json.loads((ROOT/'studio/catalog.json').read_text())['brand']['url']
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
expected={'open-browser','paperfill','passalong','android-assistant'}
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 for width in (320,390,768,1440):
  page=browser.new_page(viewport={'width':width,'height':900})
  page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base+'/')
  assert page.locator('#directory article').count()==0
  assert all(n not in page.locator('body').inner_text() for n in ('Open Browser','DeskLens Browser','PassAlong','PaperFill','Offline Assistant'))
  assert page.locator('link[rel=canonical]').get_attribute('href')==CANONICAL
  assert page.locator('.studio-hero h1').count()==1 and page.locator('.studio-hero a[href^="/work/"]').count()==0
  page.goto(base+'/apps/')
  assert page.locator('#directory article').count()==4
  assert set(page.locator('#directory article').evaluate_all('(els)=>els.map(e=>e.id)'))==expected
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
  assert page.locator('link[rel=canonical]').get_attribute('href')==CANONICAL+'apps/'
  data=json.loads(page.locator('script[type="application/ld+json"]').text_content())
  assert len(data['@graph'][2]['itemListElement'])==4
  for card in expected:
   assert page.locator(f'#{card} a').count()==1
   assert page.locator(f'#{card} a[href="/work/{card}/"]').count()==1
  assert page.locator('#directory a[href^="https://"]').count()==0
  assert page.locator('#directory a[href*="Magic-Apply-Jobs"], #directory a[href*="Gswitch"], #directory a[href*="local-video-studio"], #directory a[href*="manim"]').count()==0
  assert page.locator('[data-slide], #feature-controls').count()==0
  page.goto(base+'/apps/')
  page.locator('#search').fill('paperfill')
  assert page.locator('#directory article:visible').count()==1
  assert page.locator('#paperfill').is_visible()
  page.locator('#search').fill('zz-no-product')
  assert page.locator('#empty').is_visible()
  page.locator('#reset').click()
  assert page.locator('#directory article:visible').count()==4
  page.locator('[data-filter="coming-soon"]').click()
  assert page.locator('#directory article:visible').count()==3
  page.locator('#theme').click()
  assert page.locator('html').get_attribute('data-theme') in ('light','dark')
  page.goto(base+'/goodbyte-studio-site/?utm=legacy#talefm')
  page.wait_for_url(base+'/?utm=legacy#talefm')
  assert page.locator('#talefm').is_visible() and 'archived listing' in page.locator('#talefm').inner_text()
  assert page.locator('#directory article').count()==0
  page.goto(base+'/#open-browser');assert page.locator('#open-browser').is_visible() and page.locator('#open-browser a[href="/work/open-browser/"]').count()==1
  assert not errors,errors
  page.close()
 browser.close()
server.shutdown()
assert (ROOT/'assets/brand-mark.png').read_bytes()==(ROOT/'goodbyte-studio-site/assets/brand-mark.png').read_bytes()
assert (ROOT/'assets/social-preview.png').read_bytes()==(ROOT/'goodbyte-studio-site/assets/social-preview.png').read_bytes()
assert 'Magic-Apply-Jobs' not in (ROOT/'robots.txt').read_text()
print('PASS: four viewport widths, four factual cards, search/filter/reset/theme, legacy query/hash redirect, canonical/JSON-LD, no retired links, exact asset aliases')
