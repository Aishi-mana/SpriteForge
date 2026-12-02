# 69F-10 — Real desktop acceptance

Status: CPU regression added; real Windows/GPU acceptance NOT RUN. Use the installed desktop app and actual model, not a mannequin fixture. Start with one clothed humanoid with distinct hair, hands and boots, then a second character with different proportions.

| Step | Action | Pass evidence |
|---|---|---|
| 1 | Create character from description; send to Modular or start production there | Actual AI artwork, identity reference retained |
| 2 | Prepare body, review joints and extract anatomy | 15 nonempty correctly assigned parts; no missing fingers/feet or misplaced waist |
| 3 | Review overlaps and optional inpaint | Original visible pixels preserved; no obvious seams in bent poses |
| 4 | Generate hair, face, underwear, outfit, footwear and equipment tasks as applicable | Matching identity, separate transparent assets, no unwanted duplicate body |
| 5 | Bind reviewed parts; preview idle, walk and attack | Stable pivots, no detached limbs, visible clipping or unwanted equipment drift |
| 6 | Pause appearance queue, restart app and recover latest checkpoint | Accepted assets remain; no duplicate requests; retry is available |
| 7 | Capture character in batch; switch to second and back | Each identity and checkpoint survives independently |
| 8 | Export one clip with independent streams (start with 4 frames) | ZIP opens, each PNG shares canvas and registration; correct layer ordering when assembled |
| 9 | Repeat generation and export without restarting | No stuck queue or GPU out-of-memory on supported settings |
| 10 | Import exported sequences into target engine | Timing, alpha and pivot verified independently |

Record app commit, model/backend, GPU/VRAM, resolution, elapsed time and peak VRAM if available. For each row record pass/fail/not run and attach a screenshot or sanitized error if needed. Keep actual generated assets and private logs local. A CPU pass is not evidence of visual quality or GPU acceptance.

Known limits: one active character, manual batch capture and review gates; baked independent PNGs, not live skeletal export; pixel recomposition may differ; fine binding is not equivalent to full custom skeleton skinning. Do not mark the phase accepted until the real tests pass.


## Continuation
#251 CPU passed and merged. Fixed current-character independent export checkbox forwarding, made package controls visible by default and blocked batch switching during checkpoint save. Regression exercises both export modes. Actual desktop acceptance remains open.
