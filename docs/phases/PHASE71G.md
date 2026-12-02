# Phase 71G — Integration and acceptance

## Implemented
- Reconcile 71E recovery changes from PR #268 onto main after 71D/71F, preserving both UI feature sets. PR #268 CPU #635 passed independently; combined branch needs fresh validation.
- Native Godot and Unity export includes baked visible cliff faces, with repeated texture, shading and reuse by material, side and height difference. Existing asset/pixel limits apply.
- Decode each placement asset's dimensions once per proposal instead of once per object; guard candidate review against simultaneous map/asset operations.
- Integrated regression covers local recovery, proposal, elevated map and native package metadata and artwork.

## Desktop/GPU acceptance (not executed)
- Pull validated main; start the desktop app. Choose a model and LoRA, generate ground, path, tree and cliff; approve two assets, restart with a candidate awaiting review, restore and resume. Verify no approved asset is regenerated.
- Build a terrain kit; preview all three layout presets, apply one, undo and reapply; inspect walkability and collision. Edit levels and stairs, select custom cliff material, save and reopen JSON; compare flattened PNG.
- Capture idle/walk/run/action clips with distinct facing directions, try four/eight-way movement, Shift, Space, diagonal blocked corners, stairs and foreground opacity. Check animation frame alignment and responsiveness.
- Export ZIP including WebP. Godot 4: extract into project root, open scene and inspect side sprites, anchors and collision. Unity: extract under Assets, select native-layout.json, invoke importer, inspect side sprites and sorting. Confirm actual editor versions and capture screenshots.
- Test repeated runs at target GPU resolution, monitor VRAM/RAM, and test app restart during inference. Record settings, elapsed times, failures and actual visual results separately from CPU validation.

## Remaining limits
Procedural map composition (no LLM spatial planning); session-only directional clips; one local recovery checkpoint; no mid-diffusion resume; texture seams depend on source; native runtime stair traversal and elevation-specific collision logic are game-side responsibilities. Native side art uses rasterized affine projection; engine import and visual matching not verified. CPU tests are not desktop/GPU acceptance.
