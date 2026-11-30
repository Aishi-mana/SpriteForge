"""Approved hidden-region pixels, never replacements of visible source pixels."""
import numpy as np
from PIL import Image
from . import modular, rig

def validate(value):
    if not isinstance(value,dict) or any(k not in rig.BONE_NAMES for k in value):raise ValueError("Invalid reconstructed bone parts")
    if any(not isinstance(v,str) for v in value.values()) or sum(map(len,value.values()))>12_000_000:raise ValueError("Reconstruction exceeds 12 MB budget")
    return {k:modular.png_uri(modular.decode(v)) for k,v in value.items()}

def patches(body,labels,profile):
    result={}
    for bone,uri in profile.get("reconstructed_parts",{}).items():
        im=modular.decode(uri)
        if im.size!=body.size:raise ValueError("Reconstructed part canvas mismatch")
        a=np.asarray(im).copy()
        # Only hidden pixels within the original silhouette; preserve rest-pose silhouette.
        allowed=(np.asarray(body)[...,3]>0)&(labels!=rig.BONE_IDX[bone])
        if np.any((a[...,3]>0)&~allowed):raise ValueError("Reconstructed patch overlaps its own visible pixels or extends outside original silhouette")
        if np.count_nonzero(a[...,3])>body.width*body.height*.25:raise ValueError("Reconstructed patch exceeds region budget")
        result[bone]=im
    return result

def accept(recipe,part,candidate):
    from . import modular_rig,artwork_parts
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    if not valid or part not in rig.BONE_NAMES:raise ValueError("Save fitted joints and select a bone part")
    labels=artwork_parts.animation_labels(body,joints,clean["rig"])
    original=artwork_parts.part_image(body,labels,part)
    im=modular.decode(candidate)
    if im.size!=body.size:raise ValueError("Candidate canvas mismatch")
    a=np.asarray(im).copy();old=np.asarray(original)
    visible=old[...,3]>0
    if not np.array_equal(a[visible],old[visible]):raise ValueError("Candidate visible pixels differ from reviewed binding; save matching masks first")
    a[visible]=0
    a[np.asarray(body)[...,3]==0]=0
    if not np.any(a[...,3]):raise ValueError("No hidden pixels inside original silhouette")
    profile=clean["rig"];profile["reconstructed_parts"]=validate({**profile.get("reconstructed_parts",{}),part:modular.png_uri(Image.fromarray(a,"RGBA"))})
    patches(body,labels,profile)
    return profile

def complete(body,labels,profile):
    from . import artwork_parts
    extra=patches(body,labels,profile)
    return {bone:Image.alpha_composite(extra.get(bone,Image.new("RGBA",body.size)),artwork_parts.part_image(body,labels,bone)) for bone in rig.BONE_NAMES}
