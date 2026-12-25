# Package validation

The code shipped here preserves the three local deployment versions. During package preparation:
- Rebuilt generated templates; matched original local generated templates.
- Mocked unit-test suites: foundation 13 passed, malware-protection upgrade 18 passed, portal 27 passed.
- Static template checks for the three versions passed. Final template defines 58 resources and a 22-state workflow; conditionally omitted resources may alter deployed count.
- Relative Markdown links, SVG XML, JavaScript syntax, shell syntax and the five original demo video-container checks passed.
- Documentation revision: all 65 preserved screenshots appear inline beside their corresponding actions, each captioned and linked; all five supplied recordings are linked beside the actual test. The four original static architecture diagrams are unchanged; a four-view looping GIF and silent MP4 are added as explanatory assets.
- AWS behavior in the screenshot/video evidence is from the operator's existing live tests. The package itself was not redeployed to AWS and cleanup was not executed.

Re-run local validation from each version directory with:
```bash
python3 scripts/build_template.py
python3 tests/check_template.py
python3 -m unittest discover -s tests -v
```

The HTML explorer was validated structurally and the static renderings visually reviewed. It has not been published or tested against a live GitHub Pages deployment. The portal's live evidence separately verifies authentication, clean/blocked/failed paths and the tested identity boundary.

## Illustrated revision verification

All 65 images were verified in the rendered local Markdown-to-HTML output, with numbered captions and full-size image links. The README additionally presents five selected evidence images and the animated architecture preview. The 424 local Markdown/HTML references and section anchors were checked; the 4-frame GIF loops over 24 seconds and the silent architecture MP4 is 24 seconds. Previous source, templates, evidence images and portal video bytes were compared with the original package and left unchanged. No live GitHub rendering or Pages publication was performed.
