# Phase 72J — UI integration and acceptance

2026-12-03 — 72A–72I integrated into main. PRs 277–279 passed CPU runs 661–664 before merge. Final refinements target actual input and candidate previews, manual save with autosave disabled, fresh composite export gating, recovery review reset, restore concurrency and queue-backed activity. Added mocked cross-studio handler tests. Final PR CPU validation pending; desktop/GPU acceptance is not claimed.

## Desktop acceptance (record pass/fail, model, GPU, and error details)

| Workflow | Required observation | Status |
|---|---|---|
| Startup/navigation | All 20 workspaces selectable; no browser console errors | Not run |
| Shared settings | Installed model and compatible LoRA selectable; preset persists on restart | Not run |
| Modular | Prompt → identity → body → cutouts → hair/clothes → approval → animation → export | Not run |
| Recovery | Save with autosave off; restart and recover; cancel restore without changing state | Not run |
| Character | Generate and approve artwork, convert to sprite | Not run |
| AI Animation | Import reference, standard Wan generation twice, preview/extract and export | Not run |
| World | Generate layered map, inspect masks, playtest | Not run |
| Isometric | Plan kit, approve candidates, compose map, playtest and export | Not run |
| VFX | Choose preset, render, preview, export | Not run |
| System assets | Generate kit/icon, review and export | Not run |
| Stability | Retry, cancel, switch workspace, check queue and save/reopen project | Not run |

Use a disposable test project and existing installed models. Keep logs and screenshots for any failures. CPU tests use mocked UI/engine contracts, not actual GPU generation. Final desktop acceptance requires execution on the target machine.
