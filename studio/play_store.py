"""One editable, verification-gated Google Play presence for the studio and every product."""
from pathlib import Path
import json
from urllib.parse import urlsplit,parse_qs
from html import escape
H=lambda s:escape(str(s),quote=True)
PLAY_ICON='<svg class="play-icon" width="15" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3 2.5L13 8 3 13.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>'
CONFIG=json.loads((Path(__file__).resolve().parent/'play-store.json').read_text(encoding='utf-8'))
def valid_play_url(url,path):
 if not isinstance(url,str):return False
 u=urlsplit(url);q=parse_qs(u.query)
 return u.scheme=='https' and u.netloc=='play.google.com' and u.path==path and bool(q.get('id')) and len(q['id'])==1
def profile_url():
 dev=CONFIG['developer'];url=dev.get('profile_url')
 return url if dev.get('verified_public_profile') is True and valid_play_url(url,'/store/apps/dev') else None
def developer_link():
 url=profile_url()
 if url:return '<a class="text-link play-profile-link" href="'+H(url)+'">'+PLAY_ICON+'Developer profile on Google Play ↗︎</a>'
 return '<span class="store-presence-status">Developer profile pending public listings</span>'
def developer_notice():
 if profile_url() and CONFIG['developer'].get('public_apps_observed')==0:return 'The studio’s public developer profile is available. No Android app listings are currently visible there; individual launch dates are not announced.'
 if profile_url():return 'Visit the studio’s verified public developer profile. Product availability is shown individually.'
 return 'Individual store links will appear when the official public listings are verified. No launch date is announced.'
def developer_card():
 return '<section class="wrap section studio-play-section" aria-labelledby="studio-play-title"><div class="studio-play-card"><div class="studio-play-art"><img src="/assets/studio/brand-header.jpg" width="4096" height="2304" srcset="/assets/studio/brand-header-640.jpg 640w, /assets/studio/brand-header-1280.jpg 1280w, /assets/studio/brand-header.jpg 4096w" sizes="(max-width:620px) calc(100vw - 64px), (max-width:900px) calc(100vw - 90px), 585px" loading="lazy" decoding="async" alt="The Offbeat Studio — Make things a little differently."></div><div class="studio-play-content"><span class="eyebrow">Android distribution</span><h2 id="studio-play-title">Find us on Google Play.</h2><p>'+H(developer_notice())+'</p>'+developer_link()+'</div></div></section>'
def listing_url(p):
 app=CONFIG['products'][p['id']];url=app.get('listing_url')
 return url if app.get('status')=='published' and app.get('verified_public_listing') is True and valid_play_url(url,'/store/apps/details') else None
def store_cta(p,compact=False):
 url=listing_url(p)
 if url:return '<a class="button store-cta" data-store-product="'+H(p['id'])+'" href="'+H(url)+'">'+PLAY_ICON+'Get it on Google Play ↗︎</a>'
 if compact:return '<span class="store-chip" data-store-product="'+H(p['id'])+'">'+PLAY_ICON+'Coming soon on Google Play</span>'
 return '<button class="button store-cta" type="button" data-store-product="'+H(p['id'])+'" disabled aria-disabled="true">'+PLAY_ICON+'Coming soon on Google Play</button>'
def store_availability(p):
 return '<section class="wrap section product-play-section" aria-label="Google Play availability"><div class="store-panel"><div><p class="eyebrow">Google Play</p><h2>Store availability</h2><p>'+('An official public listing is available.' if listing_url(p) else 'This product has no verified public Google Play listing or announced launch date.')+'</p></div>'+store_cta(p)+'</div></section>'
