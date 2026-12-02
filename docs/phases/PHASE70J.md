# 70J — Integration and acceptance

## Automated scope
70A–I merged. 70J adds pre-approval validation (reject invalid candidates without overwriting approved work), map restore brush reset, production/save mutual exclusion, consistent directional keys, canvas reuse and 30 Hz preview redraw limit, explicit logical export origin and atlas dimension guard. Synthetic integration regression covers two footprints/styles, approved kit, terrain transitions, raised map and stair metadata, validated save/reopen, combined ZIP, image dimensions and lossless WebP. CPU validation pending. No measured performance claim.

## Desktop acceptance (not run)
1. Pull main after 70J merges; launch on the target laptop. In Tiles & props > Map builder apply 32×16 or 64×32 grid and pixel style. Repeat with 128×64 anime style.
2. Enter forest village theme, choose installed model and optional compatible reference. Build plan with ground, path, tree. Generate and approve each, retry at least one, pause, save checkpoint, reopen and resume. Check reference consistency visually and note model/seed/VRAM/time.
3. Reuse kit, build path/ground terrain, fill and paint connected paths, erase and undo. Inspect boundaries at normal zoom and enlarged view. Place tree with custom footprint; raise adjacent ground one level, mark stairs, inspect collision.
4. Save editable map, restart, reopen. Compare cell positions, terrain, sprites, height, stairs, collision and brush library. Confirm edits still work.
5. Capture idle and walk frames; start playtest on painted cell. Walk into blocked and empty cells, climb and descend stairs, walk behind and in front of tree. Stop, edit, repeat. Check latency, clipping, animation alignment and stability. Record CPU/RAM/VRAM, generation time and symptoms; no target-device performance result yet.
6. Export map + kit with WebP. Check PNG transparency, sizes, anchors and metadata; extract ZIP. Open flat-map.tmx in Tiled using separate flat map. Import PNG/atlas into Godot and Unity; native elevated scene/collision adapters are not supplied. Record exact engine versions and import outcomes.

Acceptance remains open until real observations are recorded. Known limits: manual checkpoint/map saving, fixed semantic layers, one two-material kit, approximate depth/occlusion, mirrored clips, procedural cliffs/stairs, no VFX binding, no automatic map layout or native Godot/Unity adapters.
