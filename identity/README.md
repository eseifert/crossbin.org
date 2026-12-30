# Crossbin visual identity proposal

The C is an open package. Its diamond is the binary under inspection. The same diamond can sit beside a changed dependency in a release comparison. Keep it rare so it draws the eye to the change.

## Assets

- The logo combines the symbol and lowercase name. The mark is the symbol alone. Light and dark refer to the background. Mono is for single-ink reproduction.
- The SVG wordmark uses outlined Poppins Bold with tighter spacing. It needs no font download. Use Crossbin in prose.
- Leave a quarter of the symbol height clear on every side. At widths below 120 px use the symbol alone. The favicon has a slightly larger core. Its SVG adapts to dark mode. The transparent PNGs assume a light background.
- concept.png is a generated direction study. Use the SVGs and CSS tokens for production artwork. The terminal example is illustrative.

## Website

Use IBM Plex Sans for headings and body, IBM Plex Mono for commands, rule IDs and versions. Fonts are not bundled. Start with a 56/60 px headline on desktop, 36/40 on mobile, 18/28 body and 15/24 code. Use 4 px spacing increments, 24 px gutters and a 1120 px content limit. Keep paragraphs under 70 characters per line.

The homepage answers one question first. What could break for a user after a successful build? Pair the headline with “Crossbin checks Windows, macOS and Linux release packages for compatibility problems before you ship.” Show a real comparison beside it. On narrow screens the example follows the primary action. Keep the same example in the quickstart and link the finding to its rule page.

## Reports and docs

Give each finding a short title, affected file, previous and current requirements, and a sentence explaining who is affected. For example, a glibc minimum that rises from 2.28 to 2.34 can exclude users on 2.31. Verify terminal transcripts against the published CLI before launch.

Use navy buttons with ivory labels on light backgrounds and reverse them on dark backgrounds. Underline links. Use the link color for a 3 px keyboard focus outline with a 3 px offset. Reserve vivid orange for the symbol or highlighting on navy. Use the darker warning token for small warning text on ivory.

Pair every severity with its written label and a distinct shape. Keep unchecked items visible, and distinguish accepted findings from passed checks. Use teal for confirmed passing checks, red for errors and muted text for context. Hairlines separate sections. They should never be the sole indicator of a control or its state.
