# Phase 68G — Guided production and acceptance

The Modular guide now precedes the generation and editing panels. Start with Create artwork or Generate AI base. Prepare an existing image if necessary. Fit and save joints, then review part masks and bind. Generate matching hairstyle and outfit or individual gear; review candidates before acceptance. Preview standard animation or open equipped Custom Rig. Save editable project separately from Library snapshots and game exports. Optional mannequin and directional collection are accessible from the guide; batch variants and game-package settings are collapsed until requested.

## Desktop/GPU acceptance (not yet executed)

Use a backed-up project and an installed compatible checkpoint. Record model, resolution, sampling, hardware, elapsed time, error and visual observations for each case. Do not count CPU mocks as GPU acceptance.

- [ ] Generate in Create, transfer via Use as Modular base, confirm actual artwork and correct canvas (not mannequin).
- [ ] Prepare an existing reference, preview and use copy; original unchanged. Try manual alpha protection and repeat.
- [ ] Load fitted joints, drag and save, review masks, correct and bind, save/reload project; verify masks restore.
- [ ] Generate hair and garment candidates, review and accept; verify source body remains unchanged; try again without restart.
- [ ] Generate equipment, adjust position/attachment, preview standard walk and idle.
- [ ] Open equipped Custom Rig, create two distinct keyframes, preview and export clip. Verify hands/feet and equipment do not disappear.
- [ ] Independently prepare and capture second direction, reuse motion, inspect fit and IK warnings.
- [ ] Save character to Library, reopen it, export layered ZIP and game package. Verify editable project survives reload.
- [ ] Cancel a queued AI base generation, then generate again. Check failure recovery and no stale candidates.
- [ ] For supported SDXL model, test hidden-region reconstruction with tight rectangle and compare visible pixels; save candidate separately.

CPU regression tests cover navigation/state and prior engine paths. Actual desktop/GPU/native engine acceptance remains pending. Hidden reconstructed PNGs are not automatically integrated, geometric masks require review, and AI identity/style matching is approximate. No manual CI dispatch.
