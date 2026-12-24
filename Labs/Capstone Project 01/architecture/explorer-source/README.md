# AITS Architecture Explorer

An interactive portfolio presentation of Awesome IT Support's AWS Cloud Infrastructure. The explorer is a standalone frontend; it does not make API requests to AWS or claim to display live infrastructure health.

## Open the explorer

Open `index.html` in a current desktop or mobile browser. It contains the architecture, AWS artwork, style, component information and interaction scripts; no build or network connection is required.

- The canvas occupies the full page by default. Click or keyboard-select any component to reveal the detail panel.
- Focus mode highlights the selected component, direct routes and applicable architectural relationships while dimming unrelated resources.
- Animated dots illustrate direct request, data, or telemetry paths. Dashed security associations are not packet routes. No simulated incidents or manual failure scenarios are included in this phase.
- The detail panel presents Overview, Purpose, Configuration, Security, and How it works. Related links allow navigation to other components, including in other diagram views.
- Use Overview, Network, Data and Operations to switch the architecture view. Fit, zoom and panning help explore on smaller displays.
- Dark navy is the initial theme; the light theme is selectable and the preference is retained where browser storage is available. Press Escape to close the panel.
- Motion can be paused and honors the operating system's reduced-motion preference.

## GitHub Pages

The standalone `index.html` can be copied to a static web hosting directory or your GitHub Pages publishing directory. If integrating into a portfolio with an existing homepage, rename it to `architecture-explorer.html` and link to it from that homepage. No AWS credentials or web services are needed to host the explorer. Nothing has been published by this package.

## Source and rebuild

- `source/content.py`: editable component descriptions and actual configuration summaries.
- `source/build.py`: builds the self-contained page from the SVG architecture and the component model.
- `source/styles.css`, `source/app.js`, `source/template.html`: editable interface, themes, interactions and markup.
- `assets/diagrams`: source architecture artwork and routing geometry.
- `assets/icons`: original AWS Architecture Icon SVGs (July 31, 2026 set) and their exact-source manifest.
- `assets/logo.png`: existing AITS artwork.

Run `python source/build.py` to regenerate `index.html` and the named standalone HTML export. Run `python source/test.py` and `node source/test-logic.cjs` to validate the data, SVGs, JavaScript syntax, and focus/open/close logic.

All configuration descriptions are based on the project's V3.1 CloudFormation definition and architecture documentation. Environment-specific viewer IPv4 allowlists, account identifiers and notification recipients are intentionally excluded. AWS artwork comes from the project-supplied icon package and remains unmodified. AWS marks belong to Amazon Web Services.

This presentation documents the configured architecture and its demonstrated single-server recovery boundary, not a formal production SLA or a comprehensive security audit.

## Portfolio signature

The AITS identity remains the project brand. The discreet **by SRKN** signature appears in the lower-right footer, white and orange in dark mode with contrast-adjusted colors in light mode. The explorer does not use LabXX identifiers in its visual titles.
