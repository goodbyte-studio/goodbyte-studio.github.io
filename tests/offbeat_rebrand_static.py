import json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
brand=json.loads((ROOT/'studio/catalog.json').read_text())['brand']
base=brand['url']
assert base=='https://goodbyte-studio.github.io/'
assert brand['planned_url']=='https://theoffbeatstudio.in/'
assert brand['name']=='The Offbeat Studio' and brand['developer_name']=='The Offbeat Studio'
assert brand['contact_email']=='info@theoffbeatstudio.in' and not brand['contact_active']
locs=[n[0].text for n in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(locs)==28 and all(x.startswith(base) for x in locs)
for path in [x.removeprefix(base)+'index.html' for x in locs]+['404.html']:
 page=(ROOT/path).read_text()
 assert 'Goodbyte Studio' not in page,path
 assert '<meta property="og:site_name" content="The Offbeat Studio">' in page,path
 assert 'The Offbeat Studio' in page,path
 assert f'<link rel="canonical" href="{base}{path.removesuffix("index.html")}">' in page,path
 org=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)[1])['@graph'][0]
 assert org['name']=='The Offbeat Studio' and org['alternateName']=='The Offbeat Studio' and 'email' not in org,path
 assert 'mailto:info@theoffbeatstudio.in' not in page,path
assert 'info@theoffbeatstudio.in' in (ROOT/'contact/index.html').read_text()
assert 'pending' in (ROOT/'contact/index.html').read_text().lower()
assert 'Sitemap: '+base+'sitemap.xml' in (ROOT/'robots.txt').read_text()
assert (ROOT/'goodbyte-studio-site/sitemap.xml').read_text().count(base)==1
assert not (ROOT/'CNAME').exists(), 'Do not activate a domain from this review branch'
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
 assert 'mailto:info@theoffbeatstudio.in' not in page

assert 'Exploring concept' in (ROOT/'upcoming/index.html').read_text()
print('PASS brand and interim canonical, four visible products, archived routes, concepts, contact pending and no activation')
