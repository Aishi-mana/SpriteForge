# Phase 67O — Asset Library integration, optimization and desktop acceptance

## Workflow
In Modular, compare saved outfit presets, then use Save outfit to Library on a compatible card. The saved character contains only active layers, retains the standard body rig, and is independent of the original collection. Use Load copy in Library to reopen it. Preview a standard modular animation and use Save preview animation to Library beside the result. The saved animation contains the exact displayed frames, captured FPS, loop setting and sampling; its pivot is rounded and bounded to the existing full-frame integer-pivot schema. It is a baked animation, not an editable rig. Library character cards offer Export game package using named clips and the current Modular rig settings, without replacing the current workspace. The exported directory remains separate from Library storage. Complete character collections continue to retain outfit presets and hidden alternatives.

## Optimization and integrity
Batch preset comparison and ZIP composition reuse a single validated recipe and decoded layer images within each operation; each preset receives its own copied visibility rows. Layer export checks preset compatibility without rendering discarded preview composites. No persistent image cache or claimed hardware speedup. Library snapshots use existing atomic writes, checksums, capacity limits and backup/restore. Optional parent linkage is supported by the backend; quick outfit save does not automatically infer provenance.

## Windows desktop acceptance checklist (not yet executed)
1. Pull merged main, launch SpriteForge normally, open Modular, generate or import a body. Save joints. Add hair, clothing, footwear and gear; inspect alignment and opacity.
2. Create two outfit presets, compare them, save each to Library, and load a copy. Verify the original collection and hidden alternatives remain unchanged. Check Library integrity and back up/restore a test snapshot.
3. Preview idle and walk; save each animation to Library and play them there. Verify timing, transparency and repeated preview/save without restarting. Change the recipe and confirm stale preview cannot be saved.
4. Export idle/walk/attack from Modular and from a saved character. Inspect package manifest, synchronized sheets, padding, frame timing and default outfit. Retry an invalid or oversized selection and check the error.
5. Use registered body directions and Custom Rig, test same-template outfit refresh, secondary motion, seam mask and undo. Run SDXL inpainting only if an installed compatible model is available; inspect accepted pixels and neighboring frames.
6. Import a package into Godot 4 and Unity desktop, apply a named outfit, change clips, equip an exclusive slot and verify retained loadout. Record engine versions and results.
7. Record elapsed times, peak memory and any visible artifacts on your actual hardware; compare the same recipe/settings before and after changes. Do not equate CPU CI with GPU, desktop or native engine acceptance.

CPU regression tests added for single validation per batch, snapshot isolation, optional provenance, saved-character game export, checksums and rejection. Local full-suite tests not executed; automatic CI pending. No manual dispatch. Remaining limitations: no batch custom timeline/direction export, no new AI variant synthesis, no native live skeleton, no persistent performance measurements.
