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
assert len(locs)==33 and all(x.startswith(base) for x in locs)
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
assert [p['name'] for p in catalog['products']]==['DeskLens Browser','PassAlong','PaperFill','Offline Assistant']
assert 'concepts' not in catalog
for path in ['games/','upcoming/','services/','work/novelforge/','work/brief-to-page/','work/talefm/','work/adtivio/']:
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
assert '/assets/downloads/open-browser-test2.apk' in download
assert 'f5caecb96dbc45fba2d481b723d1659a6cfba1d808358b2c2101d06c9f4155db' in download
assert 'open-browser-source.zip' not in download
assert 'Upcoming concepts' not in (ROOT/'index.html').read_text()
assert 'data-slide=' not in (ROOT/'index.html').read_text()
assert 'class="studio-hero studio-hero-editorial"' in (ROOT/'index.html').read_text()
# Studio homepage contains no individual products; separate app cards have one product destination.
home=(ROOT/'index.html').read_text()
assert 'class="principle-grid"' in home and 'id="directory"' not in home
assert all(p['name'] not in home for p in catalog['products'])
apps=(ROOT/'apps/index.html').read_text()
for p in catalog['products']:
 card=re.search(r'<article class="card" id="'+p['id']+r'".*?</article>',apps,re.S)[0]
 assert len(re.findall(r'<a ',card))==1 and ('/work/'+p['id']+'/') in card
for loc in locs:
 page=(ROOT/(loc.removeprefix(base)+'index.html')).read_text()
 assert not re.search(r'href="https://goodbyte-studio.github.io/(Open-Browser|paper-fill-site)/',page,re.I)
 for href in re.findall(r'href="https://github.com/[^"]+"',page):
  assert href.endswith('open-browser-test2.apk"') or href.endswith('SHA256SUMS.txt"'),href

assert all(base+name in locs for name in ('privacy/','support/'))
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

assert 'Exploring concept' not in (ROOT/'upcoming/index.html').read_text()
print('PASS brand and interim canonical, four visible products, archived routes, studio-first homepage, inbound contact link and domain untouched')

# Token contrast is verified, not assumed.
def lum(h):
 channels=[int(h[i:i+2],16)/255 for i in (1,3,5)]
 x=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in channels]
 return .2126*x[0]+.7152*x[1]+.0722*x[2]
def ratio(a,b):
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
t=json.loads((ROOT/'design-system/tokens.json').read_text())
light=t['light'];assert light['background']=='#FFFFFF' and light['panel']=='#FFFFFF'
assert all(ratio(light[x],light['background'])>=4.5 for x in ('ink','muted','secondary','accentText'))
assert ratio(light['primaryText'],light['primaryFill'])>=4.5
assert ratio(light['controlBorder'],light['background'])>=3

# Exact approved brand art and verification-gated Play presence.
import hashlib
expected_assets={
 'assets/brand-mark-dark.svg':'4aecb5074e0552b5a971594785e810f6d19bb41cd6047e34e93407647ff480ce',
 'assets/social-preview.png':'0fa74204e52b99649a617742ccea67e734cf9139bffbdd98b7f1f0fae42593f0',
 'assets/studio/brand-header.jpg':'5c36a977ba192ae066788cf96f4692cfeffa596124710d516acb811e3309ced0'}
for path,sha in expected_assets.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
play=json.loads((ROOT/'studio/play-store.json').read_text())
assert play['developer']['verified_public_profile'] and play['developer']['public_apps_observed']==0
assert set(play['products'])=={p['id'] for p in catalog['products']}
for pid,state in play['products'].items():
 assert state['status']=='coming_soon' and not state['verified_public_listing'] and state['listing_url'] is None
 page=(ROOT/'work'/pid/'index.html').read_text()
 assert 'Coming soon on Google Play</button>' in page and 'disabled aria-disabled="true"' in page
 resource='download' if pid=='open-browser' else 'availability'
 page=(ROOT/'work'/pid/resource/'index.html').read_text()
 assert 'Coming soon on Google Play</button>' in page and 'disabled aria-disabled="true"' in page
for loc in locs:
 page=(ROOT/(loc.removeprefix(base)+'index.html')).read_text()
 assert '/assets/brand-mark-dark.svg' in page
 assert 'href="/upcoming/"' not in page and 'href="/services/"' not in page
 assert 'https://play.google.com/store/apps/details?id=' not in page
 assert 'The OffBeat Studios Pvt. Ltd.' not in page
about=(ROOT/'about/index.html').read_text();assert 'Developer profile on Google Play' in about and '/assets/studio/brand-header.jpg' in about
assert '/assets/studio/contact-map.svg' in (ROOT/'contact/index.html').read_text()
assert 'https://play.google.com/store/apps/dev?id=5277727431790623627' in home
print('PASS approved exact mark/header/social, legitimate developer profile, disabled app slots, studio-first nav and no former concept/service exposure')

assert all(base+route in locs for route in ('faq/','work/open-browser/getting-started/','work/open-browser/release-notes/'))
for route in ('faq/','work/open-browser/getting-started/','work/open-browser/release-notes/'):
 page=(ROOT/route/'index.html').read_text()
 assert 'https://github.com/' not in page and 'placeholder' not in page.lower()
assert 'FAQPage' in (ROOT/'faq/index.html').read_text()
assert 'Android 7.0' in (ROOT/'work/open-browser/getting-started/index.html').read_text()
assert '1.0-preview.2' in (ROOT/'work/open-browser/release-notes/index.html').read_text()
assert all((ROOT/'assets/studio/fonts'/v).is_file() for v in ('SpaceGrotesk.woff2','DMSans.woff2'))
assert 'srcset="/assets/studio/brand-header-640.jpg' in home and 'loading="lazy"' in home
print('PASS factual new documentation, FAQ structured data and responsive artwork/font resources')

for route in ('philosophy/','whats-new/','choose/','security/'):
 assert base+route in locs
 page=(ROOT/route/'index.html').read_text();assert 'class="page-geometry"' in page and 'https://github.com/' not in page
 assert 'https://theoffbeatstudio.in/'+route in (ROOT/'llms.txt').read_text()
assert 'discipline-pause' not in home and 'discipline-description' in home
assert 'class="hero-coordinate"' not in home, 'unnecessary homepage coordinate label'
assert 'class="choice-card"' in (ROOT/'choose/index.html').read_text()
assert 'Help centre.' in (ROOT/'support/index.html').read_text()
print('PASS four accurate studio resources, shared geometry and no visible media control')

# Verify historical download remains available independent of repository visibility.
assert hashlib.sha256((ROOT/"assets/downloads/open-browser-test2.apk").read_bytes()).hexdigest()=="f5caecb96dbc45fba2d481b723d1659a6cfba1d808358b2c2101d06c9f4155db"
