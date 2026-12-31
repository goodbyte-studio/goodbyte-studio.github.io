import json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
brand=json.loads((ROOT/'studio/catalog.json').read_text())['brand']
base=brand['url']
assert base=='https://theoffbeatstudio.in/'
assert brand['planned_url']=='https://theoffbeatstudio.in/'
assert brand['name']=='The Offbeat Studio' and brand['developer_name']=='The Offbeat Studio'
assert brand['contact_email']=='info@theoffbeatstudio.in' and brand['contact_active']
locs=[n[0].text for n in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(locs)==28 and all(x.startswith(base) for x in locs)
for path in [x.removeprefix(base)+'index.html' for x in locs]+['404.html']:
 page=(ROOT/path).read_text()
 assert 'Goodbyte Studio' not in page,path
 assert '<meta property="og:site_name" content="The Offbeat Studio">' in page,path
 assert 'The Offbeat Studio' in page,path
 assert f'<link rel="canonical" href="{base}{path.removesuffix("index.html")}">' in page,path
 org=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)[1])['@graph'][0]
 assert org['name']=='The Offbeat Studio' and org['alternateName']=='The Offbeat Studio' and org['email']==brand['contact_email'],path
 assert 'mailto:info@theoffbeatstudio.in' in page,path
assert 'info@theoffbeatstudio.in' in (ROOT/'contact/index.html').read_text()
assert 'mailto:info@theoffbeatstudio.in' in (ROOT/'contact/index.html').read_text()
assert 'Activation pending' not in (ROOT/'contact/index.html').read_text()
assert 'Sitemap: '+base+'sitemap.xml' in (ROOT/'robots.txt').read_text()
assert (ROOT/'goodbyte-studio-site/sitemap.xml').read_text().count(base)==1
if (ROOT/'CNAME').exists(): assert (ROOT/'CNAME').read_text().strip()=='theoffbeatstudio.in'
# Domain setting is managed separately; this PR must not add or overwrite a CNAME.
catalog=json.loads((ROOT/'studio/catalog.json').read_text())
assert [p['name'] for p in catalog['products']]==['Open Browser','PassAlong','PaperFill','Offline Assistant']
assert len(catalog['concepts'])==3
for path in ['games/','work/novelforge/','work/brief-to-page/','work/talefm/','work/adtivio/']:
 assert base+path not in locs
 page=(ROOT/path/'index.html').read_text()
 assert '<meta name="robots" content="noindex,follow">' in page
 assert 'archive' in page.lower()
for p in catalog['products']:
 page=(ROOT/'work'/p['id']/'index.html').read_text()
 assert 'Made by The Offbeat Studio' in page
for p in catalog['products']:
 slug='work/'+p['id']+'/'
 section='download/' if p['id']=='open-browser' else 'availability/'
 for suffix in ('','about/',section,'privacy/','support/'):
  page=(ROOT/slug/suffix/'index.html').read_text()
  assert base+slug+suffix in locs
  assert 'class="wrap product-nav"' in page
  assert 'aria-current="page"' in page
  assert 'The Offbeat Studio' in page
  if p['id']!='open-browser': assert '.apk"' not in page and '/releases/download/' not in page
download=(ROOT/'work/open-browser/download/index.html').read_text()
assert 'https://github.com/goodbyte-studio/Open-Browser/releases/download/v1.0-preview.2/open-browser-test2.apk' in download
assert 'f5caecb96dbc45fba2d481b723d1659a6cfba1d808358b2c2101d06c9f4155db' in download
assert 'open-browser-source.zip' not in download
assert 'Upcoming concepts' in (ROOT/'index.html').read_text()
# Canonical product cards and homepage hero each have exactly one product destination.
home=(ROOT/'index.html').read_text()
for p in catalog['products']:
 card=re.search(r'<article class="card" id="'+p['id']+r'".*?</article>',home,re.S)[0]
 assert len(re.findall(r'<a ',card))==1 and ('/work/'+p['id']+'/') in card
for loc in locs:
 page=(ROOT/(loc.removeprefix(base)+'index.html')).read_text()
 assert not re.search(r'href="https://goodbyte-studio.github.io/(Open-Browser|paper-fill-site)/',page,re.I)
 for href in re.findall(r'href="https://github.com/[^"]+"',page):
  assert href.endswith('open-browser-test2.apk"') or href.endswith('SHA256SUMS.txt"'),href

assert all(base+name in locs for name in ('services/','privacy/','support/'))
for p in catalog['products']:
 path=ROOT/'work'/p['id']/'about/index.html'
 assert path.exists() and 'Developed by' in path.read_text() and path.read_text().count('<h2>')>=4
 assert base+'work/'+p['id']+'/about/' in locs
for loc in locs:
 page=(ROOT/(loc.removeprefix(base)+'index.html')).read_text()
 assert 'Offbeat Studios' not in page
 assert not re.search(r'href="https://github.com/goodbyte-studio(?:/[^"/]+)?/"',page)
 assert not re.search(r'href="https://github.com/goodbyte-studio(?:/[^"/]+)?"',page)
 assert 'mailto:info@theoffbeatstudio.in' in page

assert 'Exploring concept' in (ROOT/'upcoming/index.html').read_text()
print('PASS brand and interim canonical, four visible products, archived routes, concepts, inbound contact link and domain untouched')

# Token contrast is verified, not assumed.
def lum(h):
 channels=[int(h[i:i+2],16)/255 for i in (1,3,5)]
 x=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in channels]
 return .2126*x[0]+.7152*x[1]+.0722*x[2]
def ratio(a,b):
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
t=json.loads((ROOT/'studio/theme-tokens.json').read_text())
light=t['light'];assert light['background']=='#FFFFFF'
assert all(ratio(light[x],light['background'])>=4.5 for x in ('ink','muted','secondary','accentText'))
assert ratio(light['primaryText'],light['primaryFill'])>=4.5
assert ratio(light['controlBorder'],light['background'])>=3
