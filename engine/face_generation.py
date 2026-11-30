"""Non-destructive face parsing and masked expression candidates."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
from . import modular, modular_rig, custom_cleanup

ROLES=("eyebrows","eyes","mouth")
ALIASES={
    "eyebrows":"eyebrows","eyebrow":"eyebrows","left eyebrow":"eyebrows","right eyebrow":"eyebrows","l brow":"eyebrows","r brow":"eyebrows","l eyebrow":"eyebrows","r eyebrow":"eyebrows",
    "eyes":"eyes","eye":"eyes","left eye":"eyes","right eye":"eyes","l eye":"eyes","r eye":"eyes",
    "mouth":"mouth","upper lip":"mouth","lower lip":"mouth","u lip":"mouth","l lip":"mouth","lips":"mouth"
}

def cutouts(body,ids,scores,names,confidence=.65,padding=1):
    if isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0<=confidence<=1:raise ValueError("Invalid confidence")
    padding=modular.integer(padding,0,8,"mask padding")
    ids=np.asarray(ids);scores=np.asarray(scores)
    arr=np.asarray(body)
    if ids.shape!=arr.shape[:2] or scores.shape!=ids.shape or not np.isfinite(scores).all():raise ValueError("Invalid face predictions")
    result={}
    for role in ROLES:
        mask=np.zeros(ids.shape,bool)
        for k,name in names.items():
            if ALIASES.get(str(name).lower().replace("_"," ").replace("-"," ").strip())==role:
                mask|=(ids==int(k))&(scores>=confidence)
        mask &= arr[...,3]>0
        if padding and mask.any():mask=binary_dilation(mask,iterations=padding)&(arr[...,3]>0)
        if mask.any():
            cut=np.zeros_like(arr);cut[mask]=arr[mask]
            result[role]={"sprite":modular.png_uri(Image.fromarray(cut,"RGBA")),"pixels":int(mask.sum())}
    return result

def region_mask(body,region):
    if not isinstance(region,list) or len(region)!=4:raise ValueError("Select a facial rectangle")
    w,h=body.size
    x=modular.integer(region[0],0,w-1,"face x");y=modular.integer(region[1],0,h-1,"face y")
    rw=modular.integer(region[2],1,w-x,"face width");rh=modular.integer(region[3],1,h-y,"face height")
    mask=np.zeros((h,w),bool);mask[y:y+rh,x:x+rw]=True
    mask &= np.asarray(body)[...,3]>0
    if not mask.any() or mask.mean()>.35:raise ValueError("Choose a tight visible face region, at most 35% of canvas")
    return mask

def candidate(body,mask,pixel,inpaint_fn,*args,**kwargs):
    out,info=custom_cleanup.cleanup(body,mask,{"alpha_lock":True,"palette_lock":False},inpaint_fn,*args,pixel=pixel,**kwargs)
    arr=np.asarray(out).copy();arr[~mask]=0
    return Image.fromarray(arr,"RGBA"),info
