# SpriteForge

> **Required for all contributors and AI agents:** read [AGENTS.md — mandatory user-first UX policy](AGENTS.md#mandatory-user-first-ux-policy--read-before-every-change) before making changes. Essential actions must be visible, discoverable, and easy to repeat.

A **local-first AI pixel-art sprite studio** for Windows (usable offline after required models have been downloaded): generate character sprites, give them poses, animate them
with a bone rig, and export sprite sheets with ready-made Godot 4 / Unity data. Everything runs on your own machine
(SDXL via `diffusers`, supported local Qwen Rapid and NetaYume workers, plus optional local chat via `llama.cpp`).

Built for an 8 GB laptop GPU (RTX 5070 Laptop, 32 GB RAM): SDXL runs with CPU offload; the assistant runs on the CPU.

## What it does

| Tab | Purpose |
|---|---|
| **Generate** | Text to sprite: SDXL + the pixel-art LoRA, then a *crisp* pixel conversion (grid snap, perceptual palette, no blended colours). |
| **Reference pose** | Take a sprite as reference (IP-Adapter) and make new poses, optionally steered by an OpenPose **skeleton editor** (ControlNet). |
| **Pixelize** | Convert any image to real pixel art (fixed size or auto-detected grid), palette presets, outline, clean-up. |
| **Animate** | The core: a 10-bone **rig** over your sprite, 11 procedural clips (idle, walk, run, climb, cheer, attack, cast, block, jump, hurt, death), **secondary motion** for capes/hair/tails, optional **AI joint cleanup**, frame review, export. |
| **Portrait** | Base portrait (text or from a sprite) + a set of **expressions** that repaint only the face area. |
| **Palette** | Import/export palettes (.hex .gpl .pal, swatch PNG), your own library, remap with dithering, merge/reduce, hue variants, shading ramps. |
| **Template** | A neutral **mannequin** (with a ready rig) + a **reference image** produce a sprite with the template's exact size and silhouette. |
| **Directions** | 4/8-direction characters (5 views + mirrors), view-aware walk cycles, one aligned sprite sheet per animation. |
| **System Asset Studio (61R-A feature branch)** | Reusable UI PNG artwork, independent image/text/rectangle layout components, editable theme, preview PNG and portable JSON/project persistence. AI kits and functional preview planned. |
| **World Studio (61Q-A–F merged)** | Layered painted/HD-2D map canvas, separate gameplay alpha masks, spawn metadata, portable map/project save, PNG/JSON. Shared-layout AI blockout merged; character-derived style profiles merged; suggested gameplay masks and depth hints merged; mask painting and targeted polish merged; interactive character playtest merged. |
| **Tiles & props** | Seamless tiles, props, icons, UI elements, tileset workbench, 47-blob/16-edge autotiles, corner and multi-terrain sets, animated tiles, collision flags and AI seam repair. |
| **Queue** | Queue generation jobs, pause/cancel, re-run or fork from history, compare results and save favourites. |

Also: a **pixel editor** (Edit buttons everywhere), **projects** (save/load/autosave), a **local assistant chat**
(proposes prompts/settings as "Apply" buttons), and a **Diagnostics** panel (GPU, models, downloads, self-tests).

## Phase 23: multi-style characters

Generate and Reference pose now support retro pixel art, modern anime, four chibi presets and custom illustration. HD mode preserves full colour at 256–1024 px with optional background keying on Generate. Pick a compatible SDXL checkpoint and matching optional LoRA. See [Phase 23](docs/phases/PHASE23.md). HD animation and other pixel-specific tools remain outside this initial implementation.

## Install and run (Windows)

1. Install **Python 3.10-3.12**. For the desktop window also install **Rust** (rustup.rs), the VS C++ Build Tools and WebView2 (built into Windows 11).
2. If `config.json` does not exist, copy `config.example.json` to `config.json`. Set `models_dir` to the folder containing `checkpoints/` and `loras/`,
   **or** start the app and set it in the sidebar. Use forward slashes in JSON paths. **Do not overwrite an existing local configuration.**
   Note: this repository snapshot already tracks a `config.json`; see [repository maintenance](docs/REPOSITORY_WORKFLOW.md#tracked-runtime-files--cleanup).
3. Double-click **`spriteforge.bat`**. First run creates `.venv`, installs PyTorch (CUDA 12.8 build, required for RTX 50-series) and
   the requirements, builds the Tauri window once, and launches. Without Rust it opens in your browser at http://127.0.0.1:8765.
   `run.bat` = browser-only mode. `spriteforge.bat rebuild` rebuilds the Tauri shell.
4. Needed models (SDXL only): `sd_xl_base_1.0.safetensors` in `checkpoints/` and `pixel-art-xl-v1.1.safetensors` (nerijs/pixel-art-xl) in `loras/`.
   Reference/skeleton/template features download the SDXL IP-Adapter (~3 GB) and OpenPose ControlNet (~2.5 GB) from Hugging Face **once**.
5. Optional assistant: put llama.cpp's `llama-server.exe` and a chat `.gguf` (3-4B, Q4) under `C:/AI`, open the assistant's settings, press Scan.

**First thing to do after installing: press 🩺 Diagnostics.** It checks Python packages, the GPU (including whether your PyTorch build supports an RTX 50-series), model files,
downloads, the assistant, and runs the app's own self-tests.

## Folder layout

```
spriteforge/
  spriteforge.bat  run.bat  requirements.txt  config.example.json   launch + setup
  engine/        Python backend (FastAPI + all the image/rig/export logic)  -> docs/ARCHITECTURE.md
  ui/index.html  the entire web UI (one file, vanilla JS)
  src-tauri/     Tauri v2 desktop shell (starts/stops the engine)   shell/ = its loading page
  tests/         automated Python + JavaScript checks:  python tests/run_all.py
  docs/          USER_GUIDE, ARCHITECTURE, DEVELOPMENT, TESTING_CHECKLIST, ROADMAP, phases/ (per-phase notes)
  projects/ exports/ palettes/   created at runtime (your data)
  engine.log  llm.log  diagnostics.txt   created at runtime
```

## Documentation

- `docs/USER_GUIDE.md`  step-by-step workflows for every tab
- `docs/ARCHITECTURE.md`  modules, data formats, conventions, full API table
- `docs/DEVELOPMENT.md`  how to work on the code, test it, and add features
- `docs/TESTING_CHECKLIST.md`  ordered manual test plan for a real GPU
- `docs/ROADMAP.md`  proposed work, verification priorities and known limits
- `docs/REPOSITORY_WORKFLOW.md`  GitHub workflow, tracked runtime data and safe cleanup guidance
- `docs/phases/`  detailed implementation notes for delivered phases
- [Living implementation diary](docs/IMPLEMENTATION_DIARY.md) — timestamped changes, PRs, decisions, failures and validation
- `CHANGELOG.md`  historical phase notes; `HANDOFF.md`  current maintainer context

## Current project status

The implementation baseline is **Phase 61Q-F**, merged 2026-11-27 at `0f3df14f4224`. Character Studio supports master artwork, framed portraits, identity profiles, sprite conversion, body templates, alpha cleanup, multi-model instruction edits, regional protection, edit presets and staged revision history. CPU validation passed for the latest implementation PR; real GPU output, desktop interactions and native engine imports still need verification. All seven reference-editing phases are merged. All seven alpha cleanup and modular asset phases are merged and CPU validated; 61N-A–D merged and CPU validated; standalone lossless WebP export merged and CPU validated; VFX Studio phases 61P-A–H merged and CPU-validated on their PRs (procedural slashes, projectiles, impact chaining, AI artwork, keyframes, combat integration, full-alpha APNG/WebP and pivot-correct exports); final main post-merge validation passed; 61Q-A World Studio foundation merged and CPU-validated; 61Q-B structured AI blockout merged and CPU-validated; 61Q-C environment style profiles merged and CPU-validated; 61Q-D gameplay masks and depth hints merged and CPU-validated; 61Q-E manual polish and regional regeneration merged and CPU-validated; 61Q-F interactive world playtest merged and CPU/JS-validated; initial 61Q A–F integrated, final main CI passed, real desktop/GPU acceptance pending; Phase 61R-A System Asset Studio foundation implemented on feature branch, CPU/JS validation pending; **Phase 62 Windows packaging** is on hold. See the [living diary](docs/IMPLEMENTATION_DIARY.md) and [manual testing checklist](docs/TESTING_CHECKLIST.md).

**Repository hygiene:** projects, history, exports, local `config.json` and diagnostics are runtime/user data. Some of these files are already tracked in this initial Git snapshot. Review [the maintenance guide](docs/REPOSITORY_WORKFLOW.md#tracked-runtime-files--cleanup) before committing or sharing this repository; do not commit model files, logs or personal configuration changes.

## Troubleshooting (top 8)

| Symptom | Fix |
|---|---|
| Dropdowns empty | Models folder not set/found: set it in the sidebar. Check `engine.log`. |
| "checkpoint not found ... ⚠" | You have an old build (< 15.1). Update; the dropdown tagging bug is fixed there. |
| Checkpoint is tagged `⚠ not SDXL` | Flux / HiDream / SD1.5 files cannot be used. `? not recognised` files are allowed but may fail. |
| CUDA out of memory | Skeleton mode: lower *Generation size* (640), Variations 1, close GPU apps. Run 🩺 GPU test. |
| RTX 50-series "no kernel image" | PyTorch must be the cu128 build; Diagnostics tells you. `pip install --upgrade torch torchvision --index-url https://download.pytorch.org/whl/cu128` |
| First reference/skeleton run is slow | It downloads the IP-Adapter / ControlNet once. |
| Assistant can't load | Diagnostics > Assistant; see `llm.log`. Only a file named `llama-server` and a `.gguf` are accepted. |
| Tauri build fails | Install Rust + VS C++ Build Tools, or use browser mode (it falls back automatically). |


## Unified Asset Library milestone (Phase 65)

65A–H merged, including backup PR #177 (CPU run 46176698217 successful). 65I integration fixes and desktop acceptance checklist on feature branch; CPU and actual Windows desktop/GPU verification pending. See [65I acceptance](docs/phases/PHASE65I.md) and [living diary](docs/IMPLEMENTATION_DIARY.md). Packaging remains on hold.


## Phase 66 — Full-system usability, performance and stability (2026-11-29 PHT)

66A–J merged with CPU validation; final PR #188 run 46211531535 passed and merged at 0686e3b. Actual Windows desktop/GPU/quality, performance and native engine import acceptance not yet executed. See [Phase 66J](docs/phases/PHASE66J.md) and [living diary](docs/IMPLEMENTATION_DIARY.md). Packaging remains on hold.


## Phase 67 — Modular character production

The existing Modular workspace now has a guided production workflow (67A feature branch): body, joints, separate hair/equipment, assembly, standard modular animation, and save/export. Custom shared timeline and body-part separation are later phases. See [Phase 67A](docs/phases/PHASE67A.md).

67B adds adjustable deterministic body templates, rectangular canvases, template joint guides and preset interchange; see [67B](docs/phases/PHASE67B.md). CPU and desktop acceptance pending.

67C adds template-only registered body-part inspection, visible-source and reconstructed geometry PNGs, inferred masks and portable ZIP; see [67C](docs/phases/PHASE67C.md). CPU and desktop acceptance pending; edited artwork segmentation and binding are not implemented.

67D binds unchanged procedural body parts to a geometry-derived Custom Rig and existing timeline, retaining the rest source and template profile; see [67D](docs/phases/PHASE67D.md). CPU and desktop acceptance pending.

67E adds staged two-pass AI hairstyles, geometric front hair sections, composite review and non-destructive layer acceptance; see [67E](docs/phases/PHASE67E.md). CPU and real-model desktop acceptance pending.

67F adds staged one-pass AI outfits with adjustable joint-guided garment sections, continuous or split-leg layouts, independent standard modular attachments and non-destructive acceptance; see [67F](docs/phases/PHASE67F.md). CPU and real-model desktop acceptance pending.

67G adds individual equipment profiles, joint-relative guides and manual grip/mount alignment through staged review; see [67G](docs/phases/PHASE67G.md). CPU and desktop acceptance pending; existing modular rig attachments are used.

67H adds equipment slots, stable layer IDs and body-compatible outfit visibility presets; see [67H](docs/phases/PHASE67H.md). CPU and desktop acceptance pending.

67I adds an equipped modular snapshot bridge to the registered custom skeleton and timeline, including same-template outfit refresh without losing animation keys; see [67I](docs/phases/PHASE67I.md). CPU and desktop acceptance pending; rigid equipment only.

67J extends equipped custom timelines with existing spring, soft and weighted motion settings and moving body-bone occlusion; see [67J](docs/phases/PHASE67J.md). CPU and desktop acceptance pending.

67K adds four independent registered direction recipes and shared custom timeline previews/retargeting, persisted with projects; see [67K](docs/phases/PHASE67K.md). CPU and desktop acceptance pending.

67L adds geometry-guided modular seam suggestions, targeted masks and non-destructive SDXL frame cleanup; see [67L](docs/phases/PHASE67L.md). CPU and real-model acceptance pending.


### Modular production — Phase 67O

Save reviewed outfit variants and baked standard rig previews directly to the Unified Asset Library. Export game-ready multi-clip packages from a saved character without replacing the current workspace. See [Phase 67O workflow and acceptance checklist](docs/phases/PHASE67O.md). CPU and desktop/native acceptance tracked separately.


### AI-first Modular (Phase 68A)

Generate an actual AI character directly in Modular using the shared Create model settings, or select Use as Modular base on a Create result. Review and accept a candidate before adding a body. The procedural mannequin remains an optional guide. [Workflow and limits](docs/phases/PHASE68A.md).


Phase 68B adds Prepare Modular reference, non-destructive artwork cleanup and framing, and reference-assisted generation using the existing compatible model queue. [Workflow](docs/phases/PHASE68B.md).


Phase 68E: match Modular hairstyle, clothing and equipment to the active AI body with saved joint guides and shared style notes. Review candidates before acceptance. [Workflow and limitations](docs/phases/PHASE68E.md).


Phase 68F adds fitted AI artwork custom rig snapshots and independent directional artwork capture and motion retargeting. [Workflow](docs/phases/PHASE68F.md).


Phase 68G: the Modular guide starts with actual AI artwork and directs the next production action; advanced tools remain available. [Desktop/GPU acceptance checklist](docs/phases/PHASE68G.md) (not yet executed).


## Modular production (69F)
69F-1 through 69F-9 merged; real desktop/GPU acceptance remains open. See [69F-10 desktop acceptance](docs/phases/PHASE69F10.md) for the end-to-end validation protocol.


## Phase 74H — Quality-gated production workflows

The History review panel can run a configurable technical quality gate over completed generation results. Candidates are classified as pass, review or retry with explanations and aggregate counts. A pass is never an automatic approval; original results remain intact. See [Phase 74H](docs/phases/PHASE74H.md). PR #298 CPU validation pending; desktop/GPU acceptance remains outstanding.
