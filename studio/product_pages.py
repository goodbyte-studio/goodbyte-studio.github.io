"""Generate consistent studio-owned product sections from factual preview data."""
from html import escape
from play_store import store_availability
H=lambda s:escape(str(s),quote=True)
OPEN='open-browser'
from pathlib import Path
import json
PRODUCTS=Path(__file__).resolve().parent/'content/products'
def read_page(pid,page):
 return json.loads((PRODUCTS/pid/(page+'.json')).read_text(encoding='utf-8'))
RELEASE_DATA=read_page(OPEN,'download')
APK=RELEASE_DATA['apk']; CHECKSUMS=RELEASE_DATA['checksums']; SHA=RELEASE_DATA['sha256']
def about_content(p):return read_page(p['id'],'about')['sections']
def base(p): return '/work/'+p['id']+'/'
def sections(p):
 return [('Overview',''),('About','about/'),('Download','download/') if p['id']==OPEN else ('Availability','availability/'),('Privacy','privacy/'),('Support','support/')]+([('Getting started','getting-started/'),('Release notes','release-notes/')] if p['id']==OPEN else [])
def resource_paths(p):return [base(p)+suffix for _,suffix in sections(p)[2:]]
def product_nav(p,path):
 return '<nav class="wrap product-nav" aria-label="'+H(p['name'])+' product navigation">'+''.join(f'<a href="{base(p)}{suffix}"'+(' aria-current="page"' if path==base(p)+suffix else '')+f'>{label}</a>' for label,suffix in sections(p))+'</nav>'
# All capabilities remain explicitly scoped to a documented preview or development plan.
def product_content(p):
 pid=p['id'];data=read_page(pid,'overview')
 if pid!=OPEN:data['availability']=read_page(pid,'availability')['sections']
 data['privacy']=read_page(pid,'privacy')['sections']
 support=read_page(pid,'support');data['support']=support['sections'];data['faq']=support['faq']
 return data
def product_highlights(p):
 c=product_content(p)
 return '<section class="wrap section" id="features"><div class="section-head"><div><span class="eyebrow">Product scope</span><h2>'+H(c['headline'])+'</h2></div><p>'+H(c['intro'])+'</p></div><div class="feature-specs">'+''.join(f'<article><p class="meta">{i+1:02d}</p><h3>{H(h)}</h3><p>{H(t)}</p></article>' for i,(h,t) in enumerate(c['features']))+'</div></section>'
def article(items):
 return ''.join(f'<h2>{H(h)}</h2><p>{H(t)}</p>' for h,t in items)
def resource_layout(p,path,title,description,body,aside,title_section):
 return title_section(p['name']+' / Information',title,description)+product_nav(p,path)+'<section class="wrap section detail-content"><div class="article-body">'+body+'</div><aside class="factbox"><div><p class="meta">Product</p><p>'+H(p['name'])+'</p></div><div><p class="meta">Current status</p><p>'+H(p['status'])+'</p></div>'+aside+'<a class="text-link" href="'+base(p)+'">Product overview →</a><a class="text-link" href="/contact/">Studio contact →</a></aside></section>'
def render_resources(p,wrap,title_section,write,studio_name):
 c=product_content(p); root=base(p); open_browser=p['id']==OPEN
 path=root+('download/' if open_browser else 'availability/')
 if open_browser:
  description='Verified experimental Android Test 2 build; not a production-signed Google Play release.'
  body=f'''<p class="eyebrow">Development release</p><h2>{H(RELEASE_DATA["name"])}</h2><p>{H(RELEASE_DATA["version"])} · {H(RELEASE_DATA["platform"])} · {H(RELEASE_DATA["size"])}</p><p>Separate, debug-signed development preview. Actual Android emulator tests passed for navigation, bookmarks, ordinary tab persistence and private-tab exclusion from restored regular sessions. Physical-device acceptance remains pending.</p><div class="actions"><a class="button primary" href="{APK}">Download Test 2 APK ↗︎</a></div><h2>Install the preview</h2><ol class="steps"><li>Download the exact APK from the published release above.</li><li>Android may ask for permission to install from the app you opened the file with. Install only a verified release you trust.</li><li>Open the separate Test 2 app. Keep earlier installations: the preview starts fresh and does not migrate cookies or sessions.</li></ol><h2>Verify the APK</h2><p>SHA-256 of the verified Test 2 APK:</p><code class="release-hash">{SHA}</code><p><a class="text-link" href="{CHECKSUMS}">Published checksums ↗︎</a></p><h2>Update status</h2><p>A production-signed update channel and public Google Play production release are not yet established. Check the version before installing any later preview. Android System WebView and site access rules still apply.</p>'''
  title='Download the Android preview.'
  aside='<div><p class="meta">Version</p><p>1.0-preview.2</p></div><div><p class="meta">Signing</p><p>Debug-signed preview</p></div>'
 else:
  title='Availability and release status.'
  description='The current verified development status of '+p['name']+'. No unannounced downloads or public registration.'
  body=article(c['availability'])
  aside='<div><p class="meta">Public release</p><p>Not announced</p></div>'
 write(path,wrap(resource_layout(p,path,title,description,body,aside,title_section)+store_availability(p),path,('Download ' if open_browser else 'Availability of ')+p['name']+' | '+studio_name,description))
 for suffix,title,description,items in [('privacy/','Privacy information.','Known privacy scope and boundaries of the documented '+p['name']+' preview.',c['privacy']),('support/','Help and frequently asked questions.','Current product guidance and limitations for '+p['name']+'.',c['support'])]:
  path=root+suffix;body=article(items)
  if suffix=='support/':
   body+='<p>For studio contact information, use the studio Contact page. No support ticket form or response guarantee is currently offered here.</p>'
  aside='<a class="text-link" href="/privacy/">Studio website privacy →</a>' if suffix=='privacy/' else f'<a class="text-link" href="{root}{"download/" if open_browser else "availability/"}">Release information →</a><a class="text-link" href="{root}privacy/">Product privacy →</a>'
  full=resource_layout(p,path,title,description,body,aside,title_section)
  if suffix=='support/':
   full+='<section class="wrap section" id="faq"><div class="section-head"><h2>FAQ</h2><p>Answers for the documented preview or current development status.</p></div><div class="faq-list">'+''.join(f'<details><summary>{H(q)}</summary><p>{H(a)}</p></details>' for q,a in c['faq'])+'</div></section>'
  write(path,wrap(full,path,p['name']+(' privacy' if suffix=='privacy/' else ' support')+' | '+studio_name,description))

# Additional Open Browser documentation is grounded in the verified Test 2 artifact.
 if open_browser:
  for page,label in [('getting-started','Getting started'),('release-notes','Release notes')]:
   d=read_page(OPEN,page);path=root+page+'/'
   body=article(d['sections'])
   aside=f'<a class="text-link" href="{root}download/">Verified APK and checksum →</a><a class="text-link" href="{root}support/">Product help →</a>'
   write(path,wrap(resource_layout(p,path,d['title'],d['description'],body,aside,title_section),path,label+' | '+p['name']+' | '+studio_name,d['description']))
