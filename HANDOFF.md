# SpriteForge — maintainer handoff

> **Required for all contributors and AI agents:** read [AGENTS.md — mandatory user-first UX policy](AGENTS.md#mandatory-user-first-ux-policy--read-before-every-change) before making changes. Essential actions must be visible, discoverable, and easy to repeat.

**Snapshot:** GitHub implementation baseline `0f3df14f4224`, Phase 61Q-F, merged 2026-11-27T11:40:01Z.  
**Repository:** [Aishi-mana/SpriteForge](https://github.com/Aishi-mana/SpriteForge) (public, verified 2026-11-27).  
**Source of truth:** this repository, not the historical phase ZIP files.

**VFX implementation:** 61P-A through H merged and CPU-validated on their PRs; final main validation passed (45976217804); desktop/GPU/native engine import acceptance pending. Main automatic CPU triggers restored with public-only job condition; public visibility confirmed; standard runners eligible for free execution. See the living diary for current status.

**World Studio:** 61Q-A–F merged and CPU/JS-validated on their PRs. Initial World Studio scope integrated; final main CI passed, desktop/GPU acceptance pending. Phase 61R-A System Asset Studio foundation implemented on feature branch; CPU/JS validation pending. Next B shared game style profiles and AI kits. Raster-first quarter-view maps, shared-layout AI plates and props, style profiles, effective masks, polish and session-only character movement/actions/VFX preview.

Start with the [living implementation diary](docs/IMPLEMENTATION_DIARY.md), [README.md](README.md), [Architecture](docs/ARCHITECTURE.md), [Development](docs/DEVELOPMENT.md), and [Repository workflow](docs/REPOSITORY_WORKFLOW.md).

## Current animation milestone (2026-11-28)

62K-A AnimateDiff backend merged via PR #142 (CPU #348 passed, merge daa53d1). 62K-B guided local setup merged via #143 (CPU #354 passed, merge 78cf0a9). C and D merged via #146 (CPU #357 passed, merge ca429a9). Desktop detection revealed legacy UNet/VAE .bin weights; verified conversion hotfix #147 passed CPU #360 and merged at fcb609c. User now has Safetensors files and both models are detected; runtime VAE slicing API hotfix and BiRefNet default merged via #148 (CPU #362 passed, merge 0bb359b). User reports AnimateDiff runs but motion quality is disappointing. See [AnimateDiff setup](docs/ANIMATEDIFF.md). Desktop GPU and visual acceptance remain open. [Phase 62L roadmap](docs/PHASE62L_ANIMATION_ROADMAP.md) parked at user request; proposed order D neural interpolation, then C AI keyframes. General text-to-video and other Wan motion guidance improvements remain deferred. Visible Wan ending pose hotfix #150 passed CPU #369 and merged at 33b4d84. User confirmed Standard retained 20 sampling steps after switching from Native; fast-default hotfix implemented on feature branch, validation pending. See [Wan ending poses](docs/WAN_ENDING_POSES.md).

## What this project does

A Windows-local pixel-art sprite studio built around **SDXL + pixel-art LoRA**. Python/FastAPI in `engine/` serves the single-file vanilla-JS `ui/index.html`; a Tauri v2 desktop window in `src-tauri/` starts and stops the local engine. Optional local chat uses a `llama.cpp` server and a GGUF model.

Users can generate/pixelize sprites, make reference-guided poses and expressions, rig and animate characters (11 procedural clips, secondary motion and optional inpaint cleanup), edit palettes/pixels, use mannequins and directional sheets, queue generations, and build/export tilesets, terrain sets and animated tiles. Exports target PNG/GIF, Godot 4, Unity and Tiled depending on feature. See [User guide](docs/USER_GUIDE.md).

Primary deployment target was a Windows laptop with an NVIDIA GPU with **8 GB VRAM**, so SDXL pipeline memory/offload tradeoffs matter. Required model weights live in a configured external models directory; models are **not** bundled with the repo.

## Read, run, test

```bat
rem From the repo root on Windows
spriteforge.bat           rem Tauri if installed; otherwise browser fallback
run.bat                   rem engine/browser-only
python tests/run_all.py   rem model calls faked; Node.js needed for JS tests
```

- Engine: `python -m engine.main`, bound to `127.0.0.1` (default port 8765).
- UI edits take effect on reload; Python edits require restart. Rust/Tauri changes require `spriteforge.bat rebuild`.
- With no models or GPU, many algorithm/API tests can run, but a full GPU acceptance test cannot.
- GitHub Actions CPU validation runs the Python/Node suite on Windows and Ubuntu. Latest merged implementation PR #80 passed [CPU validation](https://github.com/Aishi-mana/SpriteForge/actions/runs/45922429701). This does not establish GPU or desktop acceptance.
- Run [Manual testing checklist](docs/TESTING_CHECKLIST.md) for hardware and Godot/Tiled validation.

## Features and confidence as recorded in previous phase notes

| Phase | Scope | Historical verification status |
|---|---|---|
| 1-11 | Core generation, reference/pose, rig, projects, exports, assistant, portrait | Previously confirmed for major workflows; game-engine importer verification remained open |
| 12-13, 15.1 | Pixel quality, diagnostics and model-classifier hotfix | Installed; the 15.1 fix addressed a real generation-blocking regression |
| 14-18 | Pixel editor, palettes, secondary motion, templates, 4/8 directions | Previous handoff reports these were user-tested and working |
| 19 | Queue/history | Delivered; real-laptop testing not recorded |
| 20 | Tiles/props, workbench and tileset export | Delivered; real-laptop and editor-import testing not recorded |
| 21 | Blob/edge terrain sets | Delivered; Godot/Tiled painting not confirmed |
| 22 | Corner/multi-terrain, animated tiles, solid collision, AI seam repair | Delivered; real SDXL and Godot/Tiled behaviour not confirmed |

These are **historical reports**, not new test results. Details: [Changelog](CHANGELOG.md) and [phase notes](docs/phases/). Later phases through 61K-G are documented in the living diary.

## Implementation map and pitfalls

- `engine/main.py`: FastAPI routes and request validation. `generate.py`: cached SDXL, IP-Adapter, ControlNet and inpaint. `pixelize.py`: crisp conversion.
- `rig.py`, `refine.py`, `directions.py`, `templates.py`: animation, cleanup, view and mannequin pipelines.
- `tiles.py`, `terrain.py`: tile workbench, seam repair, animation, autotile exports. `jobs.py`: persistent queue/history.
- `projects.py`, `palettes.py`, `exporter.py`, `portrait.py`, `diag.py`, `llm.py`: supporting subsystems.
- `ui/index.html`: all sidebar controls, tab content, state restoration, editor and JS helpers in one file. Test all UI changes with `tests/test_ui.py` and Node.js.
- Rigs use **continuous coordinates** (a pixel occupies `[i, i+1)`), not pixel centres. Mirroring and joint transforms are sensitive to this.
- Model classification must not mislabel real SDXL models; the `<option>` display label and its `value` must stay separate.
- Keep tests realistic; fake model functions must preserve current signatures. Do not claim successful GPU/engine integration from mocked tests.

## Project data and Git caution

Runtime data goes into `config.json`, `projects/`, `history/`, `exports/`, `palettes/`, and logs. **This initial Git snapshot includes a tracked configuration file, diagnostics and log/history entries.** Do not accidentally recommit local changes to them, paste their contents into issues or remove them without a backup. `.gitignore` does not retroactively remove files already in Git history.

See [Repository workflow](docs/REPOSITORY_WORKFLOW.md) for a follow-up cleanup plan. Keep code/documentation PRs separate from any data/history rewrite.

## What's next

1. Phase 61L-A through G merged; perform manual acceptance. Phase 61M-A–F merged; 61M-G stabilization pending validation and real-model acceptance. 61M exact-fit modular assets follow. Continue manual reference-editing acceptance and measure GPU resource usage.
2. Target Windows GPU and desktop acceptance; native engine import checks remain outstanding.
3. Phase 62 packaging is on hold.
4. Review tracked runtime data separately, after backups.

**Working agreement:** use focused branches and PRs, update tests and phase notes, append timestamped entries to the [living diary](docs/IMPLEMENTATION_DIARY.md) for implementations, fixes, validation and merges. Update current status in the README and roadmap; never claim unverified hardware results.

## Direct Animation Editor milestone (2026-11-29 PHT)

64A–H merged; #168 CPU run 46167123563 passed and merged at 0716b2f4. 64I integration changes and desktop checklist on feature branch; CPU and actual desktop/GPU acceptance pending. See [64I acceptance](docs/phases/PHASE64I.md). Phase 65 unified asset library next.


## Unified Asset Library milestone (Phase 65)

65A–H merged, including backup PR #177 (CPU run 46176698217 successful). 65I integration fixes and desktop acceptance checklist on feature branch; CPU and actual Windows desktop/GPU verification pending. See [65I acceptance](docs/phases/PHASE65I.md) and [living diary](docs/IMPLEMENTATION_DIARY.md). Packaging remains on hold.


## Phase 66 — Full-system usability, performance and stability (2026-11-29 PHT)

66A–J merged with CPU validation; final PR #188 run 46211531535 passed and merged at 0686e3b. Actual Windows desktop/GPU/quality, performance and native engine import acceptance not yet executed. See [Phase 66J](docs/phases/PHASE66J.md) and [living diary](docs/IMPLEMENTATION_DIARY.md). Packaging remains on hold.


## Phase 67 — Modular production

67A guided workspace on feature branch; CPU and desktop acceptance pending. Existing recipe and endpoints retained. See [67A](docs/phases/PHASE67A.md) and roadmap; 67B base generation/proportions next.

67A merged at e2f7b51 (CPU passed). 67B body templates/proportions on feature branch; see [67B](docs/phases/PHASE67B.md). CPU and desktop acceptance pending. 67C separation next.

67B merged at 9661ac2b (CPU passed). 67C template-only 14-part separation and procedural hidden geometry, inspection and ZIP on feature branch; [67C notes](docs/phases/PHASE67C.md). CPU/desktop pending; imported/edited artwork segmentation and binding remain outstanding. 67D shared skeleton next.

67C merged at 01d2ec8c (CPU passed). 67D geometry-derived template cutout skeleton and custom pose/timeline binding on feature branch; [67D](docs/phases/PHASE67D.md). CPU and desktop pending; equipment binding and edited artwork remain outstanding. 67E hair next.

67D merged at a6f8d3a0 (CPU passed). 67E staged rear/front AI hair and adjustable geometric sections on feature branch; [67E](docs/phases/PHASE67E.md). CPU and desktop/GPU pending; semantic segmentation, custom cutout equipment binding and physics later. 67F clothing next.

67E merged at a2c2c51f (CPU passed). 67F staged registered outfit and joint-guided sections on feature branch; [67F](docs/phases/PHASE67F.md). CPU and desktop/GPU pending; hidden fabric, physics and custom cutout attachments later. 67G weapons, armor and accessories next.

67F merged at aa6bbc93 (CPU passed). 67G individual equipment profiles and joint-relative anchor review on feature branch; [67G](docs/phases/PHASE67G.md). CPU and desktop/GPU pending; persistent slots, custom cutout equipment binding and physics remain later phases. 67H equipment slots/presets next.

67G merged at 222c8da8 (CPU passed). 67H stable slots and compatible visibility presets on feature branch; [67H](docs/phases/PHASE67H.md). CPU and desktop pending; next 67I custom joint animation and modular timeline integration.

67H merged at 7681bb40 (CPU passed). 67I equipped modular snapshot integrated with registered Custom Rig timeline on feature branch; [67I](docs/phases/PHASE67I.md). CPU and desktop pending. Rigid template path only; 67J secondary motion, deformation and occlusion next.

67I merged at 5771018a (CPU passed). 67J spring/soft/weighted motion and moving bone masks in custom timeline on feature branch; [67J](docs/phases/PHASE67J.md). CPU and desktop acceptance pending. Next 67K multi-direction modular sprites and animations.

67J merged at 5f4b7341 (CPU passed). 67K four registered directional outfits and shared custom motion on feature branch; [67K](docs/phases/PHASE67K.md). CPU and desktop pending. Next 67L AI-assisted seam and joint correction.

67K merged at e22c8c75 (CPU passed). 67L targeted modular seam masks and reviewed SDXL correction on feature branch; [67L](docs/phases/PHASE67L.md). CPU and desktop/GPU acceptance pending. Next 67M batch outfit and character variants.


## Phase 67M handoff (2026-11-30 PHT)

67L PR #200 merged after CPU pass. 67M batch outfit comparison and portable ZIP exports implemented on phase-67m-batch-variants; CPU pending. See docs/phases/PHASE67M.md. Next 67N after validation and merge. Desktop acceptance remains pending.


## Phase 67N handoff (2026-11-30 PHT)

67M PR #201 merged after CPU pass at dbbf59b. 67N game-ready multi-clip packages and Godot/Unity slot-aware runtime implemented on phase-67n-game-ready. See docs/phases/PHASE67N.md. CPU/native/desktop acceptance pending. Next 67O after validation and merge.


## Phase 67O handoff (2026-11-30 PHT)

67N PR #202 CPU passed and merged at 6e375df. 67O Library integration and decode reuse implemented on phase-67o-library-acceptance; CPU pending. See docs/phases/PHASE67O.md for desktop/GPU/native acceptance checklist. Do not mark desktop acceptance complete until executed.


## Phase 68A handoff (2026-11-30 PHT)

67O PR #203 CPU run 46322493180 passed; merged c871c51. 68A AI-first Modular generation and prominent Create handoff implemented on phase-68a-ai-modular, CPU pending. See docs/phases/PHASE68A.md. Existing template-only advanced binding and directions unchanged. Next 68B artwork preparation/reference workflow.


## Phase 68B handoff (2026-11-30 PHT)

68A PR #204 CPU passed and merged at 42835d0. 68B staged artwork preparation, manual alpha cleanup and reference queue generation implemented on phase-68b-reference-base. See docs/phases/PHASE68B.md. CPU and actual desktop/GPU pending. Next 68C separation and reconstruction.


## Phase 68C handoff (2026-11-30 PHT)

68B PR #205 CPU passed and merged at 7beea0e. 68C reviewed geometric masks, visible cutouts ZIP and selective SDXL reconstruction on phase-68c-artwork-parts. See docs/phases/PHASE68C.md. CPU/desktop/GPU pending. Next 68D joint fitting and binding; no semantic segmentation or persistent cutout binding yet.


68C PR #206 passed CPU and merged e7f1ee8. 68D reviewed binding stored in modular rig, standard motion consumes labels; CPU pending. See docs/phases/PHASE68D.md. Next 68E character-consistent equipment.


68D PR #207 CPU passed and merged 9cc5785. 68E shared character fit/style settings and extraction guide protection on phase-68e-consistent-assets; CPU pending. See docs/phases/PHASE68E.md. Next 68F advanced rig and directional compatibility.


68E PR #208 CPU passed and merged a59329a. 68F fitted AI artwork custom snapshots and independently captured directions on phase-68f-artwork-directions; CPU pending. See docs/phases/PHASE68F.md. Next 68G workspace simplification and desktop acceptance.


68F PR #209 corrected CPU passed and merged 009d79e. 68G guided workflow and acceptance checklist on phase-68g-workflow. See docs/phases/PHASE68G.md. CPU pending; do not mark desktop/GPU acceptance complete until observed.


68G PR #210 CPU passed and merged f1b41f0. 69A workflow guards and desktop acceptance record on phase-69a-workflow-acceptance. See docs/phases/PHASE69A.md; actual desktop/GPU acceptance not run. Next 69B semantic segmentation.


## 69F-10 handoff (2026-12-02 PHT)
69F-9 continuation #250 CPU #591 passed and merged at 951c1694. 69F-10 package integrity regression and desktop protocol on phase-69f10-acceptance; see docs/phases/PHASE69F10.md. CPU and real hardware acceptance pending.


## Phase 70E handoff (2026-12-02 PHT)
70D PR #257 CPU #605 passed and merged at cf563bc. 70E elevation and stair metadata on phase-70e-elevation; see docs/phases/PHASE70E.md. CPU and desktop pending. Next 70F integrated painter and persistence; physical stair movement deferred to 70I.


## Phase 70F handoff (2026-12-02 PHT)
70E #258 CPU #607 passed and merged at e99a877. 70F portable map persistence and editing tools on phase-70f-map-editor; see docs/phases/PHASE70F.md. CPU/desktop pending. Next 70G coordinated environment production.


## Phase 70G handoff (2026-12-02 PHT)
70F #259 validation initially in progress. 70G environment production queue and portable checkpoints on phase-70g-environment-kit; see docs/phases/PHASE70G.md. CPU/desktop pending. Next 70H portable sprite packages and external exports.


## Phase 70H handoff (2026-12-02 PHT)
70F/70G legacy harness correction committed; revalidation pending. 70H portable environment exports on phase-70h-portable-export. See docs/phases/PHASE70H.md. Native imports and desktop/GPU acceptance remain open. Next 70I character playtest.


## Phase 70I handoff (2026-12-02 PHT)
70F #259, 70G #260 and 70H #261 passed CPU #613–615 and merged. 70I character playtest on phase-70i-playtest; see docs/phases/PHASE70I.md. CPU and desktop pending; 70J should audit integration, real hardware and native imports, not claim visual acceptance from CPU.


## Phase 70J handoff (2026-12-02 PHT)
70I #262 CPU #619 passed and merged d8585a3. 70J integration fixes and synthetic end-to-end regression on phase-70j-integration. Follow docs/phases/PHASE70J.md for real desktop/GPU and native import acceptance; do not mark acceptance complete from CPU alone.


## Phase 74H handoff (2026-12-10 PHT)

74H quality-gated candidate decisions implemented on `phase-74h-quality-gated-workflows`, PR #298 stacked on 74G final PR #297. Added deterministic pass/review/retry policy, thresholds, critical issue validation, reasons/counts and History action. Explicit human approval remains mandatory. CI run #731 is in progress at handoff; desktop/GPU acceptance not performed. Merge order must preserve the 74G dependencies.
