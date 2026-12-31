import json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
brand=json.loads((ROOT/'studio/catalog.json').read_text())['brand']
base=brand['url']
assert base=='https://goodbyte-studio.github.io/'
assert brand['planned_url']=='https://theoffbeatstudio.in/'
assert brand['name']=='Offbeat Studios' and brand['developer_name']=='The Offbeat Studios'
assert brand['contact_email']=='info@theoffbeatstudio.in' and not brand['contact_active']
locs=[n[0].text for n in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(locs)==10 and all(x.startswith(base) for x in locs)
for path in [x.removeprefix(base)+'index.html' for x in locs]+['404.html']:
 page=(ROOT/path).read_text()
 assert 'Goodbyte Studio' not in page,path
 assert '<meta property="og:site_name" content="Offbeat Studios">' in page,path
 assert 'The Offbeat Studios' in page,path
 assert f'<link rel="canonical" href="{base}{path.removesuffix("index.html")}">' in page,path
 org=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)[1])['@graph'][0]
 assert org['name']=='Offbeat Studios' and org['alternateName']=='The Offbeat Studios' and 'email' not in org,path
 assert 'mailto:info@theoffbeatstudio.in' not in page,path
assert 'info@theoffbeatstudio.in' in (ROOT/'contact/index.html').read_text()
assert 'pending' in (ROOT/'contact/index.html').read_text().lower()
assert 'Sitemap: '+base+'sitemap.xml' in (ROOT/'robots.txt').read_text()
assert (ROOT/'goodbyte-studio-site/sitemap.xml').read_text().count(base)==1
assert not (ROOT/'CNAME').exists(), 'Do not activate a domain from this review branch'
catalog=json.loads((ROOT/'studio/catalog.json').read_text())
assert [p['name'] for p in catalog['products']]==['Open Browser','PassAlong','PaperFill','Offline Assistant']
assert len(catalog['concepts'])==3
for path in ['games/','services/','work/novelforge/','work/brief-to-page/','work/talefm/','work/adtivio/']:
 assert base+path not in locs
 page=(ROOT/path/'index.html').read_text()
 assert '<meta name="robots" content="noindex,follow">' in page
 assert 'archive' in page.lower()
for p in catalog['products']:
 page=(ROOT/'work'/p['id']/'index.html').read_text()
 assert 'Made by The Offbeat Studios' in page
assert 'Upcoming concepts' in (ROOT/'index.html').read_text()
assert 'Exploring concept' in (ROOT/'upcoming/index.html').read_text()
print('PASS brand and interim canonical, four visible products, archived routes, concepts, contact pending and no activation')
