"""Reference appearance checks for comparable artwork; not biometric identification."""
import numpy as np
from PIL import Image
from . import modular

def _features(uri):
    im=modular.decode(uri).convert("RGBA")
    a=np.asarray(im)
    mask=a[...,3]>=128
    if not mask.any():raise ValueError("Appearance comparison requires visible artwork")
    rgb=a[mask,:3].astype(float)
    # Quantized RGB distribution, independent of canvas translation and resolution.
    bins=(rgb.astype(int)//32)
    hist=np.bincount(bins[:,0]*64+bins[:,1]*8+bins[:,2],minlength=512).astype(float)
    hist/=hist.sum()
    dominant=np.argsort(hist)[-5:][::-1]
    palette=[[int(i//64*32+16),int(i//8%8*32+16),int(i%8*32+16)] for i in dominant if hist[i]>0]
    ys,xs=np.where(mask)
    crop=Image.fromarray((mask[ys.min():ys.max()+1,xs.min():xs.max()+1]*255).astype("uint8"))
    shape=np.asarray(crop.resize((32,32),Image.Resampling.BOX),dtype=float)/255
    return hist,palette,shape

def compare(image,reference,kind="character"):
    if kind not in ("character","face","hair","outfit","part"):raise ValueError("Unknown appearance category")
    a,ap,ash=_features(image)
    b,bp,bsh=_features(reference)
    # Hellinger affinity and normalized silhouette overlap are advisory signals.
    color=float(np.sqrt(a*b).sum())
    shape=float(np.minimum(ash,bsh).sum()/np.maximum(ash,bsh).sum())
    warnings=[]
    if color<.55:warnings.append("Visible color distribution differs; check palette and shading.")
    if shape<.65:warnings.append("Normalized silhouette differs; check pose, crop or intended design changes.")
    return {"kind":kind,"palette_similarity":round(100*color),"shape_similarity":round(100*shape),
            "palette":ap,"reference_palette":bp,"warnings":warnings,
            "limitations":"Compare matching views and matching regions only. Pose, lighting, expression and intentional outfit changes can alter scores. These are visual heuristics, not AI face recognition or proof of identity."}

def regions(image):
    """Approximate upper-body bands for upright full-body sprites, not semantic masks."""
    im=modular.decode(image).convert("RGBA")
    box=im.getchannel("A").point(lambda x:255 if x>=128 else 0).getbbox()
    if not box:raise ValueError("No visible artwork")
    x,y,r,b=box
    h=b-y; w=r-x
    result={}
    for name,(x0,y0,x1,y1) in {"hair":(.15,0,.85,.15),"face":(.25,.10,.75,.28),"outfit":(.05,.30,.95,.75)}.items():
        crop=im.crop((x+int(w*x0),y+int(h*y0),x+max(1,int(w*x1)),y+max(1,int(h*y1))))
        if crop.getchannel("A").point(lambda v:255 if v>=128 else 0).getbbox():
            result[name]=modular.png_uri(crop)
    return result

def compare_regions(image,reference):
    a,b=regions(image),regions(reference)
    return {k:compare(a[k],b[k],k) for k in a.keys() & b.keys()}

def correct_palette(image,reference,strength=.35):
    if isinstance(strength,bool) or not isinstance(strength,(int,float)) or not 0<=strength<=1:
        raise ValueError("Strength must be between zero and one")
    a=np.array(modular.decode(image).convert("RGBA"))
    b=np.asarray(modular.decode(reference).convert("RGBA"))
    am=a[...,3]>=128; bm=b[...,3]>=128
    if not am.any() or not bm.any():raise ValueError("No visible artwork")
    # Bounded global RGB offset; preserves shading differences, alpha and hidden RGB.
    delta=np.clip(np.median(b[bm,:3],axis=0)-np.median(a[am,:3],axis=0),-48,48)
    out=a.copy()
    out[am,:3]=np.rint(np.clip(a[am,:3].astype(float)+strength*delta,0,255)).astype(np.uint8)
    return modular.png_uri(Image.fromarray(out,"RGBA"))
