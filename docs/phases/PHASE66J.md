# Phase 66J — Full-system stress testing and desktop acceptance

## Automated CPU integration

The normal offline suite discovers `tests/test_phase66j_stress.py`. It uses a disposable temporary root and synthetic transparent art, fake generation with the real GPU reservation lock (not CUDA), 60 concurrent submissions, 50-job queue capacity, pause/cancel, simulated metadata disk failure, Resume, video contention, restart history, 32-frame two-actor scene, three project saves, previous version recovery, exact PNG/atlas output and library backup/restore checksums. No model downloads or production user data. It is a bounded regression, not a GPU benchmark or an exhaustive concurrency proof.

Integration fixes: consistent queue snapshots, waiting cancellations retain pending records during storage failures; backup respects previously sealed checksums instead of blessing changed assets; validated restored entries receive new immutable seals. Cancellation disk errors remain visible until Resume; closing before pending records persist may lose session state.

## Windows desktop acceptance — NOT RUN

Use a disposable project (e.g. Phase66J Test), spare library capacity, existing models and a backup. Pull validated main, launch as usual. Do not change defaults, force an OOM, fill the real disk or kill an unrelated process. Stop if the machine becomes unstable. Run the short pass first; mark unavailable models N/A, not pass.

| ID | Action | Pass condition | Result |
|---|---|---|---|
| J01 | Launch; switch through all 20 workspaces; pin a studio; reopen Queue and Library | No missing controls, stale view, broken buttons or layout clipping | Pending |
| J02 | Generate same sprite twice using same seed and settings; third variation; record timings | Each completes, UI usable, no restart; compare outputs, not guaranteed bitwise GPU determinism | Pending |
| J03 | Queue three images; pause, cancel one waiting, resume; cancel active if desired; retry | Accurate status, cancelled results discarded, next job completes | Pending |
| J04 | Full-frame AI: Wan Standard (4 steps by default), same reference/size/count/FPS twice | Both complete without restart; MP4 and extracted frames playable; no silent default change | Pending |
| J05 | Cancel Wan during startup/render; wait until idle; regenerate | Owned runtime stops, no unrelated ComfyUI affected, subsequent generation works | Pending |
| J06 | Open Native/FLF/spatial/AnimateDiff/LTX only if already configured | Clear setup error or successful output; native discard waits for completion | Pending |
| J07 | Save transparent image, animation, video to Library; tag/filter; play/scrub; reuse | Full-resolution originals preserved; correct timing and transparency | Pending |
| J08 | Send image to World/System/VFX; add animation to Scenes and paired preview | Destination imports correctly; replacement confirmed; source unchanged | Pending |
| J09 | Play 32-frame or longer HD clip, paired preview, scene, onion skin and World playtest | Smooth enough for editing; no frozen canvas, stale frame or broken stop/loop | Pending |
| J10 | Direct Animation Editor: stage appearance edit, compare, apply/undo; export | Original recoverable; timing, partner and metadata retained | Pending |
| J11 | Save test project twice with different visible changes; recover previous into new name | Both versions load; sprites preserved; original untouched | Pending |
| J12 | Check library integrity, export backup; restore copies only with spare capacity | No overwrite; valid assets verified; internal relationships retained | Pending |
| J13 | Run Diagnostics while idle; repeat during a job; release idle resources | No competing GPU math test during generation; release refuses active lock | Pending |
| J14 | Export transparent PNG, atlas and WebP; import intended engine if available | Alpha, dimensions, frame order, FPS, pivot correct; native engine import separate | Pending |
| J15 | Close normally after queue is idle; relaunch and load test project and saved assets | Saved content retained; no orphan active job or need for manual reset | Pending |

## Measurement record

Record Git revision, OS/WebView, GPU and driver, RAM/VRAM, available disk, backend/model, resolution, seed, steps, frames and FPS. At baseline idle, cold generation, warm repeat, after cancellation and after release, record GPU/RAM panel values and elapsed seconds. For playback record observed stutter or measured FPS if a reliable counter is available. Avoid claiming speedup without comparable pre-change measurements. Repeat J02–J09 for a longer session if short pass succeeds. Report actual observations, steps to reproduce and a reviewed diagnostic excerpt; never upload private artwork or logs automatically.

## Acceptance gate

CPU suite passing and merged changes are implementation completion only. Windows desktop, real-model GPU behavior, quality, performance and native engine acceptance remain separate. Keep Phase 62 packaging on hold. Fix any reproducible blocker before declaring desktop accepted.
