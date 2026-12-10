# Phase 74H — Quality-gated production workflows

## Scope

Add a deterministic quality gate after candidate ranking. The gate classifies each candidate as **pass**, **review**, or **retry** using an explicit policy: minimum score, maximum issue count, review margin, and critical issue codes. It returns per-candidate reasons, aggregate counts, and an advisory first-pass recommendation.

## Guarantees

- A technical pass is not artistic approval; explicit human approval remains required.
- A failed or borderline candidate is never deleted or replaced.
- No automatic prompt edits, parameter changes, retries, or job dispatch occur.
- Unknown issue codes, malformed scores, and out-of-range policy values are rejected.

## API

`POST /api/asset-quality/gate` accepts the `ranked` array returned by `POST /api/asset-quality/rank`, plus optional policy fields `min_score`, `max_issues`, `review_margin`, and `critical_issues`. It returns decisions, counts, a recommendation, and `approval_required: true`.

## Verification

CPU regression: `tests/test_phase74h_quality_gate.py`. GPU inference, desktop visual acceptance, and real-world artistic approval remain separate and are not established by deterministic policy tests.
