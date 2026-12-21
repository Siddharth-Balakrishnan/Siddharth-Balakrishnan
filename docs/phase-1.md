# Phase 1: static visual identity

The artwork follows `design-reference.png` through a near-black console, mint borders and prompts, amber warning accents, compact monospace type, pixel penguins, server racks, terminal commands, and horizontal section rhythm. It is original modular artwork, not a flattened copy. The README keeps essential profile text and links outside SVGs.

## Preview

Open `preview/index.html` in a browser. It uses the committed README asset paths and representative Markdown styling. The desktop and mobile captures are in `preview/screenshots/`. This local page is a visual approximation of GitHub Markdown, not GitHub's own renderer.

Regenerate the original artwork and GIF alternatives:

```sh
python3 scripts/build_static_assets.py
```

The generator uses Pillow for the tiny GIF alternatives. The four SVGs have no script, remote fonts, external CSS, or `foreignObject`. Each has a `viewBox`, a useful default frame, and a reduced-motion CSS rule. The header cursor blinks; service and rack LEDs pulse; one cable activity dot appears occasionally. The GIFs are preview-only alternatives and are not embedded in README.md; this avoids duplicate motion while preserving the option to replace SVG motion if GitHub strips it. GIFs carry no data.

## Render limits and decisions

GitHub documents that SVGs in its viewer do not support inline animation. Profile README image processing can also differ from a local browser. Chrome rendered the SVG artwork in the local preview at 1440px and 390px widths, but these screenshots alone do not prove that time-based SVG animation survives GitHub's image pipeline. The GIFs use actual frame changes and are the fallback candidates. A profile-page check after publication will determine whether to substitute them, with the static SVG art still retaining useful content.

The project listing links only to the supplied DeshRan website and the verified public SignLearn repository. Sightline, Vectr, and CAI server remain unlinked. No GitHub statistics or mock data are in the README.

Technology names are text in Phase 1, avoiding license and external asset uncertainty. Small repository-hosted logos can be considered with confirmed licenses in a later phase if they improve readability.

## Phase 1 refinement

The owner supplied descriptions for both new projects. VR Level ONE is a VR onboarding environment designed to assess motion sickness and discomfort; ExtroVerse is an immersive zoo featuring dinosaurs and endangered species. Historical index entries mention `VR-Level-01` and `ExtroVerse` under this GitHub account, but both repository URLs now return 404. Neither project is linked because its historical repository URL currently returns 404.

The three toolchain categories use small repository-hosted Devicon brand SVGs downloaded from pinned commit `32fe1d3b3f36ad11f90ab94f7db59738139c2bf6`. Devicon is MIT licensed; brand marks remain the respective owners' trademarks. The icons identify named products and imply no endorsement. ONNX Runtime is text-only because a suitable Devicon asset was unavailable. `scripts/fetch_toolchain_icons.py` records the source paths. The Linux plain variant is used to keep size down.
