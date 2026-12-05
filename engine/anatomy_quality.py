"""Model-assisted review of semantic regions, not a diagnosis of anatomical correctness."""
import numpy as np
from scipy import ndimage as ndi
from . import modular

GROUPS={
 "head":("head","face"),"torso":("torso","body"),
 "left arm":("left arm","l arm","l arm u","l arm l","left upper arm","left forearm"),
 "right arm":("right arm","r arm","r arm u","r arm l","right upper arm","right forearm"),
 "left leg":("left leg","l leg","l leg u","l leg l","left thigh","left shin"),
 "right leg":("right leg","r leg","r leg u","r leg l","right thigh","right shin"),
 "left hand":("left hand","l hand"),"right hand":("right hand","r hand"),
 "hands":("hand","hands"),"eyes":("eye","eyes","left eye","right eye","l eye","r eye"),
 "eyebrows":("eyebrow","eyebrows","left eyebrow","right eyebrow","l brow","r brow"),
 "mouth":("mouth","lip","lips","upper lip","lower lip","u lip","l lip"),
 "nose":("nose",)
}

def inspect(body,ids,scores,names,model,threshold=.65):
    ids=np.asarray(ids);scores=np.asarray(scores)
    if ids.shape!=(body.height,body.width) or scores.shape!=ids.shape or not np.isfinite(scores).all():raise ValueError("Invalid anatomy predictions")
    opaque=np.asarray(body.convert("RGBA"))[...,3]>=128
    names={int(k):str(v).lower().replace("_"," ").replace("-"," ").strip() for k,v in names.items()}
    regions=[];warnings=[];unsupported=[]
    def bounds(mask):
        y,x=np.where(mask)
        return [int(x.min()),int(y.min()),int(x.max()-x.min()+1),int(y.max()-y.min()+1)] if len(x) else None
    for group,aliases in GROUPS.items():
        classes=[k for k,v in names.items() if v in aliases]
        if not classes:unsupported.append(group);continue
        raw=np.isin(ids,classes)&opaque
        mask=raw&(scores>=threshold)
        region=bounds(mask)
        labels,n=ndi.label(mask,structure=np.ones((3,3),int))
        sizes=np.bincount(labels.ravel())[1:]
        significant=int(np.count_nonzero(sizes>=max(3,mask.sum()*.08)))
        entry={"part":group,"region":region,"pixels":int(mask.sum()),"components":significant,"confidence":round(float(scores[mask].mean()),3) if mask.any() else None}
        regions.append(entry)
        if not mask.any():
            warnings.append({"part":group,"kind":"not_detected","region":bounds(raw),"message":"No confident "+group+" detection; may be hidden, stylized or unsupported by this view."})
        elif group in ("head","left hand","right hand","mouth","nose") and significant>1:
            warnings.append({"part":group,"kind":"fragmented","region":region,"message":"Multiple disconnected "+group+" regions; inspect possible parsing or artwork defects."})
        elif group=="eyes" and significant>2:
            warnings.append({"part":group,"kind":"fragmented","region":region,"message":"More than two substantial eye regions; inspect facial artwork or parser error."})
    if not regions:raise ValueError("Selected model has no supported anatomical classes")
    return {"model":model,"size":list(body.size),"image":modular.png_uri(body),"regions":regions,"warnings":warnings,"unsupported":unsupported,"threshold":threshold,"method":"local semantic parsing and region heuristics","limitations":"Not a finger counter or learned malformation classifier. Missing detections may be occlusion, pose, stylization or model error. Unsupported classes are not assessed."}
