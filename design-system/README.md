# The Offbeat Studio design system

This folder is the reusable public design reference for the studio and its individual app pages. It is not a second website. The same canonical source and artwork are used by every generated page. See [DESIGN.md](../DESIGN.md) for the design philosophy and implementation rules.

## Canonical references
- [tokens.json](tokens.json): editable color, typography, spacing and motion reference, including both modes.
- [tokens.css](tokens.css): actual shared CSS variables imported by [site.css](../assets/studio/site.css). Edit these together and run contrast tests.
- [Approved offset-O SVG (ink/lime)](../assets/brand-mark-dark.svg), [approved light SVG](../assets/brand-mark-light.svg), [app icon PNG](../assets/brand-mark.png), [wide brand header](../assets/studio/brand-header.jpg), [social card](../assets/social-preview.png). Do not duplicate, redraw or recolor the mark without approval.
- [Per-page content guide](../studio/content/README.md), [catalog](../studio/catalog.json), [Play availability config](../studio/play-store.json), [generator](../studio/build.py).

## Create a page with an AI coding assistant
Give it DESIGN.md, this folder and the existing per-page content guide. Specify the purpose and verified facts first, then add or revise the individual content file under studio/content. Use the common generator, shared tokens and existing components. Do not import a generated Tailwind/CDN page, duplicate header/footer, add another site, embed private keys, publish unverifiable screenshots, or modify the domain/hosting. Follow the current catalog and only link verified public destinations. Run the documented static and Chromium tests; review screenshots at 320, 390, 768 and 1440 pixels in both modes before requesting publication.
