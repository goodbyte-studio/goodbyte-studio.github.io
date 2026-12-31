# Edit website content and design without duplicate sites
The canonical site is this repository. Published pages already live in separate folders; do not create duplicate Pages sites or edit generated HTML by hand, as regeneration would overwrite it.

## Per-page source files
- Studio homepage: studio/content/pages/home.json, brand in studio/catalog.json, plus portfolio cards on the separate Apps page. Apps directory and public navigation are generated from the same product catalog.
- Studio About, Privacy, Contact and Support: studio/content/pages/about.html, privacy.html, contact.html and support.html. Contact's EMAIL_ROW and EMAIL_NOTICE placeholders are populated from the brand contact switch; leave them in place. Studio FAQ: studio/content/pages/faq.json (questions, answers and verified related links). Separate resource files philosophy.json, whats-new.json, choose.json and security.json hold the four studio resource pages.
- Every product has its own editable folder: studio/content/products/open-browser, passalong, paperfill, android-assistant.
  - overview.json: feature title, preview-scoped introduction and feature cards.
  - about.json: audience, intended use, development limits.
  - download.json (Open Browser only): exact release version, APK URL, checksum. Do not fabricate or change these without verifying the actual artifact.
  - availability.json (other apps): verified current release/registration status, not a promise.
  - privacy.json: product preview data-handling boundaries.
  - support.json: product help and FAQ.
  - getting-started.json and release-notes.json (Open Browser only): verified preview guidance and release facts.
- The common product layout lives in studio/product_pages.py; product overview/About share the studio shell in studio/build.py. The actual public output routes remain work/<id>/, work/<id>/about/, work/<id>/download/ or availability/, work/<id>/privacy/, work/<id>/support/. Existing older independent site routes remain accessible.

## Single shared UI
Edit assets/studio/site.css for styling shared across every page. design-system/tokens.css holds the shared dark/day theme variables; design-system/tokens.json mirrors these for design handoff and contrast testing. Fonts are locally bundled with licenses. Brand icon/social art come from studio/brand_assets.py. Global shell, metadata, local navigation and footer come from studio/build.py. Do not duplicate CSS or header/footer markup on individual pages.

## Rebuild and verify
Run python studio/build.py after content edits, inspect generated changes, then run the static and four-viewport browser checks. Generated routes are tracked for GitHub Pages. Do not add private source, private app data, account profiles, or two different primary links to the same product. Keep direct APK and checksum links only for a verified actual release.

## Store presence and brand artwork
Edit studio/play-store.json only when a real public listing has been verified. The public developer profile and individual app availability are independent. Leave each missing app listing null and unverified; the generated Coming soon slot will stay disabled. The approved exact mark SVG and approved header artwork must remain the source assets; see the root README.
