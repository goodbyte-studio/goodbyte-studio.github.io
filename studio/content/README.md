# Edit website content and design without duplicate sites
The canonical site is this repository. Published pages already live in separate folders; do not create duplicate Pages sites or edit generated HTML by hand, as regeneration would overwrite it.

## Per-page source files
- Studio homepage, Apps directory, Upcoming concepts and public navigation: studio/catalog.json (brand, product cards, concepts) and the clearly named home/groups/controls functions in studio/build.py.
- Studio About, Services, Privacy, Contact and Support: studio/content/pages/about.html, services.html, privacy.html, contact.html and support.html. Contact's EMAIL_ROW and EMAIL_NOTICE placeholders are populated from the brand contact switch; leave them in place.
- Every product has its own editable folder: studio/content/products/open-browser, passalong, paperfill, android-assistant.
  - overview.json: feature title, preview-scoped introduction and feature cards.
  - about.json: audience, intended use, development limits.
  - download.json (Open Browser only): exact release version, APK URL, checksum. Do not fabricate or change these without verifying the actual artifact.
  - availability.json (other apps): verified current release/registration status, not a promise.
  - privacy.json: product preview data-handling boundaries.
  - support.json: product help and FAQ.
- The common product layout lives in studio/product_pages.py; product overview/About share the studio shell in studio/build.py. The actual public output routes remain work/<id>/, work/<id>/about/, work/<id>/download/ or availability/, work/<id>/privacy/, work/<id>/support/. Existing older independent site routes remain accessible.

## Single shared UI
Edit assets/studio/site.css for styling shared across every page. Its first two :root blocks hold dark/day theme variables; studio/theme-tokens.json mirrors these for design handoff and contrast testing. Fonts are locally bundled with licenses. Brand icon/social art come from studio/brand_assets.py. Global shell, metadata, local navigation and footer come from studio/build.py. Do not duplicate CSS or header/footer markup on individual pages.

## Rebuild and verify
Run python studio/build.py after content edits, inspect generated changes, then run the static and four-viewport browser checks. Generated routes are tracked for GitHub Pages. Do not add private source, private app data, account profiles, or two different primary links to the same product. Keep direct APK and checksum links only for a verified actual release.
