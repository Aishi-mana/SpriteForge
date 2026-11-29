# Phase 66F — Animation and rendering performance

- Paired preview keeps both track rows and their frame buttons across playback ticks; rebuilds on changed timing/clip metadata/override markers. Only previous and new active cells change styling.
- Scene, custom rig timeline and VFX previews use elapsed monotonic time rather than increment-per-timer, skip redundant draws, and hold the final frame for its duration. Paired preview final frame now holds for its duration. Under load preview may skip intermediate frames to stay on time; exports retain every frame.
- Scene and custom timeline canvas backing sizes are reused; clear before compositing; onion-skin scratch canvas reused with blend mode reset. Full-frame thumbnails lazy/async decode; explicit decode error rather than stale preview.
- Full-frame PNG/atlas export validates once and decodes one source at a time; existing atlas packing, RGBA pixels and metadata preserved. Animated WebP still uses Pillow's frame list.
- No changes to model settings, output frame counts, FPS or pixel sampling.

## Verification
Added mocked clock/canvas/paired track identity tests and transparent export pixel/validation regression. JS syntax preflight passed; full CPU and Windows WebView/GPU acceptance pending. Test 32+ frame HD animations, two actors, scene/custom/VFX scrubbing and looping, final frame hold, onion skin, hidden workspace, exact exports. No actual desktop FPS or RAM measurements claimed.
