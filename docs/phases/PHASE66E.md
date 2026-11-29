# Phase 66E — Generation speed and AI backend optimization

- Multi-variation local Qwen/Neta generation prepares validated paths, prompt and reference JPEG once, reuses the request with seed-only changes; workers remain individually owned and released for memory safety. Removed unused Qwen output JPEG sidecar (PNG unchanged).
- Native Diffusers constructs static sampling arguments and inspects flow signature once per batch. Existing sampler reset, per-image CUDA cache release and single-pipeline policy retained. Cache reuse is reported, not forced.
- Wan validates only required unique ComfyUI workflow node classes using targeted object_info endpoints, falling back to full registry for older builds or unavailable nodes. Missing nodes remain actionable. Fresh isolated ComfyUI runtime per job retained to avoid memory residency and external process conflict.
- GPU/RAM panel reports last wall-clock run per image/Qwen/Neta/Wan/control backend with stage timings, success and native image cache-hit flag. Wan inference bucket includes model load, sampling and encoding, not pure GPU time. No prompts, paths, or images stored in telemetry. Metrics session-only.
- Standard remains four-step by default, Native twenty; no model, sampling, guidance, resolution, precision, or offload defaults changed.

## Verification
Added mocked request/seed, timing and targeted node/fallback tests. Existing prompt parity test checks actual worker request payload rather than preparation call count. JS syntax preflight passed; full CPU and target Windows/GPU acceptance pending. Measure repeated cold/warm Generate and Wan standard with identical inputs; compare total time and buckets, record VRAM/RAM, check first/last and spatial modes, validate output quality and retry behavior. No measured speedup claimed.
