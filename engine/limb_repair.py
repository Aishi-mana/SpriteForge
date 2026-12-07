"""Localized repair of bound surfaces; original artwork and rig stay intact."""
import numpy as np
from PIL import Image
from . import anatomical_cutouts as A, modular_rig, modular

def prepare(recipe,part,mode="joint",radius=8,region=None):
    clean,_,_,_,valid,_=modular_rig.prepare(recipe)
    binding=(clean.get("rig") or {}).get("fine_binding")
    if not valid or not binding or binding["signature"]!=A.binding_signature(clean["rig"]):
        raise ValueError("Approve current anatomical binding first")
    if part not in A.PARTS:raise ValueError("Unknown anatomical part")
    surfaces,manifest=A.bound_surfaces(clean,binding)
    source=next(s[3] for s in surfaces if s[0]==part)
    radius=modular.integer(radius,1,64,"repair radius")
    y,x=np.ogrid[:source.height,:source.width]
    mask=np.zeros((source.height,source.width),bool)
    if mode=="joint":
        for joint in A.JOINTS[part]:
            cx,cy=manifest["joints"][joint]
            mask|=(x+.5-cx)**2+(y+.5-cy)**2<=radius**2
    elif mode=="region":
        if not isinstance(region,list) or len(region)!=4:raise ValueError("Select a repair rectangle")
        rx=modular.integer(region[0],0,source.width-1,"x")
        ry=modular.integer(region[1],0,source.height-1,"y")
        rw=modular.integer(region[2],1,source.width-rx,"width")
        rh=modular.integer(region[3],1,source.height-ry,"height")
        mask[ry:ry+rh,rx:rx+rw]=True
    else:raise ValueError("Unknown repair mode")
    visible=np.asarray(source)[...,3]>0
    mask &= visible
    if not mask.any():raise ValueError("No visible pixels in selected repair region")
    if mask.sum()>.65*visible.sum():raise ValueError("Repair exceeds 65% of selected part; reduce radius or rectangle")
    return source,mask,clean

def preserve(source,candidate,mask):
    a=np.asarray(source.convert("RGBA"));b=np.asarray(candidate.convert("RGBA"))
    if a.shape!=b.shape or mask.shape!=a.shape[:2]:raise ValueError("Repair canvas mismatch")
    out=a.copy()
    out[mask,:3]=b[mask,:3]
    return Image.fromarray(out,"RGBA")

def report(source,mask,candidate=None):
    result={"original":modular.png_uri(source),"mask":modular.png_uri(Image.fromarray(np.where(mask,255,0).astype(np.uint8),"L").convert("RGBA")),"masked_pixels":int(mask.sum())}
    # A red overlay is provided separately; grayscale mask remains available.
    overlay=np.asarray(source).copy()
    overlay[mask,:3]=[255,70,70]
    result["overlay"]=modular.png_uri(Image.fromarray(overlay,"RGBA"))
    if candidate is not None:
        result["sprite"]=modular.png_uri(candidate)
        result["changed_pixels"]=int(np.any(np.asarray(source)!=np.asarray(candidate),axis=2).sum())
    return result
