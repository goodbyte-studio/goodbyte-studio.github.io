import json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
brand=json.loads((ROOT/'studio/catalog.json').read_text())['brand']
base=brand['url']
assert base=='https://theoffbeatstudio.in/'
assert brand['name']=='Offbeat Studios' and brand['developer_name']=='The Offbeat Studios'
assert brand['contact_email']=='info@theoffbeatstudio.in' and not brand['contact_active']
locs=[n[0].text for n in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(locs)==15 and all(x.startswith(base) for x in locs)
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
print('PASS Offbeat branding, 16 canonical metadata sets, contact pending, and no domain activation')
