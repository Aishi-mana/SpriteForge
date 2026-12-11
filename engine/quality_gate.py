"""Deterministic, review-gated quality decisions for ranked generation candidates."""
from .quality_learning import ISSUES
CRITICAL_ISSUES = {"empty", "no_clear_background"}
DEFAULT_POLICY = {"min_score": 78, "max_issues": 0, "review_margin": 15, "critical_issues": sorted(CRITICAL_ISSUES)}

def evaluate(ranked, policy=None):
    if not isinstance(ranked, list) or not 1 <= len(ranked) <= 8: raise ValueError("Quality gate requires 1–8 ranked candidates")
    if policy is None: policy = {}
    if not isinstance(policy, dict): raise ValueError("Quality gate policy must be an object")
    unknown = set(policy) - set(DEFAULT_POLICY)
    if unknown: raise ValueError("Unknown quality gate policy fields: " + ", ".join(sorted(unknown)))
    p = {**DEFAULT_POLICY, **policy}
    for key, lo, hi in (("min_score", 0, 100), ("max_issues", 0, 8), ("review_margin", 0, 30)):
        v = p[key]
        if isinstance(v, bool) or not isinstance(v, int) or not lo <= v <= hi: raise ValueError(f"{key} must be an integer from {lo} to {hi}")
    critical = p["critical_issues"]
    if not isinstance(critical, list) or len(critical) > len(ISSUES) or any(x not in ISSUES for x in critical) or len(set(critical)) != len(critical):
        raise ValueError("critical_issues must contain unique known issue codes")
    decisions = []
    for pos, row in enumerate(ranked):
        if not isinstance(row, dict): raise ValueError("Each ranked candidate must be an object")
        score = row.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100: raise ValueError(f"Candidate {pos} has an invalid score")
        eligible = row.get("eligible") is True
        issues = row.get("issues") or []
        if not isinstance(issues, list) or len(issues) > 16: raise ValueError(f"Candidate {pos} has invalid issue data")
        codes = []
        for issue in issues:
            code = issue.get("code") if isinstance(issue, dict) else issue
            if code not in ISSUES: raise ValueError(f"Candidate {pos} has an unknown issue code")
            if code not in codes: codes.append(code)
        critical_found = sorted(set(codes) & set(critical))
        reasons = []
        if not eligible: reasons.append("Candidate has no usable foreground content.")
        if critical_found: reasons.append("Critical issue(s): " + ", ".join(critical_found) + ".")
        if len(codes) > p["max_issues"]: reasons.append(f"{len(codes)} detected issue(s) exceed the allowed {p['max_issues']}.")
        if score < p["min_score"]: reasons.append(f"Score {score} is below the pass threshold {p['min_score']}.")
        if not eligible or critical_found or score < p["min_score"] - p["review_margin"]: status = "retry"
        elif score >= p["min_score"] and len(codes) <= p["max_issues"] and not critical_found: status = "pass"
        else: status = "review"
        if status == "pass": reasons.append("Technical gate passed; explicit human approval is still required.")
        elif status == "review": reasons.append("Borderline candidate: inspect it before deciding.")
        else: reasons.append("Candidate should be corrected or regenerated before approval.")
        decisions.append({"index": row.get("index", pos), "status": status, "score": round(float(score), 2), "issues": codes, "critical_issues": critical_found, "reasons": reasons, "approval_required": True})
    counts = {key: sum(x["status"] == key for x in decisions) for key in ("pass", "review", "retry")}
    return {"policy": p, "decisions": decisions, "counts": counts, "approval_required": True, "recommended": next((x["index"] for x in decisions if x["status"] == "pass"), None), "limitations": "A technical pass is not artistic approval. No candidate is auto-approved, replaced, or deleted."}
