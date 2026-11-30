"""Import explicit skeletal landmarks, not RGB/video pose estimation."""
import math
from . import custom_skeleton as cs, custom_timeline as ct, modular
from .modular_motion import ROLES

def transfer(profile,reference):
    p=cs.validate(profile)
    if not isinstance(reference,dict) or reference.get("version")!=1:
        raise ValueError("Expected version 1 skeletal reference JSON")
    frames=reference.get("frames")
    if not isinstance(frames,list) or not 2<=len(frames)<=32:raise ValueError("Reference requires 2–32 frames")
    fps=modular.integer(reference.get("fps"),1,60,"reference FPS")
    size=reference.get("size")
    if not isinstance(size,list) or len(size)!=2:raise ValueError("Reference needs canvas size")
    w,h=[modular.integer(v,1,8192,"reference dimension") for v in size]
    loop=reference.get("loop",False)
    if type(loop) is not bool:raise ValueError("Invalid reference loop")
    by={b["id"]:b for b in p["bones"]}
    aliases={k:k for k in by}
    for role,names in ROLES.items():
        dest=next((k for k in names if k in by),None)
        if dest:
            for k in (role,*names):aliases.setdefault(k,dest)
    tracks={};warnings=set()
    # Frame format: bone ID -> [head, tail], normalized coordinates.
    def direction(pair):
        if not isinstance(pair,list) or len(pair)!=2:raise ValueError("Invalid reference segment")
        a,b=[cs.point(v) for v in pair]
        dx,dy=(b[0]-a[0])*w,(b[1]-a[1])*h
        if math.hypot(dx,dy)<1e-6:raise ValueError("Coincident reference joints")
        return math.degrees(math.atan2(dy,dx))
    baseline=None
    for i,row in enumerate(frames):
        if not isinstance(row,dict) or not 1<=len(row)<=32:raise ValueError("Invalid reference frame")
        world={}
        for k,v in row.items():
            angle=direction(v)
            dest=aliases.get(k)
            if dest is None:warnings.add("Unmapped reference bone: "+str(k));continue
            if dest in world:raise ValueError("Duplicate mapped reference bone")
            world[dest]=angle
        if baseline is None:baseline=world.copy()
        if set(world)!=set(baseline):raise ValueError("Reference frames must contain consistent mapped bones")
        if not world:raise ValueError("No compatible reference bones")
        for k,angle in world.items():
            parent=by[k]["parent"]
            # Remove nearest observed ancestor's rotation, including connector chains.
            while parent is not None and parent not in world:parent=by[parent]["parent"]
            delta=angle-baseline[k]
            if parent is not None:delta-=world[parent]-baseline[parent]
            elif by[k]["parent"] is not None:warnings.add("Missing ancestor motion for "+k)
            value=(by[k]["angle"]+delta+180)%360-180
            tracks.setdefault(k,[]).append({"frame":i,"angle":round(value,4),"curve":"linear"})
    # Dense tracks are bounded by the existing 512-key contract.
    clip=ct.validate({"name":"Reference motion","count":len(frames),"fps":fps,"loop":loop,"tracks":tracks},set(by))
    return {"timeline":clip,"warnings":sorted(warnings),"mapped":len(tracks)}
