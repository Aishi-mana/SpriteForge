"""Reviewable humanoid fitting; semantic regions are optional, never fabricated."""
import numpy as np
from scipy import ndimage as ndi
from . import rig,modular

def fit(body,prior,labels=None):
    alpha=np.asarray(body)[...,3]>=128
    if not alpha.any():raise ValueError("Empty body")
    h,w=alpha.shape
    ys,xs=np.where(alpha)
    height=int(ys.max()-ys.min()+1)
    radius=max(2,min(64,round(height*.10)))
    dist=ndi.distance_transform_edt(alpha)
    result={};report=[]
    for name,point in prior.items():
        x,y=map(float,point)
        x0=max(0,int(x)-radius);x1=min(w,int(x)+radius+1)
        y0=max(0,int(y)-radius);y1=min(h,int(y)+radius+1)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        allowed=alpha[y0:y1,x0:x1]
        connected=[i for i,b in enumerate(rig.BONES) if name in b[1:3]]
        semantic=False
        if labels is not None and connected:
            match=allowed & np.isin(labels[y0:y1,x0:x1],connected)
            if match.any():allowed=match;semantic=True
        score=dist[y0:y1,x0:x1]-.55*np.hypot(xx+.5-x,yy+.5-y)
        if allowed.any():
            iy,ix=np.unravel_index(np.argmax(np.where(allowed,score,-np.inf)),score.shape)
            pos=[float(x0+ix)+.5,float(y0+iy)+.5]
            shift=float(np.hypot(pos[0]-x,pos[1]-y))
            # Avoid large jumps and collapsed neighboring bones.
            if shift<=radius:
                result[name]=pos;report.append({"joint":name,"shift":round(shift,2),"source":"semantic region" if semantic else "silhouette"})
                continue
        result[name]=[x,y];report.append({"joint":name,"shift":0,"source":"unchanged; review"})
    for _,a,b,*_ in rig.BONES:
        if np.linalg.norm(np.asarray(result[a])-result[b])<1:
            result[a]=list(prior[a]);result[b]=list(prior[b])
            for row in report:
                if row["joint"] in (a,b):row.update(shift=0,source="unchanged; review")
    return result,report

def suggest(recipe):
    from . import modular_rig,artwork_parts
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    labels=artwork_parts.animation_labels(body,joints,clean["rig"]) if valid and clean["rig"].get("semantic_binding") else None
    fitted,report=fit(body,joints,labels)
    return {"body":modular.png_uri(body),"body_key":key,"joints":fitted,"report":report,"saved_rig":valid,"method":"semantic-assisted silhouette" if labels is not None else "silhouette refinement"}
