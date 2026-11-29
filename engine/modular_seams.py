"""Deterministic, geometry-guided local seam suggestions on baked modular frames.

Scores are repair hints, not a learned quality classifier. Deliberate outlines,
costume boundaries and narrow negative space can also be detected.
"""
import numpy as np
from scipy import ndimage as ndi

REGIONS={
    "neck":["head"],
    "shoulders":["l_arm_u","r_arm_u"],
    "elbows":["l_arm_l","r_arm_l"],
    "wrists":["l_hand","r_hand"],
    "hips":["l_leg_u","r_leg_u"],
    "knees":["l_leg_l","r_leg_l"],
    "ankles":["l_foot","r_foot"],
    "torso":["torso"],
}
TARGETS=("all",*REGIONS)

def analyze(frame,points,opts):
    w,h=frame.size
    arr=np.asarray(frame);alpha=arr[...,3]>0
    rgb=arr[...,:3].astype(np.int16)
    # Detect actual color discontinuities only between occupied neighboring pixels.
    # No wraparound; outer silhouette edges are handled separately.
    edges=np.zeros((h,w),bool)
    dx=(np.max(np.abs(rgb[:,1:]-rgb[:,:-1]),axis=2)>=35)&alpha[:,1:]&alpha[:,:-1]
    dy=(np.max(np.abs(rgb[1:]-rgb[:-1]),axis=2)>=35)&alpha[1:]&alpha[:-1]
    edges[:,1:]|=dx;edges[:,:-1]|=dx;edges[1:]|=dy;edges[:-1]|=dy
    radius=max(2,round(opts["radius"]*max(w,h)/100))
    # Only small gaps that closing would bridge. Keep all processing bounded.
    gap_radius=max(1,min(4,round(radius/4)))
    Y,X=np.ogrid[-gap_radius:gap_radius+1,-gap_radius:gap_radius+1]
    kernel=X*X+Y*Y<=gap_radius*gap_radius
    closed=ndi.binary_closing(alpha,structure=kernel,border_value=0)
    gaps=closed&~alpha
    gap_near=ndi.binary_dilation(gaps,iterations=1)&alpha
    edge_near=ndi.binary_dilation(edges,iterations=max(1,min(3,round(radius/5))))&alpha
    Y,X=np.ogrid[:h,:w]
    mask=np.zeros((h,w),bool);rows=[]
    target=opts.get("target","all")
    if target not in TARGETS:raise ValueError("Unknown modular seam target")
    for group,bones in REGIONS.items():
        if target not in ("all",group):continue
        for bone in bones:
            if bone not in points:continue
            a,b=points[bone]
            # Head starts at the neck, and each child starts at the actual joint.
            x,y=(b if group=="torso" else a)
            roi=(X+.5-x)**2+(Y+.5-y)**2<=radius*radius
            local_edges=edges&roi;local_gaps=gaps&roi
            candidate=(edge_near|gap_near)&roi
            if not opts["alpha_lock"]:candidate|=local_gaps
            pixels=int(candidate.sum())
            if not pixels:continue
            mask|=candidate
            rows.append({"region":group,"bone":bone,"point":[round(float(x),2),round(float(y),2)],
                         "edge_pixels":int(local_edges.sum()),"gap_pixels":int(local_gaps.sum()),
                         "mask_pixels":pixels})
    rows.sort(key=lambda v:(-v["gap_pixels"],-v["edge_pixels"],v["bone"]))
    return mask,rows
