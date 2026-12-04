"""Advisory image-quality heuristics, not learned anatomy or aesthetic inference."""
import numpy as np
from scipy import ndimage as ndi
from . import modular

def inspect(image,kind="sprite",reference=None):
    if kind not in ("sprite","body","artwork","layer"):raise ValueError("Unknown quality context")
    im=modular.decode(image)
    a=np.asarray(im)
    alpha=a[...,3]; mask=alpha>=128
    count=int(mask.sum()); total=mask.size
    issues=[]
    def flag(code,message,penalty):
        issues.append({"code":code,"message":message,"penalty":penalty})
    if not count:flag("empty","No substantially opaque pixels.",100)
    transparent=int(np.count_nonzero(alpha==0))
    partial=int(np.count_nonzero((alpha>0)&(alpha<255)))
    if count and kind!="artwork":
        if not transparent:flag("no_clear_background","No fully transparent pixels; check background removal if a cutout is intended.",20)
        if mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any():flag("edge_contact","Artwork touches the canvas edge; check for clipping.",10)
        if count/total<.005:flag("tiny_subject","Opaque area is very small relative to canvas.",15)
    labels,n=ndi.label(mask,structure=np.ones((3,3),dtype=int))
    sizes=np.bincount(labels.ravel())[1:]
    significant=int(np.count_nonzero(sizes>=max(4,count*.01)))
    stray=int(sizes[sizes<max(4,count*.005)].sum())
    if count and kind in ("sprite","body") and significant>1:flag("detached_regions","Multiple substantial disconnected regions; inspect detached anatomy or intentional accessories.",min(20,5*(significant-1)))
    if count and kind!="artwork" and stray>max(8,count*.01):flag("stray_pixels","Small disconnected regions may be stray pixels.",10)
    if count and kind!="artwork" and partial/total>.25:flag("soft_alpha","Large partially transparent area; inspect alpha cleanup if crisp edges are intended.",8)
    bounds=im.getbbox()
    metrics={"size":list(im.size),"opaque_fraction":round(count/total,4),"transparent_fraction":round(transparent/total,4),"partial_alpha_fraction":round(partial/total,4),"significant_components":significant,"stray_pixels":stray,"bounds":list(bounds) if bounds else None}
    if reference is not None:
        ref=np.asarray(modular.decode(reference))
        rm=ref[...,3]>=128
        if count and rm.any():
            # Compare robust channel statistics, not identity or semantic similarity.
            delta=float(np.mean(np.abs(np.median(a[mask,:3],axis=0)-np.median(ref[rm,:3],axis=0)))/255)
            metrics["reference_color_shift"]=round(delta,4)
            if delta>.24:flag("reference_color_shift","Median visible colors differ substantially from the reference; inspect intended style or palette changes.",12)
    score=max(0,100-sum(i["penalty"] for i in issues))
    return {"score":score,"issues":issues,"metrics":metrics,"method":"heuristic alpha, connected-component and optional color checks","limitations":"Does not recognize fingers, faces, limb counts, artistic merit or character identity. Warnings may be intentional."}

def anatomy(recipe):
    from . import anatomical_cutouts as A
    binding=(recipe.get("rig") or {}).get("fine_binding") or {}
    _,_,manifest=A.extract(recipe,binding.get("strokes"))
    missing=manifest["missing"]
    rows=[{"id":p["id"],"pixels":p["pixels"]} for p in manifest["parts"]]
    return {"score":round(100*(len(rows)-len(missing))/max(1,len(rows))),"missing":missing,"parts":rows,"method":"registered visible anatomical coverage; not semantic defect detection"}
