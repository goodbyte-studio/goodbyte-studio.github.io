import re,json,xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
CANONICAL=json.loads((ROOT/'studio/catalog.json').read_text())['brand']['url']
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=[];self.cards=[];self.hrefs=[];self.canon=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='article':self.cards.append(a['id'])
  if 'href' in a:self.hrefs.append(a['href'])
  if tag=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
s=(ROOT/'index.html').read_text();p=Page();p.feed(s)
assert len(p.ids)==len(set(p.ids))
assert not p.cards
assert all(name not in s for name in ('Open Browser','PassAlong','PaperFill','Offline Assistant'))
for href in p.hrefs:
 assert not any(x in href.lower() for x in ('magic-apply','gswitch','local-video-studio','manim','ctv_payables','offline-assistant'))
 if href.startswith('#') and href!='#': assert href[1:] in p.ids,href
 if href.startswith('assets/'): assert (ROOT/href).is_file()
assert p.canon==[CANONICAL]
s=(ROOT/'apps/index.html').read_text();p=Page();p.feed(s)
assert set(p.cards)=={'open-browser','paperfill','passalong','android-assistant'} and len(p.cards)==4
assert p.canon==[CANONICAL+'apps/']
data=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S).group(1))
assert len(data['@graph'][2]['itemListElement'])==4
assert all(i['item']['url']==CANONICAL+'work/'+i['item']['url'].rstrip('/').rsplit('/',1)[-1]+'/' and i['item']['url'].rstrip('/').rsplit('/',1)[-1] in p.cards for i in data['@graph'][2]['itemListElement'])
assert 'Magic-Apply-Jobs' not in (ROOT/'robots.txt').read_text()
assert 'Open-Browser/sitemap.xml' in (ROOT/'robots.txt').read_text()
assert 'NovelForge/sitemap.xml' not in (ROOT/'robots.txt').read_text()
assert ET.parse(ROOT/'sitemap.xml').getroot()[0][0].text==CANONICAL
for file in ('brand-mark.png','social-preview.png'):
 assert (ROOT/'assets'/file).read_bytes()==(ROOT/'goodbyte-studio-site/assets'/file).read_bytes()
assert 'location.replace("/"+location.search+location.hash)' in (ROOT/'goodbyte-studio-site/index.html').read_text()
print('PASS static canonical, all 4 product cards and anchors, crawler config, legacy alias assets and redirect contract')
