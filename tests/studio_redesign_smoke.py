import json,os,threading,functools,http.server,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'studio/catalog.json').read_text()); base_url=D['brand']['url']; product_ids={p['id'] for p in D['products']}
paths=[x[0].text.removeprefix(base_url) for x in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(paths)==33 and len(set(paths))==33
def localfile(path):
 p=ROOT/unquote(path).lstrip('/')
 return p/'index.html' if p.is_dir() or path.endswith('/') else p
class Links(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.href=[];self.titles=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:assert a['id'] not in self.ids,a['id'];self.ids.add(a['id'])
  if tag=='h1':self.titles+=1
  for k in ('href','src'):
   if k in a:self.href.append(a[k])
for path in paths+['404.html']:
 f=localfile('/'+path);p=Links();p.feed(f.read_text());assert p.titles==1,path
 for raw in p.href:
  u=urlsplit(raw)
  if not u.scheme and not u.netloc:
   if u.path:assert u.path.startswith('/') and localfile(u.path).is_file(),(path,raw)
   if u.fragment:
    dest=Links();dest.feed(localfile(u.path or '/'+path).read_text());assert u.fragment in dest.ids,(path,raw)
 assert 'https://anycommand.io' not in f.read_text()
class S(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
shots=os.environ.get('STUDIO_SCREENSHOTS')
if shots:Path(shots).mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 for width in [320,390,768,1440,1920]:
  context=browser.new_context(viewport={'width':width,'height':900},device_scale_factor=1);page=context.new_page();errors=[];external=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else (external.append(r.request.url),r.abort()))
  for path in paths+['404.html']:
   resp=page.goto(origin+'/'+path);assert resp.status==200,(path,resp.status)
   page.evaluate('document.fonts.ready');page.wait_for_function("Array.from(document.images).filter(i=>!i.closest('[hidden]')&&i.loading!=='lazy').every(i=>i.complete&&i.naturalWidth>0)")
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,path)
   assert page.locator('h1').count()==1,(width,path)
   footer=page.locator('.site-footer')
   assert footer.locator('.footer-group h2').all_text_contents()==['Studio & apps','Help & trust'],(width,path)
   assert footer.locator('.footer-links a').count()==10 and footer.locator('.footer-email').count()==1 and footer.locator('.play-profile-link').count()==1
   assert footer.locator('.footer-top').get_attribute('href')=='#top'
   assert footer.locator('.footer-cta').get_attribute('href')=='/contact/'
   assert footer.locator('.footer-ornament').count()==1
   assert footer.locator('.footer-group ul').evaluate_all("els=>els.every(e=>getComputedStyle(e).gridTemplateColumns.split(' ').length===1)")
   assert footer.locator('.footer-end p').evaluate("e=>Math.abs((e.getBoundingClientRect().left+e.getBoundingClientRect().right)/2-innerWidth/2)<=2")
   assert footer.evaluate("e=>getComputedStyle(e).backgroundImage!=='none'")
   assert 'All rights reserved.' in footer.locator('.footer-end').inner_text()
   assert footer.locator('.footer-stage').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(217, 247, 103)'
   assert footer.evaluate("""f=>[...f.querySelectorAll('.footer-links a,.footer-stage-action a,.footer-store a,.footer-top')].every(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>=44&&r.left>=0&&r.right<=innerWidth+1})"""),(width,path,'clipped or undersized footer link')
   assert page.locator('img:not([alt])').count()==0,(width,path,'missing image alt')
   if path!='':
    assert page.locator('.page-geometry').count()==1,(width,path,'missing shared geometry')
    assert page.locator('.page-geometry').evaluate("e=>parseFloat(getComputedStyle(e).opacity)>=.2"),(width,path,'invisible geometry')

   assert 'github' not in page.locator('body').inner_text().lower(),(width,path,'visible hosting/source text')
   assert page.locator('link[rel=canonical]').get_attribute('href')==base_url+path
   assert page.locator('link[rel=stylesheet][href^="/assets/studio/site."][href$=".css"]').count()==1,(width,path,'unversioned CSS')
   assert page.locator('script[src^="/assets/studio/site."][src$=".js"]').count()==1,(width,path,'unversioned JS')
   if shots and path in ('','work/open-browser/','apps/','about/','contact/') and width in (390,1440):
    page.screenshot(path=str(Path(shots)/((path.strip('/').replace('/','-') or 'home')+'-'+str(width)+'.png')),full_page=True, animations='disabled')
  page.goto(origin+'/')
  assert page.locator('.studio-hero h1').count()==1
  page.locator('.footer-top').click()
  page.wait_for_function('window.scrollY <= 2')
  assert page.locator('.footer-group a[href="/philosophy/"]').count()==1
  page.goto(origin+'/')
  track=page.locator('.discipline-track');assert track.evaluate("e=>getComputedStyle(e).animationName")=='discipline-travel'
  assert page.locator('.discipline-clone').get_attribute('aria-hidden')=='true'
  ticker=page.locator('.discipline-viewport');assert ticker.get_attribute('role')=='button' and page.locator('.discipline-pause').count()==0
  ticker.click();assert ticker.get_attribute('aria-pressed')=='true' and track.evaluate("e=>getComputedStyle(e).animationPlayState")=='paused'
  ticker.press('Space');assert ticker.get_attribute('aria-pressed')=='false'
  ticker.press('Enter');assert ticker.get_attribute('aria-pressed')=='true'
  ticker.press('Enter');assert ticker.get_attribute('aria-pressed')=='false'
  assert page.locator('.discipline-ribbon').evaluate("e=>getComputedStyle(e).transform")!='none'
  assert page.locator('.discipline-group').first.evaluate("e=>getComputedStyle(e).flexWrap")=='nowrap'
  assert page.evaluate("document.querySelector('#studio-title').getBoundingClientRect().top < innerHeight/2"),(width,'hero pushed below viewport')
  assert page.evaluate("getComputedStyle(document.querySelector('.hero-geometry')).position==='absolute'"),(width,'unpositioned decorative geometry')
  assert page.evaluate("Array.from(document.querySelectorAll('.hero-geometry svg')).every(e=>getComputedStyle(e).position==='absolute' && e.getBoundingClientRect().width<=400)"),(width,'oversized decorative SVG')
  assert page.locator('.studio-hero [data-slide],#feature-controls').count()==0
  assert page.locator('.studio-hero a[href^="/work/"]').count()==0
  assert page.locator('#directory article').count()==0 and page.locator('.principle').count()==4
  assert all(x not in page.locator('body').inner_text() for x in ('Open Browser','DeskLens Browser','PassAlong','PaperFill','Offline Assistant'))
  assert page.locator('.site-header .brand img').get_attribute('src')=='/assets/brand-mark-dark.svg'
  if width<=820:
   assert page.locator('.nav-links').is_hidden()
   page.get_by_role('button',name='Toggle navigation').click();assert page.locator('.nav-links').is_visible()
  assert page.locator('.nav-links a').evaluate_all('(els)=>els.map(e=>e.textContent)')==['Apps','About','Contact']
  page.locator('.nav-links').get_by_text('Apps',exact=True).click()
  assert page.url==origin+'/apps/' and page.locator('#directory article').count()==4
  assert page.locator('#directory .store-chip').count()==4 and page.locator('#directory article a').count()==4
  assert page.evaluate("new Set(Array.from(document.querySelectorAll('#directory .card-head .app-icon')).map(i=>i.getBoundingClientRect().width+'x'+i.getBoundingClientRect().height)).size===1")
  page.locator('#search').fill('paperfill');assert page.locator('#directory article:visible').count()==1
  page.locator('#search').fill('no-match');assert page.locator('#empty').is_visible()
  page.locator('#reset').click();assert page.locator('#directory article:visible').count()==4
  page.goto(origin+'/about/');assert page.locator('.studio-play-card img').get_attribute('src')=='/assets/studio/brand-header.jpg'
  assert page.locator('.studio-play-card a[href="https://play.google.com/store/apps/dev?id=5277727431790623627"]').count()==1
  page.goto(origin+'/contact/');assert page.locator('.contact-map img').get_attribute('src')=='/assets/studio/contact-map.svg'
  for legacy in ['games/','upcoming/','services/','work/talefm/','work/novelforge/','work/brief-to-page/','work/adtivio/']:
   page.goto(origin+'/'+legacy);assert page.locator('meta[name=robots]').get_attribute('content')=='noindex,follow' and page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,legacy)
   assert page.locator('img:not([alt])').count()==0,(width,legacy,'missing image alt')
  for pid in product_ids:
   route='/work/'+pid+'/'
   page.goto(origin+route)
   nav=page.locator('.product-nav')
   assert nav.locator('a').count()==(7 if pid=='open-browser' else 5) and nav.locator('a[aria-current=page]').inner_text()=='Overview'
   assert page.locator('button.store-cta:disabled').count()==1
   nav.get_by_text('About',exact=True).click();assert page.url==origin+route+'about/'
   assert page.locator('.product-nav a[aria-current=page]').inner_text()=='About'
   label='Download' if pid=='open-browser' else 'Availability'
   page.locator('.product-nav').get_by_text(label,exact=True).click()
   assert page.url==origin+route+label.lower()+'/'
   assert page.locator('button.store-cta:disabled').count()==1
   if pid=='open-browser':
    assert page.locator('a[href$="/open-browser-test2.apk"]').count()==1
    assert page.locator('.release-hash').inner_text()=='f5caecb96dbc45fba2d481b723d1659a6cfba1d808358b2c2101d06c9f4155db'
   else:assert page.locator('a[href$=".apk"],a[href*="/releases/download/"]').count()==0
   page.locator('.product-nav').get_by_text('Privacy',exact=True).click();assert page.url==origin+route+'privacy/'
   page.locator('.product-nav').get_by_text('Support',exact=True).click();assert page.url==origin+route+'support/'
   page.locator('.faq-list summary').first.click()
   assert page.locator('.faq-list details[open]').count()==1
  page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='light'
  page.locator('.site-header .brand').click();page.wait_for_function("document.documentElement.dataset.theme==='light'")
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert page.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(255, 255, 255)'
  assert page.locator('meta[name=theme-color]').get_attribute('content')=='#ffffff'
  for route in paths+['404.html']:
   resp=page.goto(origin+'/'+route);assert resp.status==200,(route,resp.status)
   page.evaluate('document.fonts.ready')
   assert page.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(255, 255, 255)',route
   assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--panel').trim()")=='#fff',route
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,route,'light')
   assert page.locator('.site-footer .footer-group h2').all_text_contents()==['Studio & apps','Help & trust']
   assert page.locator('.site-footer').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(255, 255, 255)'
   assert page.locator('h1').count()==1 and 'github' not in page.locator('body').inner_text().lower(),route
   assert page.locator('img:not([alt])').count()==0,(width,route,'missing image alt in light mode')
   if shots and route in ('','apps/','work/open-browser/','work/open-browser/download/','contact/') and width in (390,1440):
    page.screenshot(path=str(Path(shots)/((route.strip('/').replace('/','-') or 'home')+'-light-'+str(width)+'.png')),full_page=True,animations='disabled')
  page.goto(origin+'/')
  assert page.locator('#directory article').count()==0 and page.locator('.principle').count()==4
  assert all(x not in page.locator('body').inner_text() for x in ('Open Browser','DeskLens Browser','PassAlong','PaperFill','Offline Assistant'))
  assert page.locator('.studio-hero [data-slide],#feature-controls').count()==0
  page.goto(origin+'/apps/')
  page.locator('#search').fill('paperfill');assert page.locator('#directory article:visible').count()==1
  page.locator('#search').fill('no-match');assert page.locator('#empty').is_visible()
  page.locator('#reset').click();assert page.locator('#directory article:visible').count()==4
  for pid in product_ids:
   page.goto(origin+'/work/'+pid+'/')
   page.locator('.product-nav').get_by_text('Support',exact=True).click()
   page.locator('.faq-list summary').first.click();assert page.locator('.faq-list details[open]').count()==1

  assert not errors,errors
  assert not external,external
  context.close(); print(f'PASS {width}px: 33 indexable pages, 7 archived, 404, images, studio-first hero, navigation, persisted theme; light/dark all pages, no external calls or page errors',flush=True)
 # No JavaScript: links remain visible and all cards crawlable
 # The static stripe must remain evenly composed, not left-packed or clipped.
 for width in [320,390,480,481,760,761,1100,1101,1500,1501,1920,2048,2560]:
  for reduced,js in [('reduce',True),('no-preference',False)]:
   c=browser.new_context(reduced_motion=reduced,java_script_enabled=js,viewport={'width':width,'height':900})
   p=c.new_page();p.goto(origin+'/');p.evaluate('document.fonts.ready')
   assert p.locator('.discipline-track').evaluate("e=>getComputedStyle(e).animationName")=='none'
   assert p.locator('.discipline-clone').is_hidden() and p.locator('.discipline-pause').count()==0 and p.locator('.discipline-viewport').get_attribute('role') is None
   for mode in (['dark','light'] if js else ['dark']):
    if mode=='light':p.locator('#theme').click()
    metrics=p.locator('.discipline-group').first.evaluate("""g=>{
      const b=g.getBoundingClientRect(), spans=[...g.querySelectorAll('span')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.getBoundingClientRect());
      return {count:spans.length,left:spans[0].left,right:innerWidth-spans.at(-1).right,scroll:g.scrollWidth,client:g.clientWidth,first:spans[0].top,last:spans.at(-1).top};
    }""")
    assert metrics['count']>=2 and metrics['scroll']<=metrics['client']+1,(width,mode,metrics)
    assert min(metrics['left'],metrics['right'])>=0 and abs(metrics['left']-metrics['right'])<=8,(width,mode,metrics)
    assert max(metrics['left'],metrics['right'])<width*.23,(width,mode,metrics)
    if shots and reduced=='reduce' and width in (390,2048):
     p.locator('.studio-discipline-band').screenshot(path=str(Path(shots)/f'ribbon-static-{mode}-{width}.png'))
   c.close()
 print('PASS balanced stationary ribbon at 13 widths, with reduced motion and without JavaScript',flush=True)
 c=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844});p=c.new_page();p.goto(origin+'/');assert p.locator('#directory article').count()==0 and p.locator('.nav-links').is_visible() and p.locator('.discipline-clone').is_hidden() and p.locator('.discipline-pause').count()==0 and p.locator('.discipline-viewport').get_attribute('role') is None;p.locator('.nav-links').get_by_text('Apps',exact=True).click();assert p.locator('h1').inner_text()=='Apps' and p.locator('#directory article').count()==4;c.close()
 browser.close()
server.shutdown()
