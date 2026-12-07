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
