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
assert all(name not in s for name in ('Open Browser','DeskLens Browser','PassAlong','PaperFill','Offline Assistant'))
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

# Audit every committed HTML document, including pinned historical landing snapshots.
class ImageAlt(HTMLParser):
 def __init__(self):super().__init__();self.images=0;self.missing=[]
 def handle_starttag(self,tag,attrs):
  if tag=='img':
   a=dict(attrs);self.images+=1
   if 'alt' not in a:self.missing.append((self.getpos(),a.get('src','')))
checked=0;images=0
for f in sorted(ROOT.rglob('*.html')):
 if '.git' in f.parts:continue
 parser=ImageAlt();parser.feed(f.read_text(encoding='utf-8'));checked+=1;images+=parser.images
 assert not parser.missing,(str(f.relative_to(ROOT)),parser.missing)
assert checked>=40 and images>=1
print(f'PASS alt attributes on {images} images across {checked} HTML documents, including archive snapshots')

# Fingerprinted shared bundles must contain exact current sources (token import inlined).
import hashlib
css_source=(ROOT/'assets/studio/site.css').read_text(encoding='utf-8')
css=css_source.replace('@import url("/design-system/tokens.css");',(ROOT/'design-system/tokens.css').read_text(encoding='utf-8').rstrip(),1).encode('utf-8')
js=(ROOT/'assets/studio/site.js').read_bytes()
for extension,payload in [('css',css),('js',js)]:
 path='assets/studio/site.'+hashlib.sha256(payload).hexdigest()[:16]+'.'+extension
 assert (ROOT/path).read_bytes()==payload
 assert '/'+path in (ROOT/'index.html').read_text()
 assert (ROOT/'assets/studio'/('site.'+extension)).is_file()
print('PASS exact fingerprinted CSS and JS bundles; prior paths retained')
