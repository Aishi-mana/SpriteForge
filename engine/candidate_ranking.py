"""Comparable candidate ranking; technical measurements, not aesthetic judgment."""
from . import asset_quality, appearance_quality

FEEDBACK={
    "empty":"Check generation output and background extraction before retrying.",
    "no_clear_background":"Request a plain contrasting background or review alpha extraction.",
    "edge_contact":"Request full subject within frame with more padding.",
    "tiny_subject":"Request a larger centered subject without cropping.",
    "detached_regions":"Review detached details; regenerate with coherent connected anatomy if unintended.",
    "stray_pixels":"Review alpha cleanup or request clean isolated edges.",
    "soft_alpha":"Review edge softness and alpha extraction settings.",
    "reference_color_shift":"Retain the approved reference and request matching colors and lighting.",
}

def rank(images,kind="sprite",reference=None):
    if not isinstance(images,list) or not 1<=len(images)<=8:
        raise ValueError("Choose 1–8 comparable candidates")
    if any(not isinstance(u,str) for u in images) or sum(map(len,images))>24_000_000:
        raise ValueError("Candidate image budget exceeded")
    rows=[]
    for i,image in enumerate(images):
        technical=asset_quality.inspect(image,kind,reference)
        appearance=None
        if reference is not None and technical["metrics"]["opaque_fraction"]>0:
            try:appearance=appearance_quality.compare(image,reference)
            except ValueError:pass
        score=technical["score"]
        if appearance is not None:
            score=round(.7*score+.2*appearance["palette_similarity"]+.1*appearance["shape_similarity"])
        elif reference is not None:score=round(.7*score)
        feedback=[FEEDBACK[x["code"]] for x in technical["issues"] if x["code"] in FEEDBACK]
        if appearance and appearance["warnings"]:
            feedback.append("Check matching reference view, palette and silhouette; preserve intended changes.")
        rows.append({"index":i,"score":score,"technical":technical["score"],"appearance":appearance,"issues":technical["issues"],"feedback":feedback,"eligible":technical["metrics"]["opaque_fraction"]>0})
    rows.sort(key=lambda x:(not x["eligible"],-x["score"],x["index"]))
    best=rows[0] if rows[0]["eligible"] else None
    tied=bool(best and sum(x["eligible"] and x["score"]==best["score"] for x in rows)>1)
    return {"ranked":rows,"recommended":None if tied or best is None else best["index"],"tie":tied,"limitations":"Technical heuristics only; compare matching asset types and views. Does not judge artistic merit, prompt adherence or identity. No automatic approval."}

PARAMETER_GUIDANCE={
 "edge_contact":{"gen_size":64,"steps":3,"cfg":0.0,"note":"Increase generation size one supported step and request more canvas padding."},
 "tiny_subject":{"gen_size":64,"steps":2,"cfg":0.0,"note":"Increase generation size and explicitly request a larger centered subject."},
 "stray_pixels":{"steps":2,"cfg":-0.3,"note":"Try a modestly longer inference and cleaner isolated edges."},
 "soft_alpha":{"steps":0,"cfg":0.0,"note":"Review background-removal and alpha cleanup settings before changing inference."},
 "reference_color_shift":{"steps":0,"cfg":-0.5,"note":"Strengthen reference palette and lighting language; verify reference conditioning."},
 "detached_regions":{"steps":2,"cfg":-0.2,"note":"Clarify connected anatomy and specify which accessories should remain attached."},
}
PROMPT_GUIDANCE={
 "edge_contact":" Keep the complete subject fully inside the canvas with generous empty padding; do not crop.",
 "tiny_subject":" Make the subject large, centered, and clearly readable, filling most of the available canvas.",
 "stray_pixels":" Use clean isolated edges with no stray marks or detached speckles.",
 "soft_alpha":" Use crisp, clean silhouette boundaries and consistent opaque artwork.",
 "reference_color_shift":" Match the approved reference's palette, lighting, and dominant colors.",
 "detached_regions":" Keep anatomy coherent and connected; retain only explicitly requested detached accessories.",
}
def recommendations(row,params,learning=None):
    if not isinstance(row,dict) or not isinstance(params,dict):raise ValueError("Candidate and generation parameters must be objects")
    out={"parameters":{},"prompt_additions":[],"negative_additions":[],"reasons":[],"learned":[]}
    codes={x.get("code") for x in row.get("issues",[]) if isinstance(x,dict) and isinstance(x.get("code"),str)}
    # Aggregate parameter deltas so issue iteration order cannot change advice.
    deltas={"gen_size":0,"steps":0,"cfg":0.0}
    for code in sorted(codes):
        guidance=PARAMETER_GUIDANCE.get(code)
        if guidance:
            for key in deltas:deltas[key]+=guidance.get(key,0)
            out["reasons"].append(guidance["note"])
        if code in PROMPT_GUIDANCE:out["prompt_additions"].append(PROMPT_GUIDANCE[code])
    if deltas["gen_size"]:
        out["parameters"]["gen_size"]=min(1024,max(512,int(params.get("gen_size",768))+deltas["gen_size"]))
    if deltas["steps"]:
        out["parameters"]["steps"]=min(40,max(15,int(params.get("steps",25))+deltas["steps"]))
    if deltas["cfg"]:
        out["parameters"]["cfg"]=round(min(12,max(3,float(params.get("cfg",7))+deltas["cfg"])),2)
    if codes & {"stray_pixels","soft_alpha"}:out["negative_additions"].append(" stray pixels, detached speckles, blurry transparent edges")
    if learning:
        trends={x["issue"]:x for x in learning.get("trends",[])}
        for code in sorted(codes):
            trend=trends.get(code)
            if trend and trend["samples"]>=3:
                out["learned"].append({"issue":code,"samples":trend["samples"],"acceptance_rate":trend["acceptance_rate"],"evidence":trend["evidence"],"guidance":"Review this issue against prior explicit feedback; historical outcomes are advisory only."})
    out["prompt_additions"]=list(dict.fromkeys(out["prompt_additions"]))
    out["reasons"]=list(dict.fromkeys(out["reasons"]))
    return out

def retry_plan(row,params,attempt=1,learning=None):
    if not 1<=int(attempt)<=3:raise ValueError("Retry attempt must be 1–3")
    suggestion=recommendations(row,params,learning)
    return {"attempt":int(attempt),"strategy":"targeted-adjustment" if suggestion["prompt_additions"] or suggestion["parameters"] else "fresh-seed-review","suggestion":suggestion,"automatic_changes":False,"note":"Review and apply suggested prompt/settings changes before starting a new generation. Preserve the original candidate and record the new result separately."}
