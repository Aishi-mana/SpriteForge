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
            ys,xs=np.where(mask)
            result[role]={"sprite":modular.png_uri(Image.fromarray(cut,"RGBA")),"pixels":int(mask.sum()),"region":[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)]}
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

def suggest(recipe):
    """Estimate face bounds from fitted head/neck joints; explicitly not a detector."""
    _,body,key,joints,valid,_=modular_rig.prepare(recipe)
    w,h=body.size
    hx,hy=joints["head"];nx,ny=joints["neck"]
    length=max(4.,float(np.hypot(hx-nx,hy-ny)))
    cx=hx;cy=(hy+ny)/2
    def rect(x,y,rx,ry):
        x0=max(0,min(w-1,int(x-rx)));y0=max(0,min(h-1,int(y-ry)))
        x1=max(x0+1,min(w,int(np.ceil(x+rx))));y1=max(y0+1,min(h,int(np.ceil(y+ry))))
        return [x0,y0,x1-x0,y1-y0]
    regions={"clean_face":rect(cx,cy,length*.85,length*.65),"eyebrows":rect(cx,hy+length*.15,length*.75,length*.16),"eyes":rect(cx,hy+length*.35,length*.75,length*.2),"mouth":rect(cx,hy+length*.7,length*.45,length*.18),"details":rect(cx,cy,length*.85,length*.65)}
    return {"body":modular.png_uri(body),"body_key":key,"regions":regions,"source":"saved joints" if valid else "estimated joints"}

def reference(recipe,role):
    """Use approved clean-face overlays as expression context, never modify body."""
    clean,body,key,_,_,_=modular_rig.prepare(recipe)
    if role=="clean_face":return body
    clean,images=modular.validate(recipe)
    result=body.copy()
    for l,im in zip(clean["layers"],images):
        if l.get("face",{}).get("role")=="clean_face" and l["visible"] and l["opacity"]:
            patch=modular.composite({**clean,"layers":[l]},[im])
            result=Image.alpha_composite(result,patch)
    return result
