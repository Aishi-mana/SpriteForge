# Phase 66G — Unified job visibility and cancellation

Global toolbar reports image queue, GPU lock and current full-frame video request. Image cancellation pending state remains visible until safe stop. Queue capacity/publication and cancellation/result commit are serialized; cancelled/failed staged output removed best effort; preserve concurrent notes/favourites. Re-run of random-seed successful job uses recorded first seed (fork still random). Queued image generation checks cancellation while waiting for GPU.

Full-frame video requests use one transient identity-bound active record, including Wan Control, AnimateDiff and LTX. Wan checks cancellation before startup, during startup and history polling and after node validation, exiting through existing owned child cleanup. No unrelated external process is terminated. Native AnimateDiff/LTX cancellation discards when inference returns, not immediate GPU interruption. Cancellation and delivery linearized, stale IDs rejected. No persistent video queue/history or generic cancellation of all studio GPU calls in this phase; other GPU activity indicated by lock only. Existing Discard preview remains separate.

## Acceptance
Regression tests cover cancellation during result save, identity, duplicate requests, late cancellation, random seed retry, lock cancellation. JavaScript syntax preflight passed; CPU and Windows GPU/desktop verification pending. Test queue pause/cancel/retry, cancel Wan startup/inference then regenerate, native discard and repeat, and competing GPU operation. No generation settings changed.
