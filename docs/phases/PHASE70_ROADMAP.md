# Phase 70 — AI isometric tileset and map production

Proposed 2026-12-02 PHT. User requests true isometric grids, consistent AI-generated tiles, configurable pixel cell dimensions and reusable exported sprites. Phase 69F implementation merged; real desktop acceptance remains separate.

Existing Phase 55 painter uses equal-size cells and session-only editing; World Studio 61Q has raster layers and isometric view metadata, not projection-specific gameplay. Reuse tile generation, terrain transitions, style profiles, library, world layers and playtest rather than introduce a disconnected studio. Preserve existing orthogonal and raster projects.

## Proposed sequence
- 70A: shared grid geometry and editor foundation. Orthogonal and diamond projection; separate map columns/rows, tile footprint width/height in pixels, origin and elevation step. Default 2:1 (64x32); presets 32x16, 128x64, 256x128 and custom positive dimensions. Forward/inverse transform, edge picking, snap, grid overlay, bounds and tests.
- 70B: isometric asset templates, import and placement. Separate diamond footprint from sprite bounds; explicit ground/contact anchor, multi-cell footprint and transparent overhang. Ground, walls, cliffs, stairs, props, shadows and overlays. HD and pixel sampling options.
- 70C: shared AI tileset style/identity. Approved reference tile or scene, model and style profile, palette, lighting direction, projection and material notes; reference-conditioned candidate generation using supported backends, reusable settings and explicit review. No guarantee of perfect consistency.
- 70D: consistent terrain kit and transitions. Generate canonical seamless material then project into diamond, reuse shared edge/corner masks, variants and seam diagnostics; preserve artist-approved exact geometry. Test neighboring cells in all directions.
- 70E: elevated tiles and props. Walls, cliffs, ramps, stairs, buildings, trees; distinguish elevation from image height, contact pivots, depth ordering and occlusion; explicitly flag unsupported height transitions.
- 70F: integrated map painter. Layered brushes, terrain auto-paint, fill, erase, undo, selection, collision, navigation and editable persistent map/grid settings; import existing tileset assets.
- 70G: single-prompt environment kit production. Plan and generate coordinated tiles and props sequentially, checkpoint/retry/review, library reuse, previews and batch export.
- 70H: portable sprites and map exports. Individual transparent PNG (optional lossless WebP), atlases, JSON with pixel bounds, anchor, footprint, elevation, terrain and collision; Tiled isometric maps/tilesets, Godot 4 adapter and Unity-compatible sprites/metadata. Native imports tested separately; do not promise unsupported engine-specific formats.
- 70I: isometric character playtest. Grid-space movement, collision and elevation rules, foot-anchor depth ordering, foreground occlusion, existing character and VFX reuse.
- 70J: integrated desktop/GPU/native-import acceptance. Real pixel and HD anime kits, different grid sizes, repeat generation, seam and style review, export/import roundtrips and performance. CPU passing is not visual acceptance.

Example goal: one forest-village description -> coordinated grass, dirt, path transitions, water banks, cliffs, trees, houses and decorations -> editable isometric map -> independently reusable sprite package. Grid footprint remains independent of tall sprite image dimensions. All stages above are proposed, not implemented.
