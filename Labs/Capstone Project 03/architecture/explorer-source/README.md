# Architecture explorer source

This is the static portfolio visualization, not the Sentinel or DocFlow application. It retains the AITS architecture explorer interface used in Capstone 02, with a new diagram model and component descriptions for Capstone 03. All artwork, scripts and styles used by the interactive HTML are embedded; no AWS session or live API is needed.

- Published entry point: [architecture/index.html](../index.html).
- Six static views: [diagrams](../diagrams/overview.png).
- Official AWS icon provenance is recorded in `assets/icons/manifest.json`.
- `source/build.py` generates the interactive page and data model.
- `source/render.py` generates the static diagram SVGs and PNGs with Inkscape.
- `source/test.py` and `source/test-logic.cjs` validate the embedded model, SVG routes, icon bytes, local links and interactive behavior with a DOM test harness.

The diagrams are a presentation of the tested design, not an active network topology or deployment tool.
