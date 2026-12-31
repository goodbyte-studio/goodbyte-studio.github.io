"""Generate static studio pages, leaving all independent product routes untouched."""
from pathlib import Path
from html import escape as esc
import json, sys
sys.dont_write_bytecode=True
from product_pages import product_nav, product_highlights, resource_paths, render_resources, sections as product_sections, APK, about_content, RELEASE_DATA
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'studio/catalog.json').read_text())
B=D['brand']; P=D['products']; by={p['id']:p for p in P}; BASE=B['url']; NAME=B['name']; DEVELOPER=B['developer_name']; EMAIL=B['contact_email']; CONTACT_ACTIVE=B['contact_active']
H=lambda s:esc(str(s),quote=True)
NAV=[('Apps','/apps/'),('Upcoming','/upcoming/'),('About','/about/'),('Services','/services/'),('Contact','/contact/')]
GROUPS=[('app','Apps','/apps/')]
ORG={'@type':'Organization','@id':BASE+'#studio','name':NAME,'alternateName':DEVELOPER,'url':BASE,'logo':{'@type':'ImageObject','url':BASE+'assets/brand-mark.png'},'description':'Independent software studio exploring creative and everyday workflows.'}
if CONTACT_ACTIVE: ORG['email']=EMAIL
CONTACT_HINT='Use the studio contact page for enquiries.' if CONTACT_ACTIVE else 'Studio contact is being set up.'
FOOTER_EMAIL=f'<a class="footer-email" href="mailto:{H(EMAIL)}">{H(EMAIL)}</a>' if CONTACT_ACTIVE else ''
WEBSITE={'@type':'WebSite','@id':BASE+'#website','name':NAME,'url':BASE,'publisher':{'@id':BASE+'#studio'},'inLanguage':'en'}
ITEMS={'@type':'ItemList','@id':BASE+'#public-projects','name':'Public projects','itemListElement':[{'@type':'ListItem','position':i+1,'item':{'@type':'Thing','name':p['name'],'url':BASE+'#'+p['id']}} for i,p in enumerate(P)]}
def logo():
 return f'<a class="brand" href="/" aria-label="{H(NAME)} home"><img src="/assets/brand-mark.png" width="32" height="32" alt="">{H(NAME)}</a>'
def nav(path):
 return ''.join(f'<a href="{url}"'+(' aria-current="page"' if path==url else '')+f'>{label}</a>' for label,url in NAV)
def wrap(body,path,title,desc,graph=None,robots='index,follow,max-image-preview:large'):
 canonical=BASE+path.lstrip('/'); og=BASE+'assets/social-preview.png'
 g=graph if graph is not None else [ORG,WEBSITE,{'@type':'WebPage','@id':canonical+'#page','name':title,'url':canonical,'description':desc,'isPartOf':{'@id':BASE+'#website'}}]
 ld=json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 meta=f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><meta name="theme-color" content="#0b0c0d"><title>{H(title)}</title><meta name="description" content="{H(desc)}"><meta name="robots" content="{H(robots)}"><link rel="canonical" href="{H(canonical)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{H(NAME)}"><meta property="og:title" content="{H(title)}"><meta property="og:description" content="{H(desc)}"><meta property="og:url" content="{H(canonical)}"><meta property="og:image" content="{H(og)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{H(title)}"><meta name="twitter:description" content="{H(desc)}"><meta name="twitter:image" content="{H(og)}"><link rel="icon" type="image/png" href="/assets/brand-mark.png"><link rel="apple-touch-icon" href="/assets/brand-mark.png"><link rel="stylesheet" href="/assets/studio/site.css"><script type="application/ld+json">{ld}</script>'''
 head=f'''<a class="skip" href="#main">Skip to content</a><header class="site-header"><nav class="wrap nav" aria-label="Main navigation">{logo()}<div class="nav-links" id="navigation">{nav(path)}</div><div class="nav-actions"><button id="theme" class="icon-button" type="button" aria-label="Switch color theme" hidden>☼</button><button type="button" class="icon-button menu" aria-label="Toggle navigation" aria-expanded="false" aria-controls="navigation" hidden>☰</button></div></nav></header>'''
 foot=f'''<footer class="site-footer"><div class="wrap footer-inner"><div>{logo()}<p>© {H(B['copyright_years'])} {H(DEVELOPER)}. Product licenses are listed separately.</p>{FOOTER_EMAIL}</div><nav class="footer-links" aria-label="Footer navigation">{nav(path)}<a href="/support/">Support</a><a href="/privacy/">Privacy</a></nav></div></footer>'''
 return ('<!doctype html>\n<html lang="en"><head>'+meta+'</head><body>'+head+'<main id="main">'+body+'</main>'+foot+'<script defer src="/assets/studio/site.js"></script></body></html>\n').replace('↗︎','<svg class="external-arrow" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 12L12 4M5 4h7v7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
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
 return f'<article class="card" id="{p["id"]}" data-category="{p["category"]}" data-search="{H(tagstr)}" style="--pc:{p["color"]}"><div class="card-head">{icon(p)}<div class="card-content"><div class="meta">{H(p["status"])} · {H(p["platform"])}</div><h3>{H(p["name"])}</h3><p>{H(p["short"])}</p></div></div><div class="card-links"><a class="detail-link" href="{detail(p)}">Explore {H(p["name"])} <span aria-hidden="true">→</span></a></div></article>'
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
def title_section(eyebrow,title,desc):
 return f'<section class="page-head"><div class="wrap"><span class="eyebrow">{H(eyebrow)}</span><h1>{H(title)}</h1><p>{H(desc)}</p></div></section>'
def page_fragment(name):return (ROOT/'studio/content/pages'/(name+'.html')).read_text(encoding='utf-8').rstrip('\n')
def write(path,text):
 target=ROOT/('index.html' if path=='/' else path.strip('/')+'/index.html' if path.endswith('/') else path.strip('/'))
 target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8')
features=P
def concepts():
 return '<div class="concept-grid">'+''.join(f'<div class="card concept-card" style="--pc:{H(c['color'])}"><div class="card-head"><span class="app-icon" aria-hidden="true">{H(c['symbol'])}</span><div class="card-content"><p class="meta">Exploring concept</p><h3>{H(c['name'])}</h3><p>{H(c['summary'])}</p></div></div></div>' for c in D['concepts'])+'</div>'
slides=[];tabs=[]
for i,p in enumerate(features):
 slides.append(f'<div class="slide" data-slide="{i}" data-color="{p["color"]}"'+(' hidden' if i else '')+f'><div>{icon(p)}<p class="meta">Featured · {H(p["status"])} · {H(p["platform"])}</p><h2>{H(p["name"])}</h2><p class="claim">{H(p["headline"])}</p><p class="lead">{H(p["short"])}</p><div class="actions"><a class="button primary" href="{detail(p)}">Explore {H(p["name"])} <span aria-hidden="true">→</span></a></div></div>{visual(p)}</div>')
 tabs.append(f'<button type="button" class="feature-tab" data-select="{i}" aria-label="Show {H(p["name"])}" aria-pressed="{str(i==0).lower()}">{icon(p)}<span class="tab-label">{H(p["name"])}</span></button>')
home=f'<div class="strip"><div class="wrap"><p><strong>Product previews</strong> · Four active projects</p><a href="/apps/">Browse apps →</a></div></div><section class="feature" aria-label="Featured work"><div class="wrap feature-inner"><div class="feature-top"><h1>{H(NAME)} / Independent software</h1><span>Selected work · {H(B["year"])}</span></div>'+''.join(slides)+'<div class="feature-controls" id="feature-controls" hidden><div class="feature-tabs" role="group" aria-label="Choose a featured project">'+''.join(tabs)+'</div><div class="feature-nav"><output id="feature-count" aria-live="polite">01 / 04</output><button id="feature-prev" class="icon-button" aria-label="Previous featured project">←</button><button id="feature-next" class="icon-button" aria-label="Next featured project">→</button></div></div></div></section>'
home+='<section class="wrap section" id="projects" aria-labelledby="directory-title"><div class="section-head"><div><span class="eyebrow">Made to be useful</span><h2 id="directory-title">Explore our work.</h2></div><p>Four practical projects from The Offbeat Studio. See the verified development status of each app.</p></div>'+controls(P)+groups(P,True)+empty()+'</section>'
home+='<section class="wrap section" id="upcoming"><div class="section-head"><div><span class="eyebrow">What we are exploring</span><h2>Upcoming concepts.</h2></div><p>Early ideas only, with no announced releases, dates or downloads.</p></div>'+concepts()+'<a class="text-link" href="/upcoming/">Explore concepts →</a></section>'
# Keep previously shared home fragments usable without listing archived products.
for archived in D['legacy_profiles']:
 home+=f'<div class="legacy-fragment wrap" id="{H(archived['id'])}"><p>This is an archived listing, not a featured project. <a href="{detail(archived)}">Open saved project page →</a></p></div>'
home+=f'<section class="section" id="about"><div class="wrap about-teaser"><div><span class="eyebrow">Our approach</span><h2>{H(B["tagline"])}</h2></div><div><p>An independent studio building creative and practical software, with a preference for clear interfaces, purposeful features and honest release status.</p><a class="text-link" href="/about/">About the studio →</a></div></div></section><section class="section" id="support"><div class="wrap about-teaser"><div><span class="eyebrow">Support</span><h2>Good tools grow with good feedback.</h2></div><div><p>Check preview status, find installation information, or learn what to include in a useful feedback report. {H(CONTACT_HINT)}</p><a class="text-link" href="/support/">Ways to support →</a></div></div></section>'
write('/',wrap(home,'/',NAME+' — Independent Android & web apps',f'Explore four Android and web projects from {NAME}: Open Browser, PassAlong, PaperFill and Offline Assistant. See their preview and development status, plus upcoming concepts.',[ORG,WEBSITE,ITEMS]))
for kind,label,url in GROUPS:
 ps=[p for p in P if p['kind']==kind]
 descs={'app':'Four lightweight, practical projects from The Offbeat Studio. Experimental builds, restricted alphas and development prototypes are labeled clearly.','game':'Original interactive fiction and narrative games in development. Explore the concept and follow its progress.','service':'Explore the studio’s web design and advertising service concept. The preview is available; enquiries are not open.'}
 write(url,wrap(title_section('Portfolio / '+label,label,descs[kind])+'<section class="wrap section">'+controls(ps)+groups(ps)+empty()+'</section>',url,label+' | '+NAME,descs[kind]))
for p in P:
 path=detail(p);label={'app':'Apps','game':'Games','service':'Services'}[p['kind']];parent='/'+label.lower()+'/'
 body=f'<section class="detail-hero" style="--pc:{p["color"]}"><div class="wrap"><div class="breadcrumb"><a href="/">Studio</a><span aria-hidden="true">/</span><a href="{parent}">{label}</a><span aria-hidden="true">/</span><span>{H(p["name"])}</span></div><div class="detail-head"><div>{icon(p)}<p class="meta">{H(p["status"])} · {H(p["platform"])}</p><h1>{H(p["name"])}</h1><p class="claim">{H(p["headline"])}</p><p class="lead">{H(p["short"])}</p><p class="meta">Made by {H(DEVELOPER)}</p><div class="actions">'+''.join(link(a,b,'button primary' if i==0 else 'button') for i,(a,b) in enumerate(p['links'][:1]))+'</div></div>'+visual(p)+'</div></div></section>'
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
write('/upcoming/',wrap(title_section('Exploring ideas','Upcoming concepts.','These are early concepts, not announced releases. There are no download links, scheduled launch dates or active product repositories for these ideas.')+'<section class="wrap section">'+concepts()+'</section>','/upcoming/','Upcoming concepts | '+NAME,'Early wallpaper, focus timer and lightweight image toolkit concepts from the studio. No launches announced.'))
# These direct deep links remain available, but are excluded from the directory, index and discovery metadata.
for archived in D['legacy_profiles']:
 path=detail(archived)
 body=title_section('Archived listing',archived['name'],'This previous project listing is retained for existing links and is not part of the current featured studio portfolio.')+'<section class="wrap section"><a class="button" href="/apps/">Explore current studio apps →</a></section>'
 write(path,wrap(body,path,archived['name']+' | Archived listing','An archived listing retained for compatibility.',robots='noindex,follow'))
for path,label in [('/games/','Games')]:
 write(path,wrap(title_section('Archived category',label,'This category is not included in the current studio portfolio. Existing project websites remain independently accessible.')+'<section class="wrap section"><a class="button" href="/">Return to the studio →</a></section>',path,label+' | Archived category','Archived studio category; existing external project websites remain available.',robots='noindex,follow'))
about=title_section('Independent studio',B['tagline'],DEVELOPER+' creates practical software for everyday tasks. We prefer a small number of thoughtful products over a long list of unfinished features.')+page_fragment('about')
write('/about/',wrap(about,'/about/','About | '+NAME,'The independent studio’s approach to practical Android and web software, privacy, and verified release status.'))
services=title_section('Studio / Services','What the studio does.','Independent product development, thoughtful interface design and clear release documentation. This is a studio capability overview, not a booking or payment page.')+page_fragment('services')
write('/services/',wrap(services,'/services/','Studio services | '+NAME,'The studio’s product development, interface design and release preparation capabilities. No bookings or payment collection.'))
privacy=title_section('Studio / Privacy','Privacy.','This page explains the data handling of the studio portfolio website, not the policies of individual apps or third-party websites.')+page_fragment('privacy')
write('/privacy/',wrap(privacy,'/privacy/','Website privacy | '+NAME,'How the static studio portfolio handles site preferences, hosting, product links and contact information.'))
if CONTACT_ACTIVE:
 email_row=f'<div class="contact-row"><h2>Studio email</h2><p>Email {H(DEVELOPER)} for general enquiries. This is an inbound studio contact address; do not include passwords, personal documents or private account details.</p><a href="mailto:{H(EMAIL)}">{H(EMAIL)}</a></div>'
 email_notice='For general enquiries, use the studio email above.'
else:
 email_row=f'<div class="contact-row"><h2>Studio email</h2><p>Our new studio email is being configured. It is not currently a verified way to reach the studio.</p><span class="pending-contact"><span>{H(EMAIL)}</span><small>Activation pending</small></span></div>'
 email_notice='No active general inbox or contact form is available yet.'
contact=title_section('Get in touch','Contact.','For studio and product enquiries, use the contact details and guidance below.')+page_fragment('contact').replace('{{EMAIL_ROW}}',email_row).replace('{{EMAIL_NOTICE}}',H(email_notice))
write('/contact/',wrap(contact,'/contact/','Contact | '+NAME,'Studio contact channel status and product information. No contact form or payments.'))
support=title_section('Help and guidance','Support.','Find the appropriate product information, understand preview status and prepare safe, useful feedback.')+page_fragment('support')
write('/support/',wrap(support,'/support/','Support | '+NAME,'Product preview guidance, safe feedback, installation information and contact availability.'))
write('/404.html',wrap(title_section('404','Page not found.','This address may have moved or may no longer be available.')+'<section class="wrap section not-found"><a href="/" class="button primary">Return to the studio →</a></section>','/404.html','Page not found | '+NAME,'This page is unavailable. Return to the official studio portfolio.',robots='noindex,follow'))
paths=['/']+[url for _,url in NAV]+['/support/','/privacy/']+[detail(p) for p in P]+[detail(p)+'about/' for p in P]+[path for p in P for path in resource_paths(p)]
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{H(BASE+path.lstrip("/"))}</loc></url>\n' for path in paths)+'</urlset>\n')
(ROOT/'llms.txt').write_text('# '+NAME+'\n\nIndependent studio portfolio. Product statuses are explicitly labeled.\n\n## Studio\n'+''.join(f'- [{label}]({BASE+url.lstrip("/")})\n' for label,url in NAV)+'- [Support]('+BASE+'support/)\n- [Privacy]('+BASE+'privacy/)\n\n## Products\n'+''.join(f'- [{p["name"]}]({BASE+detail(p).lstrip("/")}): {p["status"]}. {p["description"]}\n' for p in P)+'\n## Product resources\n'+''.join(f'- [{p["name"]} — {label}]({BASE+detail(p).lstrip("/")+suffix})\n' for p in P for label,suffix in product_sections(p)[1:])+'\nNo search placement or release date is guaranteed.\n')
# The legacy root alias redirects locally to preserve query and hash; canonical URL follows the studio.
legacy=ROOT/'goodbyte-studio-site'
legacy_index=legacy/'index.html'
import re
legacy_index.write_text(re.sub(r'(<link rel="canonical" href=")[^"]+(")',lambda m:m[1]+H(BASE)+m[2],legacy_index.read_text()),encoding='utf-8')
(legacy/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+H(BASE)+'</loc></url></urlset>\n',encoding='utf-8')
robots=ROOT/'robots.txt'
robots.write_text(re.sub(r'(?m)^Sitemap: https?://[^/]+/sitemap\.xml$',lambda m:'Sitemap: '+BASE+'sitemap.xml',robots.read_text()),encoding='utf-8')
print(f'Generated {len(paths)} indexable studio pages and 404; independent product routes untouched.')
