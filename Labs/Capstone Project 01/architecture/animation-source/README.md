# AITS animation source
Rebuild the architecture walkthrough and SVG/PNG assets with Python 3.10+, Pillow, Inkscape and FFmpeg.

```sh
python -m pip install Pillow
python source/build.py
python source/render.py
```

These commands write generated assets to `assets/`. The AWS service/resource artwork is copied unmodified from the project-supplied AWS Architecture Icons 2026-07-31 package; `source/icons/manifest.json` records exact original paths and hashes. The AITS logo is the existing project artwork. The nine scenarios and three detail views are illustrative architecture flows, not live AWS activity.

The portfolio signature is built into the lower right of each illustration and remains visible in the static and animated exports.
