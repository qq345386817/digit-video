# Dig It

Useful stills. A simpler video workflow.

## Content Fundamentals

Lead with video-to-images, not a video editor or an AI promise. Explain the output before the controls. Mac supports batch folders, sampling and source-frame review; iPhone and iPad process one video at a time. Keep those differences explicit. Do not imply that the separate, unpublished CLI ships with the App Store app. Download links must target App Store ID `6508171056`.

## Visual Foundations

`tokens.json` is the source of truth. `python3 tools/build_site_design.py` generates the website's `style/tokens.css`; never maintain a second hand-edited token sheet. `primary` and `accent` follow the native app's `Color.main` and `Color.mainAccent`, rounded to 8-bit sRGB. Existing warm `bg`, `text`, `muted` and `warm` colors retain the icon's purple-and-gold identity. Light and dark are equally supported.

Use `text` for headings, `muted` for prose and `primary` for actions. Pair primary fills with `on-primary`. `border` and `stage-border` are decorative, not focus indicators: use `accent` on the canvas and `stage-focus` in the studio. `warm` decorates frame markers, never small text on white. Alternate the warm canvas and `bg-tint` with one deep-purple Output Studio and a dark closing card. Keep `glow-primary` and `glow-warm` behind product stages, not behind whole pages. Use `surface-glass` only for the sticky header.

Use Avenir Next where available, then Apple system fonts, Avenir and Trebuchet MS; language-appropriate browser fallbacks render other scripts. No remote font request is required. Display type is responsive with more open leading for CJK and Arabic. Timecodes use tabular monospace digits and retain their source order in RTL text. Body copy is 16px with 1.7 line height; long documentation stays near 76 characters per line. Space follows the 8px scale. Cards use `radius-md`; primary actions remain pill-shaped. Controls target at least 44px. Use `ease-out-expo` for one-time reveals and soft stage swaps; let users opt out of motion and start the sample playback themselves.

## Imagery And Iconography

Use the real `images/app-icon.png` unchanged, never a redrawn logo. Existing Mac screenshots and the contact sheet are real product examples, not interactive controls. Captions distinguish English interface examples from localized screenshots. Web demos use only real Big Buck Bunny source frames and are clearly marked as non-destructive examples, not the native app. Retain nearby Blender Foundation / CC BY 3.0 attribution. `images/CREDITS.txt` and `tools/demo-media.json` record the sources.

The real App Store glyph remains `images/app-store-icon.svg`. Decorative small icons use inline stroke SVG with `aria-hidden="true"`; meaningful icon-only controls need accessible names. Do not use emoji as interface icons.

## Patterns And Source Inventory

- Download action: filled `primary` pill with App Store glyph and readable text; secondary links use a bordered pill.
- Product stage: real Mac screenshot and a sticky transition to consecutive frame comparison; no invented app UI, fabricated metrics, ratings or reviews. Stack both panels on small screens.
- Output Studio: dark, with `stage-surface` controls, a warm keyline and four progressively enhanced panels. Every panel has meaningful static content without JavaScript.
- Workflow: numbered import, review and export steps with distinct SVG illustrations. Pair asymmetric capability tiles with actual localized Mac and iPhone captures.
- Guides: linked title, concise description and visible arrow; an entire guide card can be a link.
- Documentation: readable panels, explicit headings, scrollable command examples and native `details` FAQs.
- Navigation: language paths remain crawlable; switching locale keeps the equivalent page. Arabic uses logical CSS and RTL.

Inventory: 19 color tokens across two themes, 6 type styles, 6 spacing tokens, 4 radii, 5 shadow and glow tokens, and 4 motion tokens. The website references existing product images, 15 video stills and an offline vector QR. The site uses semantic HTML, CSS and one dependency-free homepage script.

No font files exist in the source. The design canvas uses the production asset paths in the local site preview; no duplicate binaries or invented media-library IDs are stored.
