"""Generate static studio pages, leaving all independent product routes untouched."""
from pathlib import Path
from html import escape as esc
import json, sys, hashlib
sys.dont_write_bytecode=True
from play_store import profile_url, developer_link, developer_card, store_cta
from product_pages import product_nav, product_highlights, resource_paths, render_resources, sections as product_sections, APK, about_content, RELEASE_DATA
ROOT=Path(__file__).resolve().parents[1]
# Publish immutable content-addressed bundles. The old unversioned paths remain
# available for HTML cached before this change; new HTML gets its exact assets.
def fingerprint_asset(extension,payload):
 digest=hashlib.sha256(payload).hexdigest()[:16]
 name=f'assets/studio/site.{digest}.{extension}'
 (ROOT/name).write_bytes(payload)
 return '/'+name
css_source=(ROOT/'assets/studio/site.css').read_text(encoding='utf-8')
css_import='@import url("/design-system/tokens.css");'
assert css_source.count(css_import)==1
css_payload=css_source.replace(css_import,(ROOT/'design-system/tokens.css').read_text(encoding='utf-8').rstrip(),1).encode('utf-8')
CSS_ASSET=fingerprint_asset('css',css_payload)
JS_ASSET=fingerprint_asset('js',(ROOT/'assets/studio/site.js').read_bytes())
D=json.loads((ROOT/'studio/catalog.json').read_text())
B=D['brand']; P=D['products']; by={p['id']:p for p in P}; BASE=B['url']; NAME=B['name']; DEVELOPER=B['developer_name']; EMAIL=B['contact_email']; CONTACT_ACTIVE=B['contact_active']
H=lambda s:esc(str(s),quote=True)
NAV=[('Apps','/apps/'),('About','/about/'),('Contact','/contact/')]
GROUPS=[('app','Apps','/apps/')]
ORG={'@type':'Organization','@id':BASE+'#studio','name':NAME,'alternateName':DEVELOPER,'url':BASE,'logo':{'@type':'ImageObject','url':BASE+'assets/brand-mark.png'},'description':'Independent software studio exploring creative and everyday workflows.'}
if CONTACT_ACTIVE: ORG['email']=EMAIL
if profile_url(): ORG['sameAs']=[profile_url()]
CONTACT_HINT='Use the studio contact page for enquiries.' if CONTACT_ACTIVE else 'Studio contact is being set up.'
FOOTER_EMAIL=f'<a class="footer-email" href="mailto:{H(EMAIL)}">{H(EMAIL)}</a>' if CONTACT_ACTIVE else ''
WEBSITE={'@type':'WebSite','@id':BASE+'#website','name':NAME,'url':BASE,'publisher':{'@id':BASE+'#studio'},'inLanguage':'en'}
ITEMS={'@type':'ItemList','@id':BASE+'#public-projects','name':'Public projects','itemListElement':[{'@type':'ListItem','position':i+1,'item':{'@type':'Thing','name':p['name'],'url':BASE+'work/'+p['id']+'/'}} for i,p in enumerate(P)]}
def logo():
 return f'<a class="brand" href="/" aria-label="{H(NAME)} home"><img src="/assets/brand-mark-dark.svg" width="42" height="42" alt="">{H(NAME)}</a>'
def nav(path):
 return ''.join(f'<a href="{url}"'+(' aria-current="page"' if path==url else '')+f'>{label}</a>' for label,url in NAV)
FOOTER_GROUPS=[
 ('Studio & apps',[('Apps','/apps/'),('Choose an app','/choose/'),('What’s new','/whats-new/'),('About','/about/'),('Philosophy','/philosophy/')]),
 ('Help & trust',[('Help centre','/support/'),('FAQ','/faq/'),('Security & transparency','/security/'),('Privacy','/privacy/'),('Contact','/contact/')])
]
def footer_navigation(path):
 groups=[]
 for label,links in FOOTER_GROUPS:
  items=''.join(f'<li><a href="{H(url)}"'+(' aria-current="page"' if path==url else '')+f'>{H(title)}</a></li>' for title,url in links)
  groups.append(f'<div class="footer-group"><h2>{H(label)}</h2><ul>{items}</ul></div>')
 return ''.join(groups)
def wrap(body,path,title,desc,graph=None,robots='index,follow,max-image-preview:large'):
 canonical=BASE+path.lstrip('/'); og=BASE+'assets/social-preview.png'
 g=graph if graph is not None else [ORG,WEBSITE,{'@type':'WebPage','@id':canonical+'#page','name':title,'url':canonical,'description':desc,'isPartOf':{'@id':BASE+'#website'}}]
 ld=json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 meta=f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><meta name="theme-color" content="#0b0c0d"><title>{H(title)}</title><meta name="description" content="{H(desc)}"><meta name="robots" content="{H(robots)}"><link rel="canonical" href="{H(canonical)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{H(NAME)}"><meta property="og:title" content="{H(title)}"><meta property="og:description" content="{H(desc)}"><meta property="og:url" content="{H(canonical)}"><meta property="og:image" content="{H(og)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{H(title)}"><meta name="twitter:description" content="{H(desc)}"><meta name="twitter:image" content="{H(og)}"><link rel="icon" type="image/png" href="/assets/brand-mark.png"><link rel="apple-touch-icon" href="/assets/brand-mark.png"><link rel="preload" href="/assets/studio/fonts/SpaceGrotesk.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{CSS_ASSET}"><script type="application/ld+json">{ld}</script>'''
 head=f'''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="scroll-progress" aria-hidden="true"></div><nav class="wrap nav" aria-label="Main navigation">{logo()}<div class="nav-links" id="navigation">{nav(path)}</div><div class="nav-actions"><button id="theme" class="icon-button" type="button" aria-label="Switch color theme" hidden>☼</button><button type="button" class="icon-button menu" aria-label="Toggle navigation" aria-expanded="false" aria-controls="navigation" hidden>☰</button></div></nav></header>'''
 foot=f'''<footer class="site-footer"><svg class="footer-ornament" width="220" height="220" viewBox="0 0 220 220" fill="none" aria-hidden="true"><polygon points="110,10 197,60 197,160 110,210 23,160 23,60" stroke="currentColor"/><circle cx="110" cy="110" r="73" stroke="currentColor" stroke-dasharray="4 6"/><polygon points="110,45 167,146 53,146" stroke="currentColor"/></svg><div class="wrap footer-inner"><section class="footer-stage" aria-label="Studio signoff"><div class="footer-stage-copy"><span class="footer-stage-kicker">Design with purpose</span><p class="footer-signoff">{H(B['tagline'])}</p></div><div class="footer-stage-action"><p>Ideas, questions or feedback?</p><a href="/contact/" class="footer-cta">Contact the studio <span aria-hidden="true">→</span></a>{FOOTER_EMAIL}</div></section><div class="footer-grid"><div class="footer-identity">{logo()}<p class="footer-description">Independent software.<br>Thoughtful tools for everyday life.</p><div class="footer-store">{developer_link()}</div></div><nav class="footer-links" aria-label="Footer navigation">{footer_navigation(path)}</nav></div><div class="footer-end"><p>© {H(B['copyright_years'])} {H(DEVELOPER)}. All rights reserved. <span>Individual product licenses apply.</span></p><a class="footer-top" href="#top">Back to top <span aria-hidden="true">↑</span></a></div></div></footer>'''
 return ('<!doctype html>\n<html lang="en"><head>'+meta+'</head><body id="top">'+head+'<main id="main">'+body+'</main>'+foot+f'<script defer src="{JS_ASSET}"></script></body></html>\n').replace('↗︎','<svg class="external-arrow" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 12L12 4M5 4h7v7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
def icon(p):
 content=f'<img src="{H(p["icon"])}" alt="" width="64" height="64">' if p.get('icon') else H(p['symbol'])
 return f'<span class="app-icon" style="--pc:{p["color"]}" aria-hidden="true">{content}</span>'
def link(label,url,cl=''):
 return f'<a class="{cl}" href="{H(url)}">{H(label)} <span aria-hidden="true">{"→" if url.startswith("/") else "↗︎"}</span></a>'
def detail(p):return '/work/'+p['id']+'/'
def visual(p):
 if p.get('shots'):
  s=p['shots'][0]
  return f'<div class="art"><div class="screen"><div class="window-bar" aria-hidden="true"><i></i><i></i><i></i></div><img src="{s["src"]}" alt="{H(s["alt"])}"></div><p class="art-caption">Actual {H(p["name"])} workspace · {H(s.get("source","official product site screenshot"))}</p></div>'
 return f'<div class="art"><div class="product-plate" style="--pc:{p["color"]}"><div class="plate-top"><span>PROJECT {P.index(p)+1:02d}</span><span>{H(p["platform"])}</span></div><div class="plate-center">{icon(p)}<strong>{H(p["plate_label"])}</strong></div><div class="plate-bottom"><span>{H(p["status"])}</span><span>{H(" / ".join(p["tags"][:2]))}</span></div></div><p class="art-caption">Product identity · not an app screenshot</p></div>'
def card(p):
 tagstr=' '.join(p['tags'])
 return f'<article class="card" id="{p["id"]}" data-category="{p["category"]}" data-search="{H(tagstr)}" style="--pc:{p["color"]}"><div class="card-head">{icon(p)}<div class="card-content"><h3>{H(p["name"])}</h3><span class="card-platform">{H(p["platform"])}</span></div></div><p class="card-description">{H(p["short"])}</p><div class="card-status"><span class="meta">{H(p["status"])}</span>{store_cta(p,compact=True)}</div><div class="card-links"><a class="detail-link" href="{detail(p)}">Explore {H(p["name"])} <span aria-hidden="true">→</span></a></div></article>'

def groups(ps,home=False):
 out=[]
 for kind,label,url in GROUPS:
  items=[p for p in ps if p['kind']==kind]
  if not items:continue
  gid=url.strip('/')
  out.append(f'<section class="directory-group" id="{gid}" aria-labelledby="title-{gid}"><div class="group-header"><h3 id="title-{gid}">{label} <span class="meta" data-group-count>{len(items)}</span></h3>'+ (f'<a href="{url}">All {label.lower()} →</a>' if home else '') +'</div><div class="grid">'+''.join(card(p) for p in items)+'</div></section>')
 return '<div id="directory">'+''.join(out)+'</div>'
def controls(ps):
 return '<div id="project-tools" class="directory-tools" hidden><div class="filters" role="group" aria-label="Filter projects">'+''.join(f'<button class="filter" type="button" data-filter="{k}" aria-pressed="{str(k=="all").lower()}">{v}</button>' for k,v in [('all','All'),('experiments','Experimental'),('coming-soon','In development')])+'</div><label class="search"><span aria-hidden="true">⌕</span><input type="search" id="search" aria-label="Search projects" placeholder="Search projects…" autocomplete="off"></label></div><p id="results" class="results" role="status" aria-live="polite">'+str(len(ps))+' projects</p>'
def empty():return '<div id="empty" class="empty" hidden><strong>No matching projects.</strong><p>Try another search or category.</p><button type="button" id="reset" class="button">Reset filters</button></div>'
def page_ornament():
 return '<div class="page-geometry" style="position:absolute;inset:0;overflow:hidden;pointer-events:none" aria-hidden="true"><svg width="250" height="250" viewBox="0 0 240 240" fill="none"><polygon points="120,18 206,68 220,164 148,220 48,196 22,98" stroke="currentColor" stroke-width="1"/><circle cx="120" cy="120" r="64" stroke="currentColor" stroke-width="1" stroke-dasharray="3 5"/></svg><svg width="110" height="110" viewBox="0 0 220 220" fill="none"><polygon points="110,24 202,192 18,192" stroke="currentColor" stroke-width="1"/></svg></div>'
def title_section(eyebrow,title,desc):
 return f'<section class="page-head architectural-surface" style="position:relative;overflow:hidden">{page_ornament()}<div class="wrap"><span class="eyebrow">{H(eyebrow)}</span><h1>{H(title)}</h1><p>{H(desc)}</p></div></section>'
def page_fragment(name):return (ROOT/'studio/content/pages'/(name+'.html')).read_text(encoding='utf-8').rstrip('\n')
def write(path,text):
 target=ROOT/('index.html' if path=='/' else path.strip('/')+'/index.html' if path.endswith('/') else path.strip('/'))
 target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8')
home_content=json.loads((ROOT/'studio/content/pages/home.json').read_text(encoding='utf-8'))
discipline_strip=''.join(f'<span>{H(v)}</span>' for v in home_content['discipline_strip'])
marquee=f'<div class="studio-discipline-band" aria-label="Studio design principles"><div class="discipline-ribbon"><div class="discipline-viewport" tabindex="0" aria-label="Studio design principles"><div class="discipline-track"><div class="discipline-group" id="discipline-labels">{discipline_strip}</div><div class="discipline-group discipline-clone" aria-hidden="true">{discipline_strip}</div></div></div><span id="discipline-description" hidden>Press Enter or Space to pause or resume the scrolling text.</span></div></div>'
home=f'''<section class="studio-hero studio-hero-editorial" style="position:relative;overflow:hidden" aria-labelledby="studio-title"><div class="hero-geometry" style="position:absolute;inset:0;overflow:hidden;pointer-events:none" aria-hidden="true"><svg width="400" height="400" viewBox="0 0 240 240" fill="none"><polygon points="120,18 206,68 220,164 148,220 48,196 22,98" stroke="currentColor" stroke-width="1"/><circle cx="120" cy="120" r="64" stroke="currentColor" stroke-width="1" stroke-dasharray="3 5"/></svg><svg width="240" height="240" viewBox="0 0 220 220" fill="none"><polygon points="110,24 202,192 18,192" stroke="currentColor" stroke-width="1"/></svg></div><div class="wrap studio-hero-inner"><div class="studio-hero-status"><span class="studio-status-pill"><span aria-hidden="true"></span>{H(home_content["eyebrow"])}</span></div><div class="studio-hero-masthead"><h1 id="studio-title"><span>{H(home_content["headline_first"])}</span><span>{H(home_content["headline_second"])}</span></h1></div><div class="studio-hero-bottom"><div class="studio-hero-copy"><p class="studio-hero-tagline">{H(B["tagline"])}</p><p class="lead">{H(home_content["intro"])}</p></div><div class="actions"><a class="button primary" href="/apps/">{H(home_content["primary_label"])} →</a><a class="button" href="/about/">{H(home_content["about_label"])} →</a></div></div></div></section>{marquee}'''

home+=f'<section class="wrap section studio-approach" id="approach" aria-labelledby="approach-title"><span class="eyebrow">Studio approach · 04</span><div class="section-head"><h2 id="approach-title">{H(home_content["approach_title"])}</h2><p>{H(home_content["approach_intro"])}</p></div><div class="principle-grid">'+''.join(f'<div class="principle"><span class="principle-number" aria-hidden="true">{i+1:02d} · {H(v["label"])}</span><h3>{H(v["title"])}</h3><p>{H(v["text"])}</p></div>' for i,v in enumerate(home_content['principles']))+'</div></section>'
home+=f'<section class="section studio-work-link" id="projects"><div class="wrap about-teaser"><div><span class="eyebrow">Explore the work</span><h2>{H(home_content["portfolio_title"])}</h2></div><div><p>{H(home_content["portfolio_intro"])}</p><a href="/apps/" class="text-link">View our apps →</a></div></div></section>'
# Legacy active-product fragment anchors are only exposed if explicitly requested.
for product in P:
 home+=f'<div class="legacy-fragment wrap" id="{H(product["id"])}"><p>This project now has its own page. <a href="{detail(product)}">Open product page →</a></p></div>'
# Archived fragments still resolve without competing directory or marketing exposure.
for archived in D['legacy_profiles']:
 home+=f'<div class="legacy-fragment wrap" id="{H(archived["id"]) }"><p>This is an archived listing, not a listed studio product. <a href="{detail(archived)}">Open saved project page →</a></p></div>'
home+=developer_card()
home+=f'<section class="section" id="contact"><div class="wrap about-teaser"><div><span class="eyebrow">Get in touch</span><h2>{H(home_content["invitation_title"])}</h2></div><div><p>{H(home_content["invitation_text"])}</p><a href="/contact/" class="text-link">Contact the studio →</a></div></div></section>'
write('/',wrap(home,'/',NAME+' — Independent Android & web apps',f'{NAME} builds practical Android and web apps around everyday needs, with considered design, straightforward controls and purposeful technology.'))
for kind,label,url in GROUPS:
 ps=[p for p in P if p['kind']==kind]
 descs={'app':'Four lightweight, practical projects from The Offbeat Studio. Experimental builds, restricted alphas and development prototypes are labeled clearly.'}
 write(url,wrap(title_section('Portfolio / '+label,label,descs[kind])+'<section class="wrap section">'+controls(ps)+groups(ps)+empty()+'</section>',url,label+' | '+NAME,descs[kind],[ORG,WEBSITE,ITEMS]))
for p in P:
 path=detail(p);label={'app':'Apps','game':'Games','service':'Services'}[p['kind']];parent='/'+label.lower()+'/'
 body=f'<section class="detail-hero architectural-surface" style="--pc:{p["color"]};position:relative;overflow:hidden">{page_ornament()}<div class="wrap"><div class="breadcrumb"><a href="/">Studio</a><span aria-hidden="true">/</span><a href="{parent}">{label}</a><span aria-hidden="true">/</span><span>{H(p["name"])}</span></div><div class="detail-head"><div>{icon(p)}<p class="meta">{H(p["status"])} · {H(p["platform"])}</p><h1>{H(p["name"])}</h1><p class="claim">{H(p["headline"])}</p><p class="lead">{H(p["short"])}</p><p class="meta">Made by {H(DEVELOPER)}</p><div class="actions">'+''.join(link(a,b,'button primary' if i==0 else 'button') for i,(a,b) in enumerate(p['links'][:1]))+store_cta(p)+'</div></div>'+visual(p)+'</div></div></section>'
 body+=product_nav(p,path)+product_highlights(p)
 if p.get('shots'):
  body+='<section class="section"><div class="wrap"><div class="section-head"><h2>Inside the product.</h2><p>Actual screenshots from the official product website or tested development preview.</p></div><div class="gallery">'+''.join(f'<figure><img loading="lazy" src="{H(s["src"])}" alt="{H(s["alt"])}"><figcaption>{H(s["alt"])}</figcaption></figure>' for s in p['shots'])+'</div></div></section>'
 if p['id']=='open-browser':
  app={'@type':'SoftwareApplication','name':p['name'],'applicationCategory':'BrowserApplication','operatingSystem':'Android','softwareVersion':RELEASE_DATA['version'],'url':BASE+path.lstrip('/'),'downloadUrl':APK,'publisher':{'@id':BASE+'#studio'},'description':p['description']}
  write(path,wrap(body,path,p['name']+' | '+NAME,p['description'],[ORG,WEBSITE,{'@type':'WebPage','name':p['name'],'url':BASE+path.lstrip('/')},app]))
 else: write(path,wrap(body,path,p['name']+' | '+NAME,p['description']))
 aboutpath=path+'about/'
 aboutbody=title_section('Product / About','About '+p['name']+'.','Who this product is for, how it is intended to work, and what remains in development.')+product_nav(p,aboutpath)+'<section class="wrap section detail-content"><div class="article-body">'+''.join(f'<h2>{H(h)}</h2><p>{H(t)}</p>' for h,t in about_content(p))+f'</div><aside class="factbox"><div><p class="meta">Developed by</p><p>{H(DEVELOPER)}</p></div><div><p class="meta">Status</p><p>{H(p['status'])}</p></div><div><a class="text-link" href="{path}">Product overview →</a></div><div><a class="text-link" href="/privacy/">Studio website privacy →</a></div></aside></section>'
 write(aboutpath,wrap(aboutbody,aboutpath,'About '+p['name']+' | '+NAME,'Learn who '+p['name']+' is designed for, what is tested or planned, its privacy boundaries, and current availability.'))
 render_resources(p,wrap,title_section,write,NAME)
# These direct deep links remain available, but are excluded from the directory, index and discovery metadata.
for archived in D['legacy_profiles']:
 path=detail(archived)
 body=title_section('Archived listing',archived['name'],'This previous project listing is retained for existing links and is not part of the current featured studio portfolio.')+'<section class="wrap section"><a class="button" href="/apps/">Explore current studio apps →</a></section>'
 write(path,wrap(body,path,archived['name']+' | Archived listing','An archived listing retained for compatibility.',robots='noindex,follow'))
for path,label in [('/games/','Games'),('/upcoming/','Archived section'),('/services/','Archived section')]:
 write(path,wrap(title_section('Archived category',label,'This category is not included in the current studio portfolio. Existing project websites remain independently accessible.')+'<section class="wrap section"><a class="button" href="/">Return to the studio →</a></section>',path,label+' | Archived category','Archived studio category; existing external project websites remain available.',robots='noindex,follow'))
about=title_section('Independent software studio','We make useful apps.',DEVELOPER+' develops Android and web software around real everyday problems. Our approach is straightforward: thoughtful design, useful features and transparent progress.')+page_fragment('about')
about+=developer_card()
write('/about/',wrap(about,'/about/','About | '+NAME,'The independent studio’s approach to practical Android and web software, privacy, and verified release status.'))
privacy=title_section('Studio / Privacy','Privacy.','This page explains the data handling of the studio portfolio website, not the policies of individual apps or third-party websites.')+page_fragment('privacy')
write('/privacy/',wrap(privacy,'/privacy/','Website privacy | '+NAME,'How the static studio portfolio handles site preferences, hosting, product links and contact information.'))
if CONTACT_ACTIVE:
 email_row=f'<div class="contact-row"><h2>Studio email</h2><p>Email {H(DEVELOPER)} for general enquiries. This is an inbound studio contact address; do not include passwords, personal documents or private account details.</p><a href="mailto:{H(EMAIL)}">{H(EMAIL)}</a></div>'
 email_notice='For general enquiries, use the studio email above.'
else:
 email_row=f'<div class="contact-row"><h2>Studio email</h2><p>Our new studio email is being configured. It is not currently a verified way to reach the studio.</p><span class="pending-contact"><span>{H(EMAIL)}</span><small>Activation pending</small></span></div>'
 email_notice='No active general inbox or contact form is available yet.'
contact=title_section('Get in touch','Contact the studio.','For product feedback, app ideas and studio enquiries.')+page_fragment('contact').replace('{{EMAIL_ROW}}',email_row).replace('{{EMAIL_NOTICE}}',H(email_notice))
write('/contact/',wrap(contact,'/contact/','Contact | '+NAME,'Studio contact channel status and product information. No contact form or payments.'))
support=title_section('Help and guidance','Help centre.','Find the appropriate product information, understand preview status and prepare safe, useful feedback.')+page_fragment('support')
write('/support/',wrap(support,'/support/','Help centre | '+NAME,'Product preview guidance, safe feedback, installation information and contact availability.'))
faq_data=json.loads((ROOT/'studio/content/pages/faq.json').read_text(encoding='utf-8'))
faq_desc=faq_data['description']
faq_body=title_section('Studio / Questions','Frequently asked questions.',faq_desc)+'<section class="wrap section detail-content"><div class="article-body"><div class="faq-list">'+''.join(f'<details><summary>{H(item["question"])}</summary><p>{H(item["answer"])}</p>'+ (f'<p><a class="text-link" href="{H(item["link"])}">{H(item["label"])} →</a></p>' if item.get('link') else '')+'</details>' for item in faq_data['questions'])+'</div></div><aside class="factbox"><p class="meta">Still have a question?</p><p>Use the studio contact page or the support section of the specific product.</p><a class="text-link" href="/contact/">Contact the studio →</a><a class="text-link" href="/apps/">Explore apps →</a></aside></section>'
faq_graph={'@type':'FAQPage','@id':BASE+'faq/#page','url':BASE+'faq/','name':'Studio FAQ','mainEntity':[{'@type':'Question','name':q['question'],'acceptedAnswer':{'@type':'Answer','text':q['answer']}} for q in faq_data['questions']]}
write('/faq/',wrap(faq_body,'/faq/','Frequently asked questions | '+NAME,faq_desc,[ORG,WEBSITE,faq_graph]))
# Studio resources are separately editable, evidence-based pages, not duplicated product overviews.
STUDIO_RESOURCES={'philosophy':'philosophy','whats-new':'whats-new','choose':'choose','security':'security'}
for slug,filename in STUDIO_RESOURCES.items():
 data=json.loads((ROOT/'studio/content/pages'/(filename+'.json')).read_text(encoding='utf-8'));path='/'+slug+'/'
 body=title_section(data['eyebrow'],data['title'],data['description'])
 if slug=='choose':
  body+='<section class="wrap section guide-choices" aria-labelledby="choose-title"><div class="section-head"><h2 id="choose-title">Compare by purpose.</h2><p>Current documented platforms and availability, not a promise of future features.</p></div><div class="choice-grid">'+''.join(f'<article class="choice-card"><span class="eyebrow">{H(item["status"])}</span><h3>{H(item["name"])}</h3><p>{H(item["purpose"])}</p><dl><dt>Platform</dt><dd>{H(item["platform"])}</dd><dt>Network and data</dt><dd>{H(item["network"])}</dd></dl><div class="actions"><a class="button" href="{H(item["link"])}">Product details →</a><a class="text-link" href="{H(item["privacy"])}">Privacy →</a></div></article>' for item in data['choices'])+'</div></section>'
 if data.get('sections'):
  body+='<section class="wrap section detail-content"><div class="article-body">'+''.join(f'<h2>{H(item["heading"])}</h2><p>{H(item["text"])}</p>'+ (f'<a class="text-link" href="{H(item["link"])}">{H(item["label"])} →</a>' if item.get('link') else '') for item in data['sections'])+'</div><aside class="factbox">'+''.join(f'<a class="text-link" href="{H(item["href"])}">{H(item["label"])} →</a>' for item in data['related'])+'</aside></section>'
 write(path,wrap(body,path,data['seo_title']+' | '+NAME,data['description']))
write('/404.html',wrap(title_section('404','Page not found.','This address may have moved or may no longer be available.')+'<section class="wrap section not-found"><a href="/" class="button primary">Return to the studio →</a></section>','/404.html','Page not found | '+NAME,'This page is unavailable. Return to the official studio portfolio.',robots='noindex,follow'))
paths=['/']+[url for _,url in NAV]+['/support/','/faq/','/privacy/']+['/'+name+'/' for name in STUDIO_RESOURCES]+[detail(p) for p in P]+[detail(p)+'about/' for p in P]+[path for p in P for path in resource_paths(p)]
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{H(BASE+path.lstrip("/"))}</loc></url>\n' for path in paths)+'</urlset>\n')
(ROOT/'llms.txt').write_text('# '+NAME+'\n\nIndependent Android and web software studio. Product statuses are explicitly labeled.\n\n## Studio\n- [Homepage]('+BASE+')\n'+''.join(f'- [{label}]({BASE+url.lstrip("/")})\n' for label,url in NAV)+'- [Support]('+BASE+'support/)\n- [Studio FAQ]('+BASE+'faq/)\n'+''.join('- ['+json.loads((ROOT/'studio/content/pages'/(f+'.json')).read_text())['seo_title']+']('+BASE+slug+'/)\n' for slug,f in STUDIO_RESOURCES.items())+'- [Privacy]('+BASE+'privacy/)\n'+('- [Official public Google Play developer profile]('+profile_url()+') — individual app listings are not yet verified.\n' if profile_url() else '')+'\n## Products\n'+''.join(f'- [{p["name"]}]({BASE+detail(p).lstrip("/")}): {p["status"]}. {p["description"]}\n' for p in P)+'\n## Product resources\n'+''.join(f'- [{p["name"]} — {label}]({BASE+detail(p).lstrip("/")+suffix})\n' for p in P for label,suffix in product_sections(p)[1:])+'\nNo search placement or release date is guaranteed.\n')
# The legacy root alias redirects locally to preserve query and hash; canonical URL follows the studio.
legacy=ROOT/'goodbyte-studio-site'
legacy_index=legacy/'index.html'
import re
legacy_index.write_text(re.sub(r'(<link rel="canonical" href=")[^"]+(")',lambda m:m[1]+H(BASE)+m[2],legacy_index.read_text()),encoding='utf-8')
(legacy/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+H(BASE)+'</loc></url></urlset>\n',encoding='utf-8')
robots=ROOT/'robots.txt'
robots.write_text(re.sub(r'(?m)^Sitemap: https?://[^/]+/sitemap\.xml$',lambda m:'Sitemap: '+BASE+'sitemap.xml',robots.read_text()),encoding='utf-8')
print(f'Generated {len(paths)} indexable studio pages and 404; independent product routes untouched.')
