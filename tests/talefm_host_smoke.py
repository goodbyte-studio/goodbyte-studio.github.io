# Verify reviewed public-only deployment snapshot and actual legacy route.
from pathlib import Path
import hashlib, http.server, threading, urllib.parse
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
landing=root/'talefm-site'
expected={'.nojekyll': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 'brand.svg': 'b18a7cac122265742a2ff1a1bf77c1fb8a3d63edebe029d744a89e3cdacf8c6d', 'index.html': '28117cfa37cc5fc9932b462a575b3b38d1f5e641a9eb93932f91ee424fa2bbaf', 'robots.txt': '20f17e03819ffe6381e46108afe9dfabe9182073aebb0c57c86cb057d248c30b', 'sitemap.xml': 'ceeb9d4dacc601283377b9bf00b307953f9442d286db6591e6949f7d5181b508', 'social-card.png': '5412c555d658d31dbbb311f66c0d6199f356d6cefbfc2bb260b477e636a3aa78', 'style.css': 'ea7ebe5d0d3c7f90fb84d2e2eee4744a64ea131da8a5f432acf83c5f0c3134fa'}
assert {p.name for p in landing.iterdir()}==set(expected)
for name,sha in expected.items(): assert hashlib.sha256((landing/name).read_bytes()).hexdigest()==sha,name
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_address[1]}'
url=base+'/talefm-site/'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True)
  for width,height in [(1440,900),(390,844),(320,720)]:
   ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce');page=ctx.new_page();external=[];errors=[]
   def route(r):
    if urllib.parse.urlsplit(r.request.url).hostname!='127.0.0.1':external.append(r.request.url);r.abort()
    else:r.continue_()
   ctx.route('**/*',route);page.on('pageerror',lambda err:errors.append(str(err)))
   assert page.goto(url,wait_until='networkidle').status==200
   assert page.locator('h1').count()==1
   assert page.title()=='TaleFM | Fantasy narrative life-sim concept'
   assert page.get_by_text('The game is in development and not publicly playable yet.',exact=False).count()==1
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
   for name in ('brand.svg','social-card.png','style.css','robots.txt','sitemap.xml'):
    assert ctx.request.get(url+name).status==200,name
   for path in ('admin','api','src/','package.json','.git/config'):
    assert ctx.request.get(url+path).status==404,path
   assert page.locator('link[rel=canonical]').get_attribute('href')=='https://goodbyte-studio.github.io/talefm-site/'
   page.get_by_role('link',name='Explore the concept').click()
   assert page.url.endswith('#focus')
   page.get_by_role('link',name='Status',exact=True).click()
   assert page.url.endswith('#status')
   assert not errors and not external,(errors,external)
   ctx.close();print('PASS responsive public-only TaleFM legacy route',width)
  browser.close()
finally:server.shutdown()
