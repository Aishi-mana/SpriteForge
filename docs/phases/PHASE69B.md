# Phase 69B — Opt-in semantic segmentation interchange

2026-11-30 PHT. Branch: `phase-69b-semantic-segmentation` (based on PR #211). This is a **segmentation integration scaffold**, not a claim that an AI segmentation model is installed or executing.

## Implemented
- Optional semantic mask import in Modular artwork-parts review, maintaining the previous joint-guided estimates by default.
- Explicit model provenance and validated, confidence-gated RGBA PNG semantic mask format. **Red** = zero-based class index in the supplied class palette; **alpha** = confidence 0–255, with zero as unknown; G/B must be zero. PNG must be the exact source canvas size.
- Confidence below the selected threshold retains the joint-guided assignment. Non-transparent source pixels are assigned once; originals are not altered.
- Existing manual brush corrections take precedence over semantic labels and remain available.
- Optional semantic data is threaded through existing part preview, visible-part ZIP export, and inpaint reconstruction inputs. The source image and saved recipes are not modified automatically.
- Error responses for malformed masks, unknown palette values and mismatched canvases.

## Not yet implemented
- No automatic neural segmentation inference / model detection or download. The user must supply a compatible model-produced label mask; the current UI is experimental rather than a one-click AI detector.
- No native persisted semantic raster within the modular recipe/rig; binding continues to save manual corrections only and relies on its existing geometry. Therefore semantic masks are used for review/export/reconstruction only, not a permanent animation weight map.
- No automatically separated eyebrow/eye/mouth rig controls or expression timeline yet. Facial pieces are explicitly planned for subsequent 69 phase work.
- No claim of trained character-anatomy accuracy, real-model benchmarking, desktop/GPU acceptance or CI validation.

## Verification
Added `tests/test_phase69b_semantic.py` to check confidence fallback, user corrections, pixel conservation, provenance and invalid input rejection. Run locally with `python tests/test_phase69b_semantic.py` and existing artwork-part regression tests. Runtime validation not performed through GitHub connector.

## Continuation — local automatic inference
Install a compatible Transformers semantic-segmentation human-parsing checkpoint in `<configured models directory>/semantic_segmentation/<model name>/` with config.json, preprocessor_config.json and model.safetensors. No automatic download or remote code execution. In Modular > Separate AI artwork into body parts, refresh models, choose CPU or CUDA and click AI separate body parts. The checkpoint's recognized class labels are mapped to existing part IDs; unknown classes use joint estimates. Model inference is implemented but not verified with real weights. Face maps to head; individual facial features, persistent semantic binding and fine limb labels are not delivered. CPU default minimizes VRAM contention. Tests cover mapping/readiness, not real inference.


## 69B-2 — Persistent reviewed binding
Reviewed semantic input and manual corrections can be saved in the rig profile, restored on review and consumed by standard and custom animation. Changing fitted joints clears the binding. Model setup reports missing required files. Embedded hair follows head; embedded clothing/accessories still follow torso. Actual parsing quality and real desktop/GPU acceptance remain unverified; tests added, CI pending.
