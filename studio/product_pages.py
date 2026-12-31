"""Generate consistent studio-owned product sections from factual preview data."""
from html import escape
H=lambda s:escape(str(s),quote=True)
OPEN='open-browser'
APK='https://github.com/goodbyte-studio/Open-Browser/releases/download/v1.0-preview.2/open-browser-test2.apk'
CHECKSUMS='https://github.com/goodbyte-studio/Open-Browser/releases/download/v1.0-preview.2/SHA256SUMS.txt'
RELEASE='https://github.com/goodbyte-studio/Open-Browser/releases/tag/v1.0-preview.2'
EARLIER='https://github.com/goodbyte-studio/Open-Browser/releases/tag/v1.0-preview.1'
SHA='f5caecb96dbc45fba2d481b723d1659a6cfba1d808358b2c2101d06c9f4155db'
def base(p): return '/work/'+p['id']+'/'
def sections(p):
 return [('Overview',''),('About','about/'),('Download','download/') if p['id']==OPEN else ('Availability','availability/'),('Privacy','privacy/'),('Support','support/')]
def resource_paths(p):return [base(p)+suffix for _,suffix in sections(p)[2:]]
def product_nav(p,path):
 return '<nav class="wrap product-nav" aria-label="'+H(p['name'])+' product navigation">'+''.join(f'<a href="{base(p)}{suffix}"'+(' aria-current="page"' if path==base(p)+suffix else '')+f'>{label}</a>' for label,suffix in sections(p))+'</nav>'
# All capabilities remain explicitly scoped to a documented preview or development plan.
CONTENT={
'open-browser':{
 'headline':'Everyday desktop-layout browsing.',
 'intro':'Documented capabilities of the Test 2 Android preview; website compatibility and access requirements remain site-controlled.',
 'features':[
 ('Desktop and mobile layouts','Choose a desktop-style viewport or mobile layout. Individual website settings can be remembered.'),
 ('Organized tabs','Switch ordinary and private tabs; reopen recently closed regular tabs.'),
 ('Personal start page','Pin useful bookmarks, browse recent sites and choose your preferred search engine.'),
 ('Bookmarks and downloads','Find saved links, browsing history and downloaded files from dedicated screens.'),
 ('Private browsing options','Private tabs avoid normal local history. Cookie and storage isolation depends on supported Android System WebView features.'),
 ('Flexible reading','Adjust page text size and appearance; the preview includes supported PDF and DOCX offline viewing.')],
 'privacy':[
 ('Ordinary browser state','Ordinary browsing can retain bookmarks, regular tab state, history, cookies and local website storage when enabled. Sites decide their own sign-in and session expiry. Downloaded files may remain separately on the device.'),
 ('Private sessions','Private tabs avoid normal stored browsing history and are excluded from restored regular sessions. Separate cookie and website-storage profiles depend on compatible Android System WebView support. Private browsing does not hide traffic from websites or internet providers.'),
 ('Websites and permissions','Open Browser uses Android System WebView. Services you visit may receive network and browser information; their policies and access rules apply. Review device and site permission prompts.'),
 ('Preview boundaries','Test 2 is a separate development installation. Try non-sensitive sites first and do not share passwords, session cookies, private documents or confidential page contents for feedback. This describes the documented preview, not a final production privacy policy.')],
 'support':[
 ('Before installing','Use the exact APK and checksum on the Download page. Test 2 is debug-signed and installs separately; keep earlier installations. It starts with a fresh browser state.'),
 ('A website does not load','Check your internet connection and Android System WebView installation. Try a neutral public website first. Desktop layout does not override a site’s browser compatibility or access requirements.'),
 ('A sign-in expires','Use ordinary browsing if you want site-controlled sessions to persist. Websites may revoke or expire their own sessions.'),
 ('Prepare feedback','Record app version, Android version and steps to reproduce the problem, without credentials, private page contents or session cookies.')],
 'faq':[
 ('Does it run Windows on Android?','No. Open Browser is an Android app using Android System WebView and desktop-style layouts, not a Windows emulator.'),
 ('Does Test 2 replace my existing app?','No. Test 2 installs separately and starts fresh. There is no session migration. Do not uninstall your earlier app just to install it.'),
 ('Are private tabs completely anonymous?','No. They avoid normal local browsing history; cookie isolation depends on compatible WebView features. Websites and networks can still observe their connections.'),
 ('Is it Google Chrome?','No. Open Browser is independent and does not support the full Chrome extension ecosystem.'),
 ('Does desktop mode guarantee access?','No. Site policies, identity checks and authentication requirements still apply. Use websites only where permitted.')]
},
'paperfill':{
 'headline':'From blank form to filled PDF.',
 'intro':'Current Android and web prototypes; the complete public product is still in development.',
 'features':[
 ('Import a document','Open a supported PDF in the prototype and keep the original unchanged.'),
 ('Review form fields','Inspect supported existing PDF fields before applying information.'),
 ('Edit and export','Earlier web tests verified editable PDF form fields, review, export and reopening.'),
 ('Planned OCR','Scanned-form overlays and broader OCR are development work, not a production feature promise.'),
 ('Reusable details','The product direction includes user-controlled reusable information; web parity remains in development.'),
 ('Local processing','The supported web prototype processes documents locally in the browser.')],
 'availability':[
 ('Development status','Android and web prototypes exist. Supported PDF import, editable fields and export passed earlier private web tests. Full Android/web parity, scanned-form overlays and broader OCR remain in development.'),
 ('Public availability','The current public site is informational. A production document-processing service or complete public app release has not been announced.'),
 ('Existing preview','The original public landing information remains accessible below. It does not represent a production upload service.')],
 'legacy':('Existing website preview','https://goodbyte-studio.github.io/paper-fill-site/'),
 'privacy':[
 ('Supported prototype processing','Earlier web prototype tests used local browser processing for supported PDF forms; do not infer the same behavior for future or unrelated features.'),
 ('Sensitive documents','Use non-sensitive sample PDFs when testing. Financial, identity, medical and employer documents may contain private data. Do not share them in a feedback report.'),
 ('Editing and export','Review stored or imported information before export. Preserve an original copy and check the output before sending it anywhere.'),
 ('Release gate','The full product’s privacy and permissions must be reviewed before production release. This page describes known prototype scope, not a completed production privacy policy.')],
 'support':[
 ('Start with a supported form','Test a non-sensitive PDF with editable fields. The complete public release is not announced and scanned forms may require features still in development.'),
 ('Unexpected fields or export','Preserve the original file, review filled values, and inspect the exported copy before use. Record the document type and what did not work, not the document itself.'),
 ('What remains in development','Broader OCR and scanned-form overlays, signatures and full Android/web feature parity are not production-ready promises.'),
 ('Feedback','Describe the exact steps using synthetic or redacted sample content. Do not send confidential documents.')],
 'faq':[
 ('Is PaperFill publicly released?','No complete production app release has been announced; the public website explains the product direction.'),
 ('Can it fill scanned forms?','Broader scanned-form and OCR support is still in development. Supported PDF field workflows were tested separately.'),
 ('Should I upload my original forms?','No upload is requested on this studio website. Keep important documents private and use safe samples when testing prototypes.')]
},
'passalong':{
 'headline':'Give, request or lend useful things.',
 'intro':'Restricted alpha direction; public registration and listings are not open.',
 'features':[
 ('Give items a second home','List useful things that another person might need in the intended community-sharing flow.'),
 ('Ask for an item','Request needed items instead of assuming a purchase is required.'),
 ('Arrange a handover','The intended flow is a request, coordination and completion. Safe handover guidance is essential.'),
 ('Lending direction','Explore temporary sharing as a distinct workflow, not a paid marketplace.'),
 ('Community scope','Public listing, registration and moderation must pass release-readiness gates.'),
 ('No public signup yet','The Android and web alpha remain restricted.')],
 'availability':[
 ('Restricted alpha','Android and web alpha work exists but registration, public listings and public invitation links are not open.'),
 ('No public build or invitation','This studio page does not provide a public APK, public invite or signup. Do not provide personal details to unofficial forms.'),
 ('What must be verified','Privacy, moderation, reporting, deletion, dispute handling and locality safety need release-readiness review before an open launch.')],
 'privacy':[
 ('Listing privacy direction','Avoid including your private home address or other unnecessary sensitive details in public listings. Only information needed for an exchange should be shared.'),
 ('Contact and handover','Do not disclose personal contact or precise location information until a suitable exchange workflow and safety controls are verified. Plan safe handovers.'),
 ('Restricted alpha','Public registration and listings are not open. Data deletion, moderation, report handling and consent behavior are release-readiness requirements.'),
 ('No data collection here','This studio product page does not accept registration, listings, location or personal details. It does not replace a final app privacy policy.')],
 'support':[
 ('Current access','The alpha is restricted. This site does not offer public registration or download.'),
 ('Sharing and handover direction','The intended product flow is listing, requesting, coordinating a safe handover, and confirming completion. Do not treat it as a public marketplace.'),
 ('Safety and feedback','Report unsafe situations through appropriate available channels; moderation/reporting workflows must be verified before public launch. Never post addresses or sensitive personal details in feedback.'),
 ('Release status','Check the Availability page for the current verified status. No open public release date is announced.')],
 'faq':[
 ('Can I create an account today?','No open public registration has been announced.'),
 ('Are payments part of the launch idea?','The core concept is sharing and giving, not a paid marketplace.'),
 ('Is it open for local listings?','Public registration and public listings remain restricted while the alpha is reviewed.')]
},
'android-assistant':{
 'headline':'An assistant that starts locally.',
 'intro':'Offline-first Android assistant concept and prototypes; no public production release.',
 'features':[
 ('Offline-first direction','The aim is useful help even when an internet connection is unavailable.'),
 ('Personal routines','Explore reminders, routines and personal context with explicit user control.'),
 ('Optional online capability','Connected features are optional rather than a requirement for every action.'),
 ('Permission controls','The design direction uses narrow permissions and review-before-enable controls.'),
 ('Local processing','Local models and device compatibility need individual validation.'),
 ('Preview boundaries','No unrestricted device, call or cross-app access is promised.')],
 'availability':[
 ('In development','Offline-first Android assistant prototypes are in development. Connected and offline-only approaches have been explored.'),
 ('Current public release status','There is no announced production build, download, Android model compatibility list or Google Play launch.'),
 ('Release gates','Verify supported devices, on-device capability, permissions, memory behavior and safe user control before offering public access.')],
 'privacy':[
 ('Local-first direction','The intended experience favors local processing and explicit user control where practical. Model capability and storage behavior depend on implementation and device.'),
 ('Optional online features','Network-connected features are a separate choice. Requests sent to a connected service would be subject to that service’s data handling.'),
 ('Permission boundaries','The assistant does not promise unrestricted access to other apps, calls or device functions. Android settings, roles and permissions still apply.'),
 ('Preview scope','Full product privacy and security review must precede public release. This studio page does not collect account or assistant memory data.')],
 'support':[
 ('Current access','The assistant remains under development, with no public production download or announced launch.'),
 ('Device compatibility','Do not assume every device supports every model or action. Actual supported capabilities require device-specific validation.'),
 ('Control and permissions','Only enable permissions and automation you understand. Development prototypes should be tested with non-sensitive information and reversible actions.'),
 ('Feedback','Record the device and relevant app behavior, excluding conversation contents, private notes, keys and credentials.')],
 'faq':[
 ('Can I install the assistant today?','No public production build is announced.'),
 ('Will it work fully offline?','Offline-first is the product direction; supported actions and models will vary by device and implementation.'),
 ('Can it control everything on my phone?','No. System roles, permissions and APIs define supported capabilities; unrestricted device access is not promised.')]
}}
def product_highlights(p):
 c=CONTENT[p['id']]
 return '<section class="wrap section" id="features"><div class="section-head"><div><span class="eyebrow">Product scope</span><h2>'+H(c['headline'])+'</h2></div><p>'+H(c['intro'])+'</p></div><div class="feature-specs">'+''.join(f'<article><p class="meta">{i+1:02d}</p><h3>{H(h)}</h3><p>{H(t)}</p></article>' for i,(h,t) in enumerate(c['features']))+'</div></section>'
def article(items):
 return ''.join(f'<h2>{H(h)}</h2><p>{H(t)}</p>' for h,t in items)
def resource_layout(p,path,title,description,body,aside,title_section):
 return title_section(p['name']+' / Information',title,description)+product_nav(p,path)+'<section class="wrap section detail-content"><div class="article-body">'+body+'</div><aside class="factbox"><div><p class="meta">Product</p><p>'+H(p['name'])+'</p></div><div><p class="meta">Current status</p><p>'+H(p['status'])+'</p></div>'+aside+'<a class="text-link" href="'+base(p)+'">Product overview →</a><a class="text-link" href="/contact/">Studio contact status →</a></aside></section>'
def render_resources(p,wrap,title_section,write,studio_name):
 c=CONTENT[p['id']]; root=base(p); open_browser=p['id']==OPEN
 path=root+('download/' if open_browser else 'availability/')
 if open_browser:
  description='Verified experimental Android Test 2 build; not a production-signed Google Play release.'
  body=f'''<p class="eyebrow">Development release</p><h2>Open Browser Test 2</h2><p>1.0-preview.2 · Android 7.0+ · 21.4 MB (published preview listing)</p><p>Separate, debug-signed development preview. Actual Android emulator tests passed for navigation, bookmarks, ordinary tab persistence and private-tab exclusion from restored regular sessions. Physical-device acceptance remains pending.</p><div class="actions"><a class="button primary" href="{APK}">Download Test 2 APK ↗︎</a><a class="button" href="{RELEASE}">Release notes ↗︎</a></div><h2>Install the preview</h2><ol class="steps"><li>Download the exact APK from the published release above.</li><li>Android may ask for permission to install from the app you opened the file with. Install only a verified release you trust.</li><li>Open the separate Test 2 app. Keep earlier installations: the preview starts fresh and does not migrate cookies or sessions.</li></ol><h2>Verify the APK</h2><p>SHA-256 of the verified Test 2 APK:</p><code class="release-hash">{SHA}</code><p><a class="text-link" href="{CHECKSUMS}">Published checksums ↗︎</a> · <a class="text-link" href="{EARLIER}">Earlier preview ↗︎</a></p><h2>Update status</h2><p>A production-signed update channel and public Google Play production release are not yet established. Check the version before installing any later preview. Android System WebView and site access rules still apply.</p>'''
  title='Download the Android preview.'
  aside='<div><p class="meta">Version</p><p>1.0-preview.2</p></div><div><p class="meta">Signing</p><p>Debug-signed preview</p></div>'
 else:
  title='Availability and release status.'
  description='The current verified development status of '+p['name']+'. No unannounced downloads or public registration.'
  body=article(c['availability'])
  if 'legacy' in c:body+=f'<div class="actions"><a class="button" href="{H(c["legacy"][1])}">{H(c["legacy"][0])} ↗︎</a></div>'
  aside='<div><p class="meta">Public release</p><p>Not announced</p></div>'
 write(path,wrap(resource_layout(p,path,title,description,body,aside,title_section),path,('Download ' if open_browser else 'Availability of ')+p['name']+' | '+studio_name,description))
 for suffix,title,description,items in [('privacy/','Privacy information.','Known privacy scope and boundaries of the documented '+p['name']+' preview.',c['privacy']),('support/','Help and frequently asked questions.','Current product guidance and limitations for '+p['name']+'.',c['support'])]:
  path=root+suffix;body=article(items)
  if suffix=='support/':
   body+='<p>For the current contact channel and its verified availability, use the studio Contact page. No support ticket form or response guarantee is currently offered here.</p>'
  aside='<a class="text-link" href="/privacy/">Studio website privacy →</a>' if suffix=='privacy/' else f'<a class="text-link" href="{root}{"download/" if open_browser else "availability/"}">Release information →</a><a class="text-link" href="{root}privacy/">Product privacy →</a>'
  full=resource_layout(p,path,title,description,body,aside,title_section)
  if suffix=='support/':
   full+='<section class="wrap section" id="faq"><div class="section-head"><h2>FAQ</h2><p>Answers for the documented preview or current development status.</p></div><div class="faq-list">'+''.join(f'<details><summary>{H(q)}</summary><p>{H(a)}</p></details>' for q,a in c['faq'])+'</div></section>'
  write(path,wrap(full,path,p['name']+(' privacy' if suffix=='privacy/' else ' support')+' | '+studio_name,description))
