"""Bounded geometry-only timeline inspection and non-destructive refinement."""
import copy
from . import custom_skeleton as cs, custom_timeline as ct, custom_ik as ik, modular

def inspect(profile,size,threshold=45):
    p=cs.validate(profile)
    if "timeline" not in p:raise ValueError("Create a timeline first")
    w,h=[modular.integer(v,1,1024,"canvas dimension") for v in size]
    threshold=cs.number(threshold,5,180,"rotation threshold")
    clip=p["timeline"];poses=[];issues=[];peak=0.;contact_error=0.
    for i in range(clip["count"]):
        solved,_,reports=ik.solve(ct.pose(p,i),(w,h),i)
        poses.append({b["id"]:b["angle"] for b in solved["bones"]})
        for r in reports:
            if r["locked"]:contact_error=max(contact_error,r["error"])
            if r["error"]>.5:issues.append({"frame":i,"bone":r["end"],"kind":"contact_miss" if r["locked"] else "ik_miss","value":round(r["error"],3)})
    pairs=[(i-1,i) for i in range(1,len(poses))]
    if clip["loop"]:pairs.append((len(poses)-1,0))
    for a,b in pairs:
        for k in poses[b]:
            # Also flag raw wrap discontinuities, because the timeline interpolates
            # ordinary signed angles rather than shortest-path rotations.
            delta=abs(poses[b][k]-poses[a][k])
            peak=max(peak,delta)
            if delta>threshold:issues.append({"frame":b,"bone":k,"kind":"loop_jump" if b==0 else "rotation_jump","value":round(delta,3)})
    return {"issues":issues,"peak_rotation":round(peak,3),"max_contact_error":round(contact_error,3),"frames":clip["count"]}

def refine(profile,size,strength=.35,threshold=45):
    p=cs.validate(profile)
    strength=cs.number(strength,0,1,"smoothing strength")
    before=inspect(p,size,threshold)
    candidate=copy.deepcopy(p)
    clip=candidate["timeline"];count=clip["count"]
    controlled=set()
    parents={b["id"]:b["parent"] for b in p["bones"]}
    for chain in p.get("ik",[]):
        if chain["enabled"]:controlled.update((chain["end"],parents[chain["end"]]))
    changed=0
    for bone,keys in clip["tracks"].items():
        if bone in controlled or len(keys)<3 or any(k["curve"]=="step" for k in keys):continue
        old=copy.deepcopy(keys)
        for j,k in enumerate(keys):
            # Preserve one-shot endpoints and sparse intentional poses.
            if not clip["loop"] and j in (0,len(keys)-1):continue
            a=old[(j-1)%len(keys)];b=old[(j+1)%len(keys)]
            if (k["frame"]-a["frame"])%count!=1 or (b["frame"]-k["frame"])%count!=1:continue
            v=old[j]["angle"]
            if max(abs(a["angle"]-v),abs(b["angle"]-v))>180:continue
            if max(abs(a["angle"]-v),abs(b["angle"]-v))<=threshold:continue
            new=round(v+strength*((a["angle"]+b["angle"])/2-v),4)
            if new!=v:k["angle"]=new;changed+=1
    after=inspect(candidate,size,threshold)
    # Never offer a candidate that worsens the maximum locked contact residual.
    rejected=after["max_contact_error"]>before["max_contact_error"]+.001
    if rejected:candidate=p;after=before;changed=0
    return {"timeline":candidate["timeline"],"before":before,"after":after,"changed":changed,"rejected":rejected}
