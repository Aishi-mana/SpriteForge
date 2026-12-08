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
