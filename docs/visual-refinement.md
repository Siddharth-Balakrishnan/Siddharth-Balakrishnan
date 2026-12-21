# Visual refinement before Phase 3

The two original pixel-art scenes were generated from art direction based on `docs/design-reference.png`, then manually selected and optimized as `assets/art/header-tux.png` and `assets/art/server-room.png`. The reference is a visual guide only; neither scene contains the full reference. The optimized PNGs are embedded into the modular SVGs by `scripts/build_static_assets.py`, with independent CSS cursor and LED layers. This keeps the SVGs self-contained and gives them complete static artwork if animation is unavailable. The small GIF alternatives remain in `assets/`.

The retired portfolio link was removed from rendered README and preview content. The contact line now has only LinkedIn, email, and GitHub. Verified DeshRan and SignLearn links are attached directly to their directory names; the other five projects remain unlinked.

The stats and rack commands are inside their SVGs, so duplicate Markdown headings were removed. The rack retains its narrower four-row layout to preserve mobile day-unit legibility. Technology labels remain in three categories. Four dark Devicon marks have a warm light backing rectangle added behind the original logo paths; `scripts/fetch_toolchain_icons.py` reproduces that treatment.

GitHub may suppress CSS animation and may handle data-URI raster content inside SVGs differently from local Chrome. The optimized PNG source scenes are kept in the repository as a static fallback if the embedded art needs to be displayed directly after a profile-page check. Local preview captures do not prove GitHub rendering.
