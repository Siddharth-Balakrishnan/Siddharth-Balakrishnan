# Phase 4A: GitHub-native visual fidelity

The published baseline uses GitHub's ordinary Markdown headings, paragraphs, and link styling between the original console SVGs. The local Phase 3 preview styled that surrounding HTML as a terminal, so it overstated the fidelity of the published page. GitHub also controls the profile column, margins, surrounding chrome, and light/dark page colors.

The new README puts the approved whoami copy, project directory, toolchain, and each contact link inside self-contained SVG panels. The project listing has no individual borders; it reads as terminal output below one command heading. Three compact contact images sit in a centered row at standard mobile and desktop widths, wrapping naturally on narrower screens. The two verified project destinations and three contact destinations wrap their own images. A collapsed `<details>` section provides the approved content and metric definitions as selectable, accessible text. All seven projects and all three toolchain categories remain present. The old portfolio URL remains absent.

GitHub's Markdown API preserved the centered paragraph, its three linked images, ten `<picture>` elements, their `media` and `srcset` values, the `<details>` element, and the verified links in a render of the revised README. Narrow SVG variants are selected below 600 CSS pixels. At 320px, 390px, and 1280px local browser widths, all text panels fit without clipping. SVG text still scales with the image; the existing header, statistics, rack, and server room remain small on narrow phones. The rack keeps all contribution days.

The local preview is generated from `README.md` by `scripts/build_preview.py`; it applies only an approximate GitHub light/dark page shell and Markdown defaults. It does not add a terminal style to the content. Any idealized design reference is separate under `docs/design-reference.png`.

## Commands

```sh
python3 scripts/build_readme_panels.py
python3 -m pip install -r requirements-preview.txt
python3 scripts/build_preview.py
python3 -m http.server 8000
# open http://localhost:8000/preview/ or /preview/dark.html
python3 -m unittest discover -s tests -v
python3 scripts/validate_generated.py
```

The static-panel generator uses the already tracked, local logo SVGs. The preview renderer uses `markdown-it-py` only for local review; the GitHub Actions refresh workflow has no new dependency. Screenshots are ignored under `preview/screenshots/phase4a/`; prior published captures are under `preview/screenshots/live/`.

## Remaining GitHub limitations

- The branch has not been published. The new SVGs are verified in Chrome and with GitHub's Markdown API, but actual profile image proxy rendering and responsive `<picture>` selection need live review after approval.
- GitHub's SVG viewer documentation says inline SVG animation is unsupported. Existing animated SVGs and GIF alternatives remain unchanged; no animation compatibility claim is made for the revised published page.
- One earlier published capture showed an intermittent loading/broken-image state. Three repeated HEAD requests each for the current live header, statistics panel, and server-room SVG returned HTTP 200 with stable lengths. That does not prove GitHub's image proxy never fails; recheck across reloads after publication.
- GitHub controls the surrounding interface, page theme, and image spacing. The local preview approximates them, and the new panels draw their own near-black background to stay consistent in both themes.
