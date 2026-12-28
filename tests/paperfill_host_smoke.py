# Reviewed public-only PaperFill legacy route. All private app files excluded.
from pathlib import Path
import hashlib, http.server, threading, urllib.parse, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
landing=root/'paper-fill-site'
expected={'.nojekyll': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', '404.html': '813addf6f0601d276f022bc92d344617e58d7402803960177930a793e467fbc7', 'assets/icon.png': '3d013d2008fb0e592ff2d8416482d41c77d7f7735b43e10558e4654adb118da5', 'assets/social.png': '52e87a1c9c095312a687a734578ba124fe4a7ea3449d8acc469cdf187c4dfc99', 'index.html': 'cc803193183f5e1bfac82a778a6cf502d884e61ff728afc7db926e6ebe504074', 'sitemap.xml': 'c850c48ac03d2c0007b0d079f00ed255bd3bff8d275d822a03ac94e00bb0c669'}
assert {str(p.relative_to(landing)) for p in landing.rglob('*') if p.is_file()}==set(expected)
for name,sha in expected.items(): assert hashlib.sha256((landing/name).read_bytes()).hexdigest()==sha,name
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_address[1]}/paper-fill-site/'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,headless=True)
  for width,height in [(320,720),(390,844),(768,900),(1440,900)]:
   ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce');page=ctx.new_page();external=[];errors=[]
   def route(r):
    if urllib.parse.urlsplit(r.request.url).hostname!='127.0.0.1':external.append(r.request.url);r.abort()
    else:r.continue_()
   ctx.route('**/*',route);page.on('pageerror',lambda err:errors.append(str(err)))
   assert page.goto(url,wait_until='networkidle').status==200
   assert page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   assert page.locator('img').evaluate_all('(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)')
   for name in ('assets/icon.png','assets/social.png','sitemap.xml','404.html'):
    r=ctx.request.get(url+name);assert r.status==200 and hashlib.sha256(r.body()).hexdigest()==expected[name],name
   for path in ('app/','src/','package.json','.git/config','local.properties','gradle.properties','build.gradle.kts'):
    assert ctx.request.get(url+path).status==404,path
   assert page.locator('link[rel=canonical]').get_attribute('href')=='https://goodbyte-studio.github.io/paper-fill-site/'
   page.get_by_role('link',name='See preview status').click();assert page.url.endswith('#download')
   page.locator('details summary').first.click();assert page.locator('details[open]').count()==1
   assert not errors and not external,(errors,external)
   ctx.close();print('PASS responsive public-only PaperFill legacy route',width)
  browser.close()
finally:server.shutdown()
