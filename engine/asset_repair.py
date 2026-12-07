"""Conservative, opt-in repair. Never mutates source or approves a result."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from . import modular, alpha_cleanup, asset_quality

def repair(image,kind="sprite",background=False,stray=True,edge=True):
    if kind not in ("sprite","body","layer"):raise ValueError("Repair requires a cutout context")
    if any(type(v) is not bool for v in (background,stray,edge)):raise ValueError("Invalid repair options")
    source=modular.decode(image)
    current=source.copy()
    steps=[]
    before=asset_quality.inspect(image,kind)
    if background:
        a=np.asarray(current)
        border=np.concatenate((a[0],a[-1],a[:,0],a[:,-1]))
        opaque=border[border[:,3]>=250,:3]
        if len(opaque)>=len(border)*.8:
            colors,counts=np.unique(opaque//8,axis=0,return_counts=True)
            if counts.max()>=len(opaque)*.85:
                candidate,info=alpha_cleanup.clean(current,12,"magic",soft=False)
                old=np.asarray(current)[...,3]>0
                new=np.asarray(candidate)[...,3]>0
                if new.sum()>=max(8,old.sum()*.02) and new.sum()<old.sum():
                    current=candidate
                    steps.append({"kind":"background","removed":int(old.sum()-new.sum())})
    if stray:
        a=np.array(current)
        visible=a[...,3]>0
        labels,n=ndi.label(visible,structure=np.ones((3,3),int))
        sizes=np.bincount(labels.ravel())
        limit=min(4,max(1,int(visible.sum()*.001)))
        small=(sizes<=limit);small[0]=False
        remove=small[labels]
        if remove.any() and (visible&~remove).any():
            a[remove]=0
            current=Image.fromarray(a)
            steps.append({"kind":"stray","removed":int(remove.sum())})
    if edge:
        current,info=alpha_cleanup.refine(current,cutoff=12,hard_edges=True)
        if info["removed"]:steps.append({"kind":"edge","removed":info["removed"]})
    sprite=modular.png_uri(current)
    after=asset_quality.inspect(sprite,kind)
    changed=int(np.any(np.asarray(source)!=np.asarray(current),axis=2).sum())
    return {"sprite":sprite,"before":before,"after":after,"changed_pixels":changed,"steps":steps,"note":"Review all changes. Tiny intentional details or matching foreground colors may be removed."}
