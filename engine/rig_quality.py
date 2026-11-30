"""Read-only diagnostics for a validated custom rig pose."""
import numpy as np
from . import custom_skeleton, custom_skin, softmesh

def inspect(profile,size):
    profile=custom_skeleton.validate(profile)
    w,h=size
    if not (1<=w<=1024 and 1<=h<=1024):raise ValueError("Invalid diagnostic canvas")
    matrices,segments=custom_skeleton.transforms(profile,size)
    joints=[]
    for b in profile["bones"]:
        k=b["id"];a,z=segments[k]
        length=float(np.linalg.norm(z-a))
        flags=[]
        if length<2:flags.append("short_bone")
        if abs(b["angle"])>=120:flags.append("extreme_rotation")
        posed=matrices[k][:2,:2]@z+matrices[k][:2,2]
        if not (0<=posed[0]<=w and 0<=posed[1]<=h):flags.append("outside_source_canvas")
        if flags:joints.append({"bone":k,"flags":flags,"length":length})
    report={"joints":joints,"mesh":None,"binding":"cutout" if ("modular_recipe" in profile or "body_template" in profile) else profile.get("skin",{}).get("mode","rigid")}
    if report["binding"]=="weighted":
        uv,weights,ids=custom_skin.build_weights(profile,size,segments)
        dst=custom_skin.deform_vertices(profile,uv,weights,ids,matrices,segments)
        report["mesh"]=softmesh.mesh_quality(uv,dst)
    report["attachments"]=[]
    if "modular_recipe" in profile:
        known=set(matrices)
        for layer in profile["modular_recipe"]["layers"]:
            if layer["category"]=="body":continue
            attachment=layer.get("attachment","auto")
            motion=layer.get("motion",{})
            flags=[]
            if attachment not in known|{"auto","root"}:flags.append("unknown_attachment")
            if motion.get("mode")=="weighted":
                weights=motion["weights"]
                a,b=weights["bone_a"],weights["bone_b"]
                a="pelvis" if a=="root" else a
                b="pelvis" if b=="root" else b
                parents={bone["id"]:bone["parent"] for bone in profile["bones"]}
                if a not in known or b not in known:flags.append("unknown_weight_bone")
                elif parents.get(a)!=b and parents.get(b)!=a:flags.append("linear_blend_pair")
            if flags:report["attachments"].append({"layer":layer.get("name",layer["category"]),"flags":flags})
    return report
