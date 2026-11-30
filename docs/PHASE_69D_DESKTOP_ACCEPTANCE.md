# Phase 69D desktop acceptance

Status: not yet performed. Use a copy of a generated character with reviewed fitted joints and reconstructed cutouts.

1. Create an AI character, transfer it directly to Modular, separate the body, review masks and reconstruction, and save fitted joints.
2. Add independently registered hair, clothing, face layers and equipment. Include a soft or weighted garment across an elbow or knee and selective occlusion.
3. Bind to Custom Rig and confirm the rest frame matches the registered composite. Pose elbows, knees, shoulders, hips and head in both directions; inspect gaps, texture stretching, attachment drift and occlusion at 45, 90, 120 and 150 degrees.
4. Make idle, walk and combat clips; inspect extreme frames and loop boundaries. Save/reopen, swap an outfit, refresh the binding and verify the timeline is retained when geometry is unchanged.
5. Export and compare frames with preview. Record source dimensions, GPU/CPU, clip settings, screenshot evidence and failed frames. Repeat on a free weighted rig using both automatic methods.
6. Engine-only diagnostic: call engine.rig_quality.inspect(profile, (width,height)) for the current bone angles. Flags are advisory: outside-source-canvas may be intentional and transparent mesh cells count in quality totals. This is not a desktop UI control or IK/clip evaluator.

Acceptance requires actual visual inspection; CPU regressions alone do not establish quality. Registered body cutouts and garments still have different underlying weight fields, and unrelated garment pairs retain linear blending.


69D-7 (2026-11-30 23:22 PHT) — #228 CPU passed and merged. Added Custom Rig inspection endpoint and panel with clickable flagged bones, red source/posed overlays, revision-safe invalidation and attachment warnings for unsupported/nonconnected pairs. Added regression for report and UI wiring. Desktop acceptance: open Custom Rig > Rig quality inspection > Inspect current rig; verify warnings, change pose and confirm stale report clears. Current local angles only, not IK or timeline evaluation. CPU validation pending; automatic attachment refitting, shared body/garment weights and real desktop/GPU acceptance remain outstanding.
