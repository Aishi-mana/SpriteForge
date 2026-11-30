# Phase 69E desktop acceptance — pending real desktop execution

1. Create or import artwork, open in Modular, fit/review body joints, equip hair/outfit and register the equipped Custom Rig. Save a backup. Verify the original artwork and outfit are retained.
2. In Custom Rig > Modular animation workflow, generate idle from "subtle breathing idle"; render and play; inspect seams and loop. Save the clip.
3. Generate walk and run with IK contacts at 12 frames. Compare stride 50% and 100%, inspect foot locks and residuals. Check visible sole sliding and leg deformation; ankle targets alone do not establish sole contact.
4. Generate slash + thrust + block, inspect impact frames, weapon attachment and ready pose. Verify no unwanted equipment changes. Two-handed grip is not solved.
5. Register hidden alternate facial variants in Modular before binding; generate a timeline and apply blink or action expression. Verify rest and alternate artwork, hair spring motion and preserved existing skeletal/IK tracks.
6. Import skeletal reference JSON (example export provides schema); verify timing, mappings and target proportions. No raw video anatomical extraction.
7. Inspect and suggest smoothing; compare metrics, accept, render visually, undo and confirm original tracks. Verify stale candidates are invalidated by edits. No side-by-side rendered comparison yet.
8. Save/reopen project and saved clips, render again, export sprite sheet/frames via existing timeline exporter. Verify transparent background, FPS, pivot and dimensions in game workflow.

Record desktop version, OS, source asset, frame count, pass/fail, observed issues and screenshots for each. CPU regression checks geometry/render paths, not aesthetic quality, GUI interaction or GPU generation. Outstanding Phase 69D desktop acceptance, shared garment/body weight fields and attachment refitting remain open.
