# AITS DocFlow Architecture Explorer

This is the Capstone 02 edition of the Capstone 01 interactive architecture explorer. It reuses the original AITS interface, theme styles, logo, color palette, focus drawer, fit/zoom/pan/full-screen behavior, and signature. The content and routing geometry describe DocFlow Enterprise's final serverless architecture, not Capstone 01's network or compute infrastructure.

## Open and explore

Open `../index.html` in a modern browser. The standalone HTML includes all artwork, styles, data and scripts; the explorer itself has no runtime dependency on AWS, the network or a third-party library. Official AWS documentation links require internet access only when followed.

- The default desktop view fits the diagram into the available viewport without an open drawer. On a small display, the existing AITS behavior prioritizes readable zoom; press **Fit** for the full diagram.
- **About** opens an optional project overview, purpose, architecture and usage explanation. The main diagram remains available.
- Choose **Overview**, **Document Processing**, **Identity & Security**, or **Reliability & Operations**.
- Click any service card, or focus it with Tab and press Enter/Space. The selected card and related components highlight; unrelated nodes dim. The right-side drawer provides an educational overview of the service, its specific purpose in DocFlow, deployment configuration, a numbered explanation of how it works, and security where relevant. AWS service titles and names in the explanations link directly to official AWS documentation in a new tab. Press Escape or × to close. Related-component buttons remain in the explorer and can jump to another view.
- The footer legend distinguishes request (blue), data (green), workflow (orange), operations (purple), and security (dashed red). Dots animate direct event/data/telemetry paths when focused; dashed policy relationships do not imply packet traffic. Pause motion is available when such paths are selected; reduced-motion preference is respected.
- Dark navy is the initial theme; light mode is selectable. The shared AITS theme preference is retained where local browser storage is available.
- Use zoom, pan, Fit or full screen. On narrow screens the drawer overlays the canvas and the navigation can scroll.

This is a portfolio explanation: there are no live AWS calls, credentials, live metrics or control actions. Historical validation evidence remains in the original Capstone 02 project documentation and screenshots rather than the component explanations. See `../../docs/TESTING.md`, `../../docs/SECURITY.md` and `../../docs/OPERATIONS.md` for evidence, scope and limitations.

## Publish or rebuild

The existing GitHub Pages address is unchanged:
https://serkanyildirim-bysrkn.github.io/AWS-Training/Labs/Capstone%20Project%2002/architecture/

The existing static architecture PNG/SVG files, GIF, MP4, project walkthrough, READMEs outside this folder, AWS deployment templates and portal remain unchanged. Copy the update archive into the repository root to replace only the explorer HTML and its source directory; if local source edits exist, review the diff first. No AWS deployment is required.

- `source/content.py` — authoritative editable component descriptions and official AWS documentation destinations.
- `source/build.py` — authoritative node/edge layout and model assembler.
- `diagram-data.json` — generated, readable metadata with routes and introductory content.
- `source/styles.css`, `source/app.js`, `source/template.html` — AITS interface source adapted for DocFlow.
- `assets/icons` — project-supplied AWS architecture artwork and provenance manifest; employee light/dark variants retained from Capstone 01.
- `assets/logo.png` — original Capstone 01 AITS logo.

From this directory run `python source/build.py`. It regenerates `../index.html` and `diagram-data.json`. Run `python source/test.py` and `node source/test-logic.cjs` for model/geometry checks, script syntax and DOM-stub interaction-state and documentation-link checks. Browser-specific full-screen behavior, actual viewport layout and the new Pages publication should also be verified in a real browser.

The **by SRKN** lockup is preserved in the lower-right footer.
