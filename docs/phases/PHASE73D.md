# Phase 73D — Reliability integration

73A–C merged after successful CPU validation. 73D protects Character candidate panels from stale or empty responses, retains prior video on failed regeneration, checks identity/prompt/group changes during Modular checkpoint recovery, and clarifies the distinction between anatomical cutouts, reviewed binding and automatic joint animation. Existing World, Isometric, VFX and System Asset paths require further runtime verification; this is not a claim of full desktop acceptance.

## Desktop acceptance (not yet executed)
1. Generate Character artwork twice; switch workspace during the second request and confirm the prior candidates remain.
2. Generate an animation video; cause a subsequent request to fail and verify previous MP4 playback/download and existing frames remain available.
3. Save Modular progress, restart, recover, and verify approved body, appearance layers and rig. Change prompt while recovery is pending and verify no overwrite.
4. Prepare a body, review anatomical cutouts, save binding, preview Idle and Walk; inspect exported complete cutouts independently. Automatic joints alone are not proof of reviewed separation.
5. Generate World, Isometric, VFX and System assets twice; verify failure does not replace approved assets.
6. Validate on actual desktop GPU, including queue reconnection, VRAM failure and retry.

## Follow-up UX
The guided workspace must expose anatomical part thumbnails, explicit extraction/binding readiness and a single next action. Independently editable limbs must not be confused with geometric cutout previews. The present change clarifies status only; a dedicated visual body-part production workflow remains to be implemented.
