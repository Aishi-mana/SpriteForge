"""Independent modular layer animation using the base skeleton's world matrices."""
import hashlib
import math
import re
import numpy as np
from PIL import Image
from . import modular, rig

def validate_profile(profile):
    if not isinstance(profile,dict):raise ValueError("Invalid modular rig profile")
    key=profile.get("body_key","")
    if not isinstance(key,str) or not re.fullmatch("[0-9a-f]{64}",key):raise ValueError("Invalid body rig key")
    j=profile.get("joints")
    if not isinstance(j,dict) or set(j)!=set(rig.JOINTS):raise ValueError("Missing modular rig joints")
    out={}
    for name,p in j.items():
        if not isinstance(p,(tuple,list)) or len(p)!=2 or any(isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or not 0<=v<=1024 for v in p):
            raise ValueError("Invalid modular rig joint")
        out[name]=[float(v) for v in p]
    result={"body_key":key,"joints":out}
    if "part_strokes" in profile:
        strokes=profile["part_strokes"]
        allowed=set(rig.BONE_NAMES)|{"hair","clothing","accessory"}
        if not isinstance(strokes,list) or len(strokes)>256:raise ValueError("Invalid binding strokes")
        result["part_strokes"]=[]
        for s in strokes:
            if not isinstance(s,list) or len(s)!=4 or s[0] not in allowed:raise ValueError("Invalid binding stroke")
            result["part_strokes"].append([s[0],modular.integer(s[1],0,1023,"x"),modular.integer(s[2],0,1023,"y"),modular.integer(s[3],1,128,"radius")])
    if "semantic_binding" in profile:
        from . import artwork_parts
        result["semantic_binding"]=artwork_parts.validate_semantic_binding(profile["semantic_binding"])
    if "reconstructed_parts" in profile:
        from . import reconstructed_parts
        result["reconstructed_parts"]=reconstructed_parts.validate(profile["reconstructed_parts"])
    if "fine_binding" in profile:
        from . import anatomical_cutouts
        result["fine_binding"]=anatomical_cutouts.validate_binding(profile["fine_binding"])
    return result

def prepare(recipe,include_hidden=False,clip=None):
    clean,images=modular.validate(recipe)
    visible=[i for i,l in enumerate(clean["layers"]) if l["visible"] and l["opacity"]]
    bodies=[i for i in visible if clean["layers"][i]["category"]=="body"]
    if len(bodies)!=1:raise ValueError("Select exactly one visible body layer")
    idx=bodies[0]
    def single(i):
        return modular.composite({**clean,"layers":[clean["layers"][i]]},[images[i]])
    body=single(idx)
    if not body.getchannel("A").point(lambda v:255 if v>=128 else 0).getbbox():
        raise ValueError("Body has no opaque pixels for rigging")
    key=hashlib.sha256(f"{body.width}x{body.height}:".encode()+body.tobytes()).hexdigest()
    profile=clean.get("rig")
    valid=profile is not None and profile["body_key"]==key
    joints=profile["joints"] if valid else rig.autoplace(body)
    for xy in joints.values():
        if xy[0]>body.width or xy[1]>body.height:raise ValueError("Joint outside body canvas")
    from . import face_layers
    indices=[i for i,l in enumerate(clean["layers"]) if i!=idx and l["category"]!="body" and face_layers.included(l,clip,include_hidden)]
    # Hidden alternatives render at their saved transform without changing the recipe.
    order=modular.layer_order(clean["layers"],indices,idx)
    behind=set(order[:order.index(idx)])
    attachments=[(modular.composite({**clean,"layers":[{**clean["layers"][i],"visible":True}]},[images[i]]),clean["layers"][i]["attachment"],i in behind,clean["layers"][i]["motion"],clean["layers"][i].get("occlusion",{}).get("bones",[]), [face_layers.active(clean["layers"][i]["face"],clip,fi,clean["layers"][i]["visible"]) for fi in range(32)] if clip and "face" in clean["layers"][i] and (not include_hidden or face_layers.animated(clean["layers"][i],clip)) else None) for i in indices]
    return clean,body,key,joints,valid,attachments

def describe(recipe):
    clean,body,key,joints,valid,attachments=prepare(recipe)
    return {"body":modular.png_uri(body),"body_key":key,"joints":joints,"saved_rig":valid,"bones":list(modular.ATTACHMENTS)}

def render(recipe,anim,count=8,facing="right",near="r",weapon="r",amp=1.,pad=0,overlap=1,softness=0,layer_sink=None,include_hidden=False,part_sink=None):
    clean,body,key,joints,valid,attachments=prepare(recipe,include_hidden,anim)
    if anim not in rig.CLIPS:raise ValueError("Select a standard rig animation")
    if facing not in ("left","right") or near not in ("l","r","both") or weapon not in ("l","r"):raise ValueError("Invalid rig orientation")
    count=modular.integer(count,1,32,"frame count")
    pad=modular.integer(pad,0,200,"padding")
    if not math.isfinite(amp) or not .3<=amp<=2:raise ValueError("Invalid motion amplitude")
    # Explicit lower memory ceiling for independently retained surfaces.
    margin=pad or round(rig.CLIP_PAD.get(anim,.25)*max(body.size))
    pixels=(body.width+2*margin)*(body.height+2*margin)
    if pixels*count>32_000_000:raise ValueError("Modular clip exceeds frame memory budget; lower size, frames or padding")
    # Each auto-partitioned layer may allocate up to ten surfaces; cap aggregate supersampled work.
    parts=sum(1 if motion["mode"]=="weighted" else len(rig.BONES) if bone=="auto" else motion["segments"] if motion["mode"]=="spring" else 1 for _,bone,_,motion,_,_ in attachments)
    occluders={b for _,_,behind,_,bones,_ in attachments if not behind for b in bones}
    ss=2 if clean["pixel"] else 1
    if pixels*ss*ss*(parts+(15*(2 if clean["rig"]["fine_binding"].get("seam") else 1) if valid and clean["rig"].get("fine_binding") else len(rig.BONES))+len(occluders))>32_000_000:raise ValueError("Too many visible bone layers for this canvas; hide alternatives or reduce size")
    if any(m["mode"]!="rigid" for _,_,_,m,_,_ in attachments) and pixels*ss*ss>8_000_000:
        raise ValueError("Deformable modular canvas exceeds memory budget; reduce size or padding")
    labels=None
    reconstructed=None
    if valid and ("part_strokes" in clean["rig"] or "semantic_binding" in clean["rig"] or "reconstructed_parts" in clean["rig"]):
        from . import artwork_parts
        labels=artwork_parts.animation_labels(body,joints,clean["rig"])
        if clean["rig"].get("reconstructed_parts"):
            from . import reconstructed_parts
            reconstructed=reconstructed_parts.patches(body,labels,clean["rig"])
    fine=None;tracks={};seam=0;flex=0;equipment={}
    if valid and clean["rig"].get("fine_binding"):
        from . import anatomical_cutouts as A
        binding=clean["rig"]["fine_binding"]
        if binding["signature"]!=A.binding_signature(clean["rig"]):raise ValueError("Reviewed binding changed; rebind anatomy")
        fine,_=A.bound_surfaces(clean,binding)
        tracks=binding["tracks"].get(anim,{});seam=binding["seam"];flex=binding["flex"]
        if flex and pixels*ss*ss>8_000_000:raise ValueError("Fine flex canvas exceeds memory budget")
        if binding["sync_equipment"]:
            equipment=fine_equipment_map(clean,clip=anim,include_hidden=include_hidden)
        labels=None;reconstructed=None
    return rig.render(body,joints,[],anim,count,facing,near,weapon,amp,pad,overlap,ss,
                      softness=softness,attachments=attachments,force_hd=not clean["pixel"],layer_sink=layer_sink,body_labels=labels,reconstructed=reconstructed,fine_surfaces=fine,fine_tracks=tracks,fine_seam=seam,fine_flex=flex,fine_equipment=equipment,part_sink=part_sink,fine_hierarchical=fine is not None)


def fine_equipment_map(clean,clip=None,include_hidden=False):
    from . import face_layers
    mapping={"left_hand":("l_arm_l","l_hand"),"right_hand":("r_arm_l","r_hand"),"left_foot":("l_leg_l","l_foot"),"right_foot":("r_leg_l","r_foot"),"belt":("torso","waist")}
    indices=[i for i,l in enumerate(clean["layers"]) if l["category"]!="body" and face_layers.included(l,clip,include_hidden)]
    out={}
    for index,i in enumerate(indices):
        l=clean["layers"][i];target=mapping.get(l.get("slot"))
        if target and l["attachment"]==target[0] and l["motion"]["mode"]=="rigid":out[index]=target[1]
    return out
