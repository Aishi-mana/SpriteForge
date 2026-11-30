# Phase 69B-3 — Facial overlay foundation

Open Modular > Facial features & expressions. Import aligned transparent artwork or tag a selected non-body layer. Layers are rigid head attachments drawn in front. Put the manually prepared clean-face patch below expression layers. Select a standard clip and add show/hide keys using zero-based frame indices; the closed-eye blink preset inserts three keys. Original body artwork remains unchanged. Standard clip preview and synchronized layer sheets support visibility tracks. Custom skeleton snapshots retain static overlays only; AI face separation, clean-face reconstruction and grouped expression presets remain future work. Regression added; desktop/GPU acceptance not performed.

## 69B-3B — AI candidates
Select a compatible installed face parser in the semantic model selector; AI separate facial features returns recognized eyes, brows and mouth. For clean face or expression generation choose a tight rectangle and SDXL checkpoint; review the patch before adding it as a head-bound layer. Original body is untouched. The parser may miss features, particularly on stylized artwork; no real-model results verified. Patches need manual alignment/order review. Grouped presets and custom timeline remain pending.


69B-3C — Named expression groups, group visibility keys, custom timeline facial overlays, blink and alternating mouth presets. Custom tracks are authored in Modular and transferred with the custom rig snapshot. Regression added; CPU and desktop validation pending. No audio lip sync or verified AI quality.


69B-3D (2026-11-30 PHT) — PRs #216 and #217 passed CPU validation and merged. Added joint-estimated facial rectangles, parser-derived feature bounds, draggable region preview, expression preset selector, opt-in facial ordering and clickable visibility timeline. Added bounds regression. Actual model quality, desktop GPU acceptance, and shared Asset Library facial preset integration remain outstanding; no real model tests performed.
