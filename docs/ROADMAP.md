# Roadmap and known limits

This is a **candidate backlog**, not a release promise. The repository now includes implementations through Phase 61P-H on main (CPU validation passed; hardware validation pending); see [the handoff](../HANDOFF.md) and [phase notes](phases/) for implementation history. Functional correctness and hardware validation are separate.

## Current priorities (2026-11-26 UTC)

- Phase 61K-G: merged and CPU validated; manual reference-editing acceptance and measured GPU performance remain outstanding.
- Real Windows GPU, desktop interaction and native engine acceptance remain outstanding; prioritize Qwen, NetaYume and SDXL editing, mask alignment and project round trips.
- Phase 61L — Magic Background Eraser & Alpha Refinement: A conservative exterior segmentation (merged); B cast shadow removal (merged); C wand/erase/restore (merged); D edge refinement (merged); E protection and pixel preservation (merged); F workspace integration (merged); G testing and performance (merged).
- Phase 61M — Exact-Fit Modular Asset Generation (after 61L): generate isolated hair, outfits, armor and accessories against a fixed unclothed character sprite base; identical source canvas, origin, pose and proportions; preserve base pixels, support front/back layer order, transparent export, alignment validation and manual correction. Generative exact fit is a target, not a verified guarantee. See [61M-A and planned B–G](phases/PHASE61MA.md); A–G merged and CPU validated; real-model acceptance pending.
- Phase 61N — Generate prompt audit and body-base mode: [A](phases/PHASE61NA.md), [B](phases/PHASE61NB.md), and [C](phases/PHASE61NC.md) merged and CPU validated; [D integration](phases/PHASE61ND.md) merged and CPU validated. Real-model and desktop acceptance outstanding.
- [Phase 61O — Lightweight WebP image export](phases/PHASE61O.md): standalone lossless WebP download selector merged and CPU validated; existing PNG/game-engine packs unchanged.
- Phase 61P — VFX Animation Studio: [A standalone workspace and library](phases/PHASE61PA.md) merged and CPU-validated; [B advanced slashes/trails](phases/PHASE61PB.md) merged and CPU-validated; [C projectile paths](phases/PHASE61PC.md) merged and CPU-validated; [D explosion/impact chaining](phases/PHASE61PD.md) merged and CPU-validated; [E AI artwork](phases/PHASE61PE.md) merged and CPU-validated; [F timeline and keyframes](phases/PHASE61PF.md) merged and CPU-validated; [G character/combat integration](phases/PHASE61PG.md) merged and CPU-validated; [H export and stabilization](phases/PHASE61PH.md) merged and CPU-validated. All eight phases integrated; desktop/GPU/native engine acceptance pending.
- Phase 61Q — World Studio (painted/HD-2D and modern anime first): [A world foundation](phases/PHASE61QA.md) merged and CPU-validated; [B structured AI environment blockout and separated visual layers](phases/PHASE61QB.md) merged and CPU-validated; [C character-derived environment style profiles](phases/PHASE61QC.md) merged and CPU-validated; [D gameplay masks (walkable, collision, occlusion, depth)](phases/PHASE61QD.md) merged and CPU-validated; [E manual polish, prop placement and regional regeneration](phases/PHASE61QE.md) merged and CPU-validated; [F playtest with character animations, camera, depth/occlusion and VFX](phases/PHASE61QF.md) merged and CPU/JS-validated. Initial 61Q A–F scope integrated; final main CPU/JS validation passed; desktop/GPU acceptance pending. Further map transitions, NPCs, tile integration and native engine exports follow acceptance. Phase 61R — System Asset Studio approved.
- Phase 61R — [A theme/library/layout foundation](phases/PHASE61RA.md) merged, CPU/JS validated; [B shared game style profiles and AI UI kits](phases/PHASE61RB.md) merged, CPU/JS validated; [C panels/frames/nine-slice](phases/PHASE61RC.md) merged, CPU/JS validated; [D controls and states](phases/PHASE61RD.md) merged, CPU/JS validated; [E item/equipment/skill/status icons](phases/PHASE61RE.md) merged, CPU/JS validated; [F HUD/resource bars/cooldowns/damage indicators](phases/PHASE61RF.md) merged, CPU/JS validated; [G inventory/equipment/dialogue/menu templates](phases/PHASE61RG.md) merged, CPU/JS validated; [H animated UI effects/transitions](phases/PHASE61RH.md) merged, CPU/JS validated; [I interactive testing and World Studio integration](phases/PHASE61RI.md) merged, CPU/JS validated; [J export packs, compatibility and stabilization](phases/PHASE61RJ.md) merged, CPU/JS validated.
- Public-repository automatic CPU Actions enabled; manual dispatch retained and private automatic runs skipped.
- Phase 62 Windows packaging is on hold.
- See the [living implementation diary](IMPLEMENTATION_DIARY.md) for the full dated history, including Phases 49–61K-G.

## Historical verification backlog

The previous handoff recorded user testing through Phase 18, but **Phases 19-22 were not confirmed on the target laptop** at that point. Use the [manual testing checklist](TESTING_CHECKLIST.md), especially steps 15-22, before treating the following as production-ready:

- **Phase 19 — queue and history:** multi-job queue, pause/cancel, restart persistence, fork/re-run/compare.
- **Phase 20 — tiles and props:** seamless tiles, workbench, packed atlas and tileset exports.
- **Phase 21 — terrain sets:** 47-blob / 16-edge auto-tiles and Godot 4 / Tiled import and painting.
- **Phase 22 — corner/multi-terrain sets, animated tiles, solid flags and AI seam repair:** visual seams, exported collision and animation, and especially Godot multi-terrain painting semantics.

Automated tests exercise internal logic and fake SDXL calls; they do not establish real GPU quality, VRAM behaviour, Tauri/browser rendering or Godot/Tiled import compatibility. Track observed failures before adding more export formats.

## Implemented since Phase 22 (live verification pending)

- Phase 23: multi-style pixel and HD character generation.
- Phase 24: HD rig animation and exports.
- Pose preset library: editable and reusable Reference Pose presets.
- Phase 25: custom rig keyframes.
- Phase 26: actual first/final reference images and AI or crossfade in-betweens.
- Phase 27: optional soft elbow/knee deformation.
- Phase 28: multi-model text generation and LoRA family checks; standalone NetaYume and Qwen Rapid routes using shared local model files and native image references. SDXL-only ControlNet/inpaint remain.
- Phase 29: master-reference directional character generation, shared framing, palette and approved-view locks.
- Phase 30: feature-level reference guidance and separate appearance candidates.
- Phase 31: modular layer compositor and reusable recipes.
- Phase 32: AI-assisted isolated modular assets, approximate fitting and explicit approval.

See the corresponding [phase notes](phases/) for scope and limitations. Regression tests have been added but the full suite and live hardware workflows have not been verified.

## Historical backlog and delivered milestones

1. **Phase 33 implemented (validation pending):** modular bone attachments, body-only saved rig and standard clip previews/export. Phase 34 adds opt-in soft elbow/knee garment meshes and independent spring-chain motion for flexible layers (validation pending). Phase 35 adds synchronized independent animation sheets and an engine-neutral manifest with optional hidden alternatives (validation pending). Phase 36 bundles Godot 4 and Unity desktop runtime components for synchronized clip playback, equipment choices and loadout persistence (engine validation pending). Phase 37 adds optional manual two-bone weight painting, explicit depth overrides and selected body-part occlusion baked into exported layers (validation pending). Phase 38 adds a cross-project character/asset/rig snapshot library and local model/LoRA readiness manager (validation pending). Phase 39 begins integration testing and stability fixes; full validation is a release gate before new character features.
2. **Character improvements:** precise masked editing, semantic asset extraction, garment fitting, improved multiview conditioning and per-clip secondary motion presets.
3. **First-run setup wizard:** extend Phase 38 model readiness inspection with dependency version validation and optional IP-Adapter/ControlNet setup.
4. **Pixel editor extras:** layers, copy/paste, tile mode, outline/shade tools and palette ramps.
5. **More exports:** Aseprite `.aseprite`, Godot `AnimationPlayer` scenes, Unity prefab generation.
6. **Automatic rig-weight tuning from AI cleanup:** experimental because mapping edited pixels back to the rig is unreliable.
7. **Deferred tiles/terrain:** art-derived collision/navigation polygons, AI-painted terrain edges, per-pair border widths and Godot multi-terrain verification. Resume after character work.


## Known limits

- **Model support is architecture and layout dependent.** SDXL retains reference, skeleton and inpainting; the specific standalone NetaYume and Qwen Rapid routes add native image references. SD1.5 and supported Diffusers-format Lumina 2, FLUX.1, SD3 and Qwen-Image text-generation routes are experimental. Check exact model/LoRA compatibility and installed runtime components.
- On an **8 GB GPU**, ControlNet/skeleton mode uses CPU/sequential offload and may take minutes per image; large generation settings can still cause OOM.
- Reference-pose and view generation may drift from the character's original identity or silhouette. The rig produces the most repeatable animation frames.
- Rigid movement remains available; optional soft mesh elbows/knees can stretch or fold. Front/back walking is simplified and three-quarter views approximate. AI reference guidance does not guarantee identity or exact feature locks.
- AI joint cleanup is slow and most useful for small frames; its output must be reviewed. Modular asset generation is not semantic extraction or exact garment fitting. Modular animation supports independent baked layer sheets; the runtime is not a live skeletal system.
- Current tile collision is a full square for manually marked solid tiles; **art-derived polygons and terrain collisions are not implemented**.
- Godot/Tiled outputs are format-tested, but **import/painting must be verified in the actual target editors**. Multi-terrain Godot painting is explicitly best effort.
- The desktop shell targets Windows; real inference, memory use and renderer behaviour are not established by the headless unit tests.

## Maintenance follow-ups

Clean up already-tracked runtime files (local configuration, logs, history) and duplicate root phase notes *separately* after confirming any needed user data is backed up. See [Repository workflow](REPOSITORY_WORKFLOW.md).

Phase 40: independent custom skeleton hierarchy editor and rigid CPU pose preview; Phase 41 adds normalized multi-bone mesh binding and weight painting. Phase 42 adds custom rig rotation tracks, interpolation, onion skins, playback and baked clip export. Phase 43 adds analytical two-bone IK, target tracks and authored canvas-space foot contacts. Phase 44 adds selective masked SDXL cleanup and non-destructive accepted custom timeline frames. Phase 45 adds editable bone mappings, reusable motion bundles and proportional IK/contact retargeting. Phase 46 adds multi-actor scene composition, independent timing and flattened scene export. Phase 47 adds deterministic procedural VFX, actor attachments and transparent effect export. Phase 48 adds persistent generation batches and sequential project animation exports. Phase 49 subsequently introduced CPU integration coverage; Phases 50–61K-G are recorded in the living diary.

- Proposed next major phase after 61R: full-frame sprite animation (image-to-video and reference-guided redrawn frame paths, temporal consistency, transparent extraction, alignment, cleanup and sprite-sheet export). Existing skeletal workflow remains optional; model/backend feasibility pending.

- Phase 61S — [A full-frame Animation Studio foundation](phases/PHASE61SA.md) merged, CPU/JS validated; [B video backend](phases/PHASE61SB.md) merged, CPU/JS validated; [C reference-guided motion](phases/PHASE61SC.md) merged, CPU/JS validated; [D frame extraction](phases/PHASE61SD.md) merged, CPU/JS validated; [E consistency](phases/PHASE61SE.md) merged, CPU/JS validated; [F interpolation](phases/PHASE61SF.md) merged, CPU/JS validated; [G keyframe editing](phases/PHASE61SG.md) merged, CPU/JS validated; [H loops/directions](phases/PHASE61SH.md) merged, CPU/JS validated; [I combat](phases/PHASE61SI.md) merged, CPU/JS validated; [J integration/export](phases/PHASE61SJ.md) implemented, validation pending.

- Phase 62 — Full system audit, UX consolidation and stabilization: [62A queue and animation handoff](phases/PHASE62A.md) merged, CPU validated; [B browser workflow smoke tests](phases/PHASE62B.md) merged, CPU validated, browser execution pending; [C navigation/layout consolidation](phases/PHASE62C.md) merged, CPU validated; [D project/model/export integration](phases/PHASE62D.md) merged, CPU validated; [E desktop/GPU acceptance](phases/PHASE62E.md) tooling implemented, live execution pending.

## Current priority — animation quality before feature expansion (2026-11-28)

- 62H: Wan 2.2 shared runtime, Windows cleanup hotfix (#124), and extraction/idle improvements (#125) merged. User confirmed actual RTX 5070 Laptop GPU inference (80.40 seconds), MP4 delivery and 33 extracted frames. Extraction dependencies installed locally; launcher repair added.
- 62J-A (#126) and 62J-B (#128) merged and CPU validated: optional BiRefNet, RGB-gated temporal alpha correction, manual erase/restore. Restore requires matching aligned source PNG. Latest desktop screenshot shows intact face/armor compared with old keying, but user reports playback flicker, excessive idle movement and residual background. Selected transparency method is not fully visible in screenshot; do not assume BiRefNet inference verified solely from model detection.
- **Next: 62J-C — Animation polish and stability.** Diagnose raw video vs extracted alpha flicker; improve mask temporal coherence and edge/pocket cleanup without damaging foreground; expose actual extraction method and progress; support reprocessing current MP4 without generation and preserve undo/locks. Add constrained reference-based breathing loop option distinct from AI prompt intensity; preserve expression, equipment, planted feet and silhouette with user-adjustable small movement. AI prompts alone cannot guarantee movement amplitude.
- 62K-A/B: SAM 2.1 interactive segmentation and motion-aware mask propagation if runtime/checkpoint compatible; persistent foreground protection and original-frame recovery. Use existing sam2.1_hiera_small.pt in Downloads/AI models if compatible. Do not claim implemented until tested.
- Acceptance gate: on user's 8 GB RTX 5070 Laptop, verify raw vs extracted playback, no distracting mask flicker, enclosed gaps clean, face/white armor intact, restrained breathing and stable expression, seamless loop, PNG/atlas export and re-extraction/undo. Preserve source MP4. CPU tests do not establish visual quality. User explicitly prioritizes animation quality over new model features.
- After animation acceptance: promote validated transparency pipeline to a shared service for character/sprite generation and editing, equipment, icons/UI assets, environment props, effects and existing library artwork. Offer AI / conservative chroma / keep background; opt out for intentionally opaque artwork, maps and backgrounds. Validate soft effects separately.

## Deferred shared model integrations

- 62I: read-only shared model inventory and capability detection, including optional additional model folder.
- 62J: global BiRefNet/alpha refinement rollout after animation acceptance (A/B merged; C next).
- 62K: SAM 2.1 interactive segmentation and video tracking (pending).
- 62L: FLUX.2 Klein and Qwen GGUF generation/editing, with dependency checks.
- 62M: AI upscaling and artwork enhancement.
- 62N: AnimateLCM alternative animation backend.
- 62O: Qwen3-VL visual assistant.
- 62P: IC-Light relighting.

Each requires backend compatibility and desktop acceptance; detected files do not establish readiness. Keep primary actions visible and avoid duplicate model downloads. No manual GitHub Actions dispatch.


## Guided animation follow-up

- 62J-C3: Wan first/last reference conditioning (#133 merged, GPU quality unverified).
- 62J-C4: reusable timed pose descriptions, project persistence and JSON interchange (implementation pending validation). Text guidance only.
- 62J-C5: investigate Wan Fun Control 5B and actual spatial motion conditioning, verify model/runtime/license and 8 GB feasibility before rollout.
- 62J-C6: reference motion transfer; 62J-C7: quality and performance benchmarking. Keep controlled deformation as fallback. User confirmed renderer flicker fixed; controlled deformation quality unsatisfactory. Global transparency remains deferred until visual acceptance.


## 2026-11-28 PHT — 62J-C5 experimental spatial motion control

- #134 CPU validation passed and merged. Added native Wan22FunControlToVideo single-sampler graph based on Comfy-Org's 5B workflow (shift 8, CFG 5, uni_pc/simple, 20 steps), with GGUF loader option and distinct Wan2.2 VAE. Supports local Q4_K_M, Q3_K_M or BF16 file discovery; no downloads. Prepared pose/depth/edge MP4 or Canny preprocessing, bounded video resampling and model-specific UI. Existing 14B and LTX retained. Source: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_5B_fun_control.json and https://huggingface.co/QuantStack/Wan2.2-Fun-5B-Control-GGUF. File detection is not runtime validation; actual GPU, visual identity, control adherence and 8 GB memory acceptance pending. C6 automatic motion extraction and template-to-visual controls deferred. No manual CI dispatch.


## 2026-11-28 PHT — 62J-C7 animation benchmark

- #135 and #136 CPU validation passed and merged; #136 retargeted from C5 branch to main before merge. Added read-only CPU metrics for frame uniqueness, adjacent premultiplied pixel differences, seam difference, mask overlap, foreground area changes, centroid and bottom-edge drift, empty/opaque frames, dimensions, FPS and encoded size. Added four in-session candidate slots, synchronized-clock side-by-side playback at each candidate FPS, manually entered model labels, generation time, visual rating and notes, JSON metrics export, reference/settings mismatch warning. No automatic perceptual ranking, GPU timing, pose accuracy or identity scoring; no benchmark result claimed until real desktop samples are captured. Regression tests added. Next: desktop acceptance of guided models, then SAM2 tracking if needed. No manual CI dispatch.


## 2026-11-28 PHT — 62J-C8 friendly animation workflows

- User confused by raw spatial MP4 and first/last conditioning controls. Added friendly workflow selector: guided AI loop (default), built-in motion guide (experimental Fun 5B), standard AI, quick deformation and advanced. Advanced model/endpoint/custom clip controls collapsed. Added 11 procedural OpenPose-style guide presets, chibi/standard proportions, reference alpha-bounds alignment, movement strength, exact loop endpoints, CPU preview and automatic preparation before generation. These are approximate front-facing skeletons, not tracked anatomy or guaranteed model adherence. Custom guide and existing benchmark remain available. Regression tests added; actual desktop UI and GPU quality remain unverified. No manual CI dispatch or downloads.


## Phase 63 — Paired animations (2026-11-28 PHT)

63A–63I merged through PR #160; PR CPU validation passed. Desktop/GPU acceptance remains pending. See phase notes and living diary.

## Phase 64 — Direct animation editing and character replacement (user-approved, next)

Goal: edit existing animation appearance while preserving source motion, frame timing, direction, positions and paired partner. Exact raster motion preservation is a goal, not an AI guarantee. Preserve originals and stage candidates before applying. Do not change default Wan behavior.

- 64A — Direct Animation Editor foundation: isolated source/candidate session, frame selection, comparison, staged edits, undo/discard and safe apply.
- 64B — Motion and pose reference extraction: reuse existing frame sequences, spatial guides and compatible local motion controls.
- 64C — Character reference replacement: reference-guided appearance transfer on existing motion.
- 64D — Outfit, appearance and equipment editing across selected or all frames.
- 64E — Temporal consistency and flicker correction.
- 64F — Selective paired character replacement, preserve untouched partner and interaction timeline.
- 64G — Direct video editing and sprite extraction; preserve raw MP4, distinguish re-generation from exact video edits.
- 64H — Original/edited comparison, undo, independent exports and review.
- 64I — Integration and desktop/GPU validation.

## Phase 65 — Unified asset library (user-approved, after Phase 64)

Extend existing local modular library, not another isolated library. Shared asset picker and compatible actions across studios and queue/history. Store character references, sprites (PNG/WebP), editable animation frames/timing/pivots, paired interactions, original generated MP4/settings, environments/maps/tiles, effects, UI assets and rigs. Store video files on disk, not embedded in project JSON. Preserve originals and project copies; explicit save/delete/replace. Animated sprite and video viewers accessible independently of projects.

- 65A — Unified asset storage and registry.
- 65B — Central library interface, search/filter and browsing.
- 65C — Shared shortcuts and asset selection: Open Library, Save as Asset, Preview, Edit, Animate, Use in Pair, Use in World, Export.
- 65D — Animated sprite storage and viewer (FPS, stepping, zoom, transparency, loop).
- 65E — Generated video storage and viewer (MP4 playback, scrubbing, speed, extraction).
- 65F — Cross-studio asset routing and compatible queue/result shortcuts.
- 65G — Collections, tags and favorites.
- 65H — Versions, relationships and provenance.
- 65I — Migration, performance and desktop validation.

User elected to implement 64 before 65. Both roadmaps retained for chat handoff. Avoid manual CI dispatch; verify and merge passed PRs before subsequent phases.


## Phase 66 — Full-system usability, performance and stability (2026-11-29 PHT)

66A–J merged with CPU validation; final PR #188 run 46211531535 passed and merged at 0686e3b. Actual Windows desktop/GPU/quality, performance and native engine import acceptance not yet executed. See [Phase 66J](phases/PHASE66J.md) and [living diary](IMPLEMENTATION_DIARY.md). Packaging remains on hold.


## Phase 67 — Modular character production & animation (user-approved)

Build on existing Modular, Custom rig, asset generation and Unified Asset Library, not a new isolated studio. Fixed shared rest canvas and body identity; independent artwork parts, reusable joints and clips, non-destructive approval, and compatible equipment. Distinguish existing standard modular motion from future custom timeline and full-frame AI animation. Exact anatomical fit, hidden-region reconstruction and automatic segmentation require review.

- 67A — Unified modular production workspace (merged; CPU passed).
- 67B — Base body generation and proportions (merged; CPU passed).
- 67C — Body-part separation and hidden-region reconstruction (procedural template path merged; CPU passed; edited artwork segmentation pending).
- 67D — Shared skeleton, joint placement and automatic binding (procedural cutout rig merged; CPU passed; equipment binding later).
- 67E — AI hair generation and segmented hair layouts (merged; CPU passed; real-model review pending).
- 67F — AI clothing generation and garment separation (merged; CPU passed; real-model review pending).
- 67G — Weapons, armor and accessory attachments (merged; CPU passed; real-model review pending).
- 67H — Equipment slots, outfit presets and compatibility (merged; CPU passed).
- 67I — Custom joint animation and modular timeline integration (merged; CPU passed).
- 67J — Hair and clothing secondary motion, deformation and occlusion (merged; CPU passed).
- 67K — Multi-direction modular sprites and animations (merged; CPU passed).
- 67L — AI-assisted seam and joint correction (posed-joint local edge/gap suggestions and guarded SDXL repair; merged; CPU passed).
- 67M — Batch outfit and character variants (merged; CPU passed).
- 67N — Modular game-ready exports and runtime integration (merged; CPU passed).
- 67O — Asset Library integration, optimization and desktop validation (merged; CPU passed; desktop/GPU/native acceptance pending).


## Phase 68 — AI-first modular character production (user-approved)

Actual AI artwork is the default; procedural mannequins are optional guides. Preserve model choices and source images. Do not claim semantic segmentation or hidden anatomy reconstruction from a flattened image without review.

- 68A — Direct Create to Modular and inline AI base generation (merged; CPU passed).
- 68B — Existing AI artwork preparation and reference-assisted base workflow (merged; CPU passed).
- 68C — AI-assisted body-part separation and hidden-region reconstruction (merged; CPU passed; geometric masks plus reviewed SDXL inpainting).
- 68D — Joint fitting and binding for AI-generated artwork (merged; CPU passed).
- 68E — Character-consistent modular asset generation (merged; CPU passed).
- 68F — Advanced custom rig and directional compatibility for AI artwork (merged; CPU passed).
- 68G — Simplified end-to-end workflow (feature branch; CPU pending); desktop/GPU acceptance pending.


## Phase 69 — Real-world modular asset production and quality refinement

68A–G implementation merged; desktop/GPU acceptance pending.

- 69A — Desktop acceptance and modular workflow fixes (feature branch; CPU pending, desktop NOT RUN).
- 69B — Semantic segmentation interchange (experimental; opt-in external label masks, confidence fallback, manual corrections; local automatic inference implemented, real checkpoint acceptance pending). [Phase note](phases/PHASE69B.md). Facial layers (eyebrows, eyes, mouth) and animation expressions remain planned.
- 69C — Hidden-region reconstruction and automatic cutout integration.
- 69D — Advanced body deformation and seamless joints.
- 69E — Character identity and art-style consistency.
- 69F — Automatic multi-direction character generation.
- 69G — Cross-direction hair, clothing and equipment consistency.
- 69H — Reusable character designs and appearance presets.
- 69I — Batch asset production and quality comparison.
- 69J — Performance, stability and final acceptance.


- 69B-2 — Persistent reviewed semantic binding in standard/custom rigs, local checkpoint diagnostics; CPU validation pending. 69B-3 facial layers next.

- 69B-3 — Facial overlays, standard clip visibility keys and blink preset; AI face extraction, clean-face generation, grouped expression presets and custom timeline integration pending.

- 69B-3B — Local facial parsing and SDXL masked expression/clean-face candidates; real models unverified. Grouped expression presets and custom timeline next.


69B-3C — Named expression groups, group visibility keys, custom timeline facial overlays, blink and alternating mouth presets. Custom tracks are authored in Modular and transferred with the custom rig snapshot. Regression added; CPU and desktop validation pending. No audio lip sync or verified AI quality.


69B-3D (2026-11-30 PHT) — PRs #216 and #217 passed CPU validation and merged. Added joint-estimated facial rectangles, parser-derived feature bounds, draggable region preview, expression preset selector, opt-in facial ordering and clickable visibility timeline. Added bounds regression. Actual model quality, desktop GPU acceptance, and shared Asset Library facial preset integration remain outstanding; no real model tests performed.


69C foundation (2026-11-30 PHT) — PR #212 closed as superseded by #213; #218 CPU passed and merged. Added explicit approval and persistent additive bone reconstruction patches, standard/custom rig integration and regression. Restricted to original silhouette; standard soft joints unsupported with patches. Automatic hidden-region detection, seam quality, facial integration and real GPU acceptance remain pending.


69C-2 (2026-11-30 PHT) — Joint proximity overlap hints, cumulative hidden patches, optional inward alpha feather and hybrid soft/rigid rendering. Reconstructed limb pairs stay rigid; suggestions are geometric, not neural occlusion detection. Regression added. Facial base integration, true soft skinning of reconstructed patches, and desktop/model quality acceptance outstanding.


69C-3 (2026-11-30 PHT) — #219/#220 CPU passed and merged. Added complete cutout ZIP endpoint with visible/inferred/complete bone PNGs, facial assets, expressions and editable recipe; separate hidden texture soft-mesh underlays for standard animation. Regression added. UI export control blocked by empty connector response for large UI file. Actual soft deformation quality, hidden areas beneath equipment, desktop/GPU validation remain outstanding.


69C-4 (2026-11-30 PHT) — #221 CPU passed and merged. Recovered large UI via Git blob and connected complete ZIP export; aligned reconstruction generation with saved binding acceptance masks; conditioned facial expressions on visible approved clean-face layers; included independent equipment PNGs in complete archive. Added round-trip CPU regression. Hidden anatomy beneath embedded equipment, visual deformation quality, actual model and desktop/GPU acceptance remain unverified; no claim of full acceptance.


69D foundation (2026-11-30 PHT) — #222 CPU passed and merged. Added optional bounded silhouette/semantic-assisted joint refinement, per-joint review report and Modular refine button; explicit confirmation before changing saved joints invalidates reviewed masks and reconstruction. Existing soft skinning consumes fitted geometry. Regression added. Learned pose estimation, new automatic skin weights, attachment alignment and real desktop/GPU quality acceptance remain pending.


69D-2 (2026-11-30 PHT) — #223 CPU passed and merged. Added opt-in hierarchy-limited automatic weights for free custom weighted skeletons, smooth shared-pivot falloff, existing heatmap/paint integration and normalized-weight regression. Legacy distance method remains default. Registered Modular cutout snapshots retain their existing binding; semantic-aware per-pixel weights, reconstructed modular mesh integration and visual desktop acceptance remain outstanding.


69D-3 (2026-11-30 PHT) — Added connected-joint angular correction for free custom weighted skeletons using the existing Anatomy automatic method. Smooth pair weighting preserves radius at equal influence, retains single-bone transforms and legacy distance behavior. Regression covers signed bends through 180 degrees and fixed shared pivots. CPU validation pending; mesh foldover, seam repair, attachment alignment, Modular cutout integration and visual acceptance remain outstanding. Previous 69D-2 actual PR #224 passed CPU and merged.


69D-4 (2026-11-30 PHT) — #225 CPU passed and merged. Added bounded signed-triangle backtracking for anatomy corrections and source-textured half-angle joint underlays behind registered reconstructed body cutouts. Tests cover unsafe correction, safe translation, patch bounds, missing neighbors and rest. Existing baseline folds, connector-only shoulder/hip rotations, attachment/occlusion synchronization and desktop visual acceptance remain outstanding. CPU validation pending.


69D-5 (2026-11-30 PHT) — #226 CPU passed and merged. Added tagged source-textured underlays for active connector hinges and reused rendered seam pixels in selective equipment occlusion, including hand/foot grouping. Retained existing attachment, facial and spring transforms and snapshot format. Regression covers connector rotation, selective occlusion and rest. CPU validation pending; garment mesh/body shape synchronization, visual attachment stability and desktop acceptance remain outstanding.


69D-6 (2026-11-30 PHT) — #227 CPU passed and merged. Added guarded shared-pivot angular correction for directly connected Modular garment meshes, retained linear fallback for other pairs, and engine-only current-pose rig quality report (short bones, extreme rotations, canvas bounds, weighted triangle quality). Added regression and desktop acceptance checklist. CPU validation pending. Full body/garment weight-field synchronization, UI diagnostics, automatic attachment refitting and real Create-to-Animate desktop/GPU acceptance remain outstanding.


69D-7 (2026-11-30 23:22 PHT) — #228 CPU passed and merged. Added Custom Rig inspection endpoint and panel with clickable flagged bones, red source/posed overlays, revision-safe invalidation and attachment warnings for unsupported/nonconnected pairs. Added regression for report and UI wiring. Desktop acceptance: open Custom Rig > Rig quality inspection > Inspect current rig; verify warnings, change pose and confirm stale report clears. Current local angles only, not IK or timeline evaluation. CPU validation pending; automatic attachment refitting, shared body/garment weights and real desktop/GPU acceptance remain outstanding.


69E-1 (2026-12-01 PHT) — #229 CPU passed and merged. Added deterministic humanoid idle, walk, run and wave motion templates, semantic bone aliases, bounded editable timeline tracks, API and Custom Rig controls. Existing timeline replacement requires confirmation; IK disabled and frame keys/locks cleared; custom facial timeline keys block replacement. Regression added. CPU validation pending. No learned motion model, prompt parsing, foot locking or visual acceptance yet. 69D desktop acceptance, shared garment weights and attachment refitting remain open. Planned 69E-2 natural language; 69E-3 locomotion/IK; 69E-4 combat; 69E-5 expressions; 69E-6 reference transfer; 69E-7 quality; 69E-8 integration.


69E-2 (2026-12-01 PHT) — Added bounded English instruction interpretation for idle/walk/run/wave, speed and intensity modifiers, mirrored canvas-side waves and upper-body scope. Unsupported words reported, conflicting instructions and known unsupported combinations rejected. Custom Rig presents interpreted settings for review before generating. Regression added. Stacked on #230 while CPU validation pending. Rule-based, not an LLM; no arbitrary actions, physical gait/IK, or visual acceptance yet.


69E-3 (2026-12-01 02:06 PHT) — #231 CPU passed and merged. Added optional in-place walk/run IK ankle trajectories, alternating scheduled stance locks, normalized targets, stride controls and editable contact keys. Generated leg IK replaces previous chains after confirmation; competing rotation tracks removed. Legacy procedural option retained. Regression covers finite solve, reachable stance, stride and source preservation. CPU validation pending. Synthetic contacts are not measured from artwork; ankle locks do not guarantee sole contact, realistic gait, root translation or visual loop quality. Desktop acceptance remains open.


69E-4 (2026-12-01 PHT) — #232 CPU passed and merged. Added eight stylized combat templates, staged ready/anticipation/impact/follow-through/recovery tracks, one-to-three-action combos, canvas-side mirroring, editable timeline and impact-frame feedback in Custom Rig. Existing IK disabled and keys/locks cleared after confirmation. Regression covers templates, phase order, bounds and mirroring. CPU validation pending. Existing registered weapon attachments follow their bones; no automatic grip, two-hand contact solver, hit detection, persistent impact markers, blended combo transitions or desktop visual acceptance yet.


69E-5 (2026-12-01 PHT) — #233 CPU passed and merged. Added selected-role facial timing for blink/action/hit using hidden variants already registered with custom visibility keys, optional gentle head-bound hair spring setup, snapshot-only application preserving skeletal timeline and IK, and regression coverage. Existing cape/equipment settings retained. CPU validation pending. Timing is procedural and not synchronized to persistent combat event markers; no new facial artwork, automatic cape classification, or desktop visual acceptance. Changes to snapshot facial keys are reviewable via existing Modular controls after manual transfer; no dedicated key editor in Custom Rig.


69E-6 (2026-12-01 PHT) — #234 failed CPU validation due to invalid stable IDs in test fixture; corrected to 32 lowercase hex digits, validation pending. Added explicit normalized skeletal landmark JSON import (2–32 frames), aspect-aware direction deltas relative to first frame, ancestor motion removal, semantic aliases, editable local rotation tracks and timing preservation. Custom Rig includes example JSON export and guarded timeline replacement. Regression added. No automatic RGB/video pose extraction, translation, IK transfer from landmarks, or visual acceptance; existing retargeter remains available for complete rig timelines. Stacked on #234 pending validation.


69E-7 (2026-12-01 PHT) — #234 and #235 CPU passed and merged. Added solved timeline geometry inspection for rotation jumps, loop transitions and IK residuals; conservative dense-track smoothing with before/after metrics, locked-contact residual rejection, explicit acceptance and revision-scoped undo. Sparse/stepped tracks, IK-controlled bones and one-shot endpoints are preserved. Added regression tests. CPU validation pending; visual before/after playback, automatic contact correction, image-based flicker detection and desktop acceptance remain outstanding.


69E-8 (2026-12-01 PHT) — #236 CPU passed and merged. Added guided Custom Rig modular animation workflow with readiness feedback and shortcuts to motion, combat, reference JSON, expressions, quality inspection, render and export. Added equipped character CPU integration regression and desktop acceptance checklist. CPU validation pending. Phase 69E implementation scope is consolidated, not desktop accepted; outstanding image/video pose extraction, learned motion planning, physical gait/grip solving, rendered before/after comparison and 69D rigging gaps remain documented.


## Phase 69F — Single-prompt modular character production (2026-12-01 PHT)

69E-8 CPU passed and merged (#237). User approved making complete modular character package generation the main 69F objective. Target: one description → identity reference → clean body → fitted joints → independent head/torso/waist and bilateral upper/lower arms, hands, thighs, shins, feet → reconstructed overlap → front/back hair, facial variants, underwear, outfit, footwear, equipment → registered assembly and editable rig/package → animation.

69F-1: Added explicit fresh versus alternative AI body import, invalidated incompatible rig/template state, guided intelligent animation handoff, warning overlay invalidation, facial timing trimming/reset with alternate artwork retained. Added production planning API/UI, dependency-ordered manifest and JSON export. Planning only; no automatic inference or execution, no waist cutout implementation yet. Tests added; CPU validation and desktop acceptance pending.

Revised sequence: 69F-2 identity/reference and body preparation execution; 69F-3 complete anatomical cutout extraction including waist; 69F-4 hidden-region reconstruction/seam quality; 69F-5 consistent facial/hair/underwear/garment/equipment generation and alignment; 69F-6 automatic pivots and binding; 69F-7 animation quality; 69F-8 resumable single-prompt orchestration with review gates; 69F-9 batch/export/asset package; 69F-10 real desktop acceptance. Asset manifest is distinct from the 24-layer recipe budget. Do not claim independent assets exist until generated and reviewed.


69F-2 (2026-12-01 PHT) — #238 CPU passed and merged. Added production identity/base prompt API, shared queue generation of identity candidates, explicit identity selection or existing artwork reuse, reference-conditioned base generation with adjustable strength and optional notes, non-destructive transparent crop/padding and optional flat-background cleanup, explicit prepared-body acceptance and stale-result checks. Identity and candidates are session-only; queue history retains generated results. No guarantee of identical anatomy or style, garment removal, automatic joint fitting or full unattended pipeline. CPU regression added; GPU and desktop acceptance pending.


69F-3 (2026-12-02 PHT) — #239 CPU passed and merged. Added export-only 15-part anatomical partition using saved reviewed legacy labels and fitted pelvis/wrist/ankle subdivisions, separate waist/hands/feet, full-canvas transparent PNGs, per-part pivot/bounds metadata, missing-part warnings, click correction/undo and ZIP export. Preserves existing animation labels and source foreground pixels. Added regression coverage. CPU validation pending. No new learned segmentation, hidden anatomy synthesis, automatic fine-part rig binding or desktop acceptance; fine correction strokes live in the export manifest, not the legacy rig.


### 69F-4 — Bounded anatomical joint overlap (2026-12-02, Asia/Manila)
Implemented opt-in 0–32 px joint-local overlap candidates for fifteen registered cutouts, nearest visible part color extrapolation, original/estimate/mask review, inferred pixel counts and ZIP provenance. Visible artwork is immutable; no extension into background or fabrication of empty parts. This is CPU geometric reconstruction, not learned anatomy, SDXL integration, or full seam blending. Fine-part binding and real-world desktop acceptance remain pending. Regression tests added; validation pending.


### 69F-4 continuation — 2026-12-02 PHT
PR #241 CPU passed and merged. Added fine-part SDXL inpainting using fitted overlap masks, inferred-only RGB seam feathering (disabled for pixel art), session-local candidate review and explicit patch acceptance, ZIP validation against original visible pixels and overlap masks. Existing SDXL checkpoint required. Does not synthesize fully missing parts, automatically remove garments, or bind fine parts to animation. CPU regression added; desktop/GPU acceptance pending.


### 69F-5 — Guided character appearance production (2026-12-02 PHT)
69F-4 continuation #242 CPU passed and merged. Added production task routing for all eleven planned appearance assets, shared description and style notes, coordinated hair editor handoff, facial region suggestion and named expression variants, outer garment staging, independent base undergarment profile and fitted guide, footwear and equipment handoffs. Existing generation engines use active body reference; explicit generation and acceptance remain necessary. Underwear uses existing outfit category and must be layered beneath outer clothes; no guaranteed semantic separation or independent persistent production package yet. Regression tests added; CPU and GPU acceptance pending. Full automated execution is deferred to later production stages.


### 69F-6 — Fine anatomical binding (2026-12-02 PHT)
69F-5 #243 CPU passed and merged. Added opt-in saved fine binding with fifteen registered rigid surfaces, fitted pivot metadata, shared legacy skeleton pose matrices, separate static waist/wrist/ankle local rotation offsets, reviewed cutout strokes and overlap patches, binding signature, missing-part rejection and memory ceilings. Standard modular preview and export use the fine surfaces; body remains one combined layer in synchronized layer exports. Fine binding does not add independently keyframed joints, fine skin weights, or fine-part support to the custom skeleton renderer. Disable legacy body softness for fine rendering; clothing and equipment retain legacy attachments. CPU regression added; desktop/GPU acceptance pending.


### 69F-7 — Fine motion tracks and seam underlays (2026-12-02 PHT)
69F-6 #244 CPU passed and merged. Added persistent per-standard-clip absolute local angle curves for waist, wrists and ankles, normalized phase keys, eased interpolation and loop wrap, key edit/remove controls, and optional 0–12 px joint-local color underlays bounded by the original silhouette. Standard preview/export consumes saved curves and seam setting; extra surface memory is budgeted. No full fine-part skin deformation, automatic motion quality scoring or fine custom-skeleton integration yet. Underlay is geometric and may overlap adjacent colors; inspect each clip. CPU regression added; GPU/desktop validation pending.


### 69F-7 continuation — 2026-12-02 PHT
PR #245 CPU passed and merged. Added optional 0–32 px radial hinge flex for waist/hands/feet using existing two-transform mesh rasterizer, opt-in rigid hand/foot/belt equipment synchronization for matching explicit slots and legacy bones, persisted settings, and automatic preview alpha diagnostics (empty frames, canvas edge, disconnected components, large silhouette changes and loop transitions). Diagnostics are heuristics rather than learned visual scores. Fine flex is not full-body skin weighting; auto/weighted/spring attachments and custom skeleton integration are not covered. CPU tests added; desktop visual acceptance pending.


### 69F-8 initial — 2026-12-02 PHT
Added review-gated next-stage runner using one description, real recipe rig state, identity/base generation, body preparation, joint fitting, cutout review, appearance generator handoff, explicit selected-layer task assignment, and standard animation preview. Session-only identity/base review and named layer tracking are not persistent workflow checkpoints. Appearance generation and acceptance remain manual; automatic batch execution and complete package export remain outstanding. PR #246 separately failed flex sampling regression; hinge grid fix pushed on its own branch. CPU and desktop validation pending.


### 69F-8 continuation — 2026-12-02 PHT
PR #246 merged after CPU success; #247 passed CPU but conflicted with #246, so its changes are carried forward onto main-based continuation. Added next appearance candidate generation with existing generators, retry and pause-after-request, validated portable JSON checkpoint containing recipe, identity, selected groups and reviewed body fingerprint, and restoration with confirmation. Accepted layer names track progress. Manual review/acceptance and task assignment remain necessary between requests; no unattended batch or automatic durable checkpoint storage. In-flight candidates are not checkpointed. CPU and desktop acceptance pending.


### 69F-8 final implementation — 2026-12-02 16:22+08:00
PR #248 validation #578 Linux passed, Windows failed because the older workspace regression passed oversized JS via node -e (WinError 206). Fixed by using a temporary script file. Added opt-in start/resume appearance queue, explicit approve-and-continue accepting existing generator candidates, automatic next candidate dispatch, pause/retry and failure stop, atomic latest local checkpoint with debounced automatic saving and confirmed recovery. Queue does not auto-approve assets, preserve in-flight GPU requests, or run with the app closed. Latest recovery slot is overwritten; portable JSON export remains available. Identity/base/joints/anatomy remain separate review gates. CPU revalidation and desktop/GPU acceptance pending.


### 69F-9 — 2026-12-02 PHT
Added complete production ZIP from one or up to four saved reviewed checkpoints: identity, composite, editable recipe and checkpoint, rig, 15 registered anatomy PNGs with original visible parts and inferred masks, original and registered appearance layers, per-frame standard clips and quality diagnostics. Validates required appearance task names and reviewed binding; bounded atomic batch output, no fresh AI generation. Batch uses shared motion settings; per-character settings, batch generation orchestration, separate per-part animated sheets and desktop/GPU acceptance remain outstanding. PR #248 Windows workflow command length fix included as base dependency.


### 69F-9 continuation — 2026-12-02 PHT
PRs #248 and #249 passed CPU validation and merged; superseded #247 closed. Added persistent local batch of up to four character descriptions with validated individual checkpoints and derived next-stage status, explicit capture/switch and start-next controls. Added optional synchronized independent PNG frame streams for fifteen fine anatomical parts and included appearance attachments, streamed into archive with aggregate pixel and byte limits. Independent streams are full-canvas baked frames, not live skeletal data or guaranteed pixel-identical recomposition in pixel mode. Batch generation remains review-gated and one active character at a time; per-character capture is manual, no unattended generation. CPU/desktop acceptance pending.


69F-10 (2026-12-02 PHT): #250 merged after CPU success. Package integrity regression and real desktop acceptance protocol added; see docs/phases/PHASE69F10.md. Actual GPU and visual acceptance pending.


## Phase 70 — AI isometric tileset and map production (proposed)
See [Phase 70 roadmap](phases/PHASE70_ROADMAP.md). True diamond projection, configurable pixel footprint, coherent AI kits, terrain transitions, elevation, integrated painting, reusable sprites and native export acceptance. Existing orthogonal and raster workflows retained.


70A implementation: isometric map painter geometry, configurable footprint, painting and map export on feature branch. CPU/desktop pending; see [70A](phases/PHASE70A.md).


70B implementation: upright assets and independent ground anchors/footprints, simple depth ordering, overhang-aware exports; see [70B](phases/PHASE70B.md). CPU and desktop pending.


70C implementation: shared environment guidance, optional reference conditioning, role-specific AI candidates and reviewed tileset handoff; see [70C](phases/PHASE70C.md). CPU/desktop pending.


70D implementation: two-material isometric terrain kit, canonical source seam repair, 47/16 autotiles, connected brushes and B variations. See [70D](phases/PHASE70D.md). CPU/desktop pending.


70E implementation: terrain elevation, cliff faces, stair links, elevated prop anchoring and initial depth ordering; see [70E](phases/PHASE70E.md). CPU/desktop pending; traversal and advanced occlusion remain outstanding.


70F implementation: validated editable map save/open, preview layer visibility, inspection, flood fill and bulk collision tools; see [70F](phases/PHASE70F.md). CPU/desktop pending.


70G implementation: coordinated environment production plan, review queue, portable kit checkpoint and terrain/tileset reuse; see [70G](phases/PHASE70G.md). CPU/desktop pending.


70H implementation: portable sprite ZIP packages, lossless WebP option, ground atlas, metadata and flat Tiled files; see [70H](phases/PHASE70H.md). Native Godot/Unity adapters and elevated native import remain outstanding.


70I implementation: isometric character playtest, reusable frames, collision and stair rules, initial occlusion; see [70I](phases/PHASE70I.md). CPU/desktop pending.


70J integration changes committed; see [70J](phases/PHASE70J.md). Phase 70 implementation coverage A–J, acceptance remains open: CPU for J, desktop/GPU, native import and deferred features.


## Phase 74H — Quality-gated production workflows

Implemented on `phase-74h-quality-gated-workflows` (PR #298, stacked on PR #297): deterministic pass/review/retry decisions after candidate ranking, configurable score and issue thresholds, critical issue handling, per-candidate explanations and History UI integration. The gate is advisory and always requires explicit human approval. CPU validation is running; desktop/GPU and visual acceptance remain outstanding.
