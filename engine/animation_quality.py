"""Advisory temporal measurements on registered RGBA frames."""
import numpy as np
from PIL import Image
from . import modular

def frames(images):
    if not isinstance(images,list) or not 2<=len(images)<=64:raise ValueError("Choose 2–64 frames")
    out=[np.array(modular.decode(u).convert("RGBA")) for u in images]
    if any(a.shape!=out[0].shape for a in out):raise ValueError("Frames must share a registered canvas")
    if sum(a.size for a in out)>64_000_000:raise ValueError("Animation exceeds inspection pixel budget")
    return out

def distance(a,b):
    # Premultiplied colors ignore invisible RGB; normalize to visible union.
    aa=a[...,3].astype(float)/255;ba=b[...,3].astype(float)/255
    union=(aa>0)|(ba>0)
    if not union.any():return 0.
    rgb=np.abs(a[union,:3]*aa[union,None]-b[union,:3]*ba[union,None]).mean()/255
    alpha=np.abs(aa[union]-ba[union]).mean()
    return float(.7*rgb+.3*alpha)

def center(a):
    y,x=np.where(a[...,3]>=128)
    return np.array([x.mean(),y.mean()]) if len(x) else None

def inspect(images,loop=True,subtle=False):
    a=frames(images);n=len(a)
    steps=[distance(x,y) for x,y in zip(a,a[1:])]
    baseline=float(np.median(steps))
    rows=[];warnings=[]
    for i in range(n):
        prev=a[(i-1)%n];nxt=a[(i+1)%n]
        flicker=None
        if n>=3 and (loop or 0<i<n-1):
            flicker=max(0.,min(distance(prev,a[i]),distance(a[i],nxt))-distance(prev,nxt))
        c=center(a[i]);base=center(a[0])
        drift=float(np.linalg.norm(c-base)) if c is not None and base is not None else None
        issues=[]
        if c is None:issues.append("Empty or mostly transparent frame")
        if flicker is not None and flicker>.045:issues.append("Possible transient flicker or abrupt intentional pose")
        if i and steps[i-1]>max(.08,baseline*2.5):issues.append("Abrupt frame transition")
        if subtle and drift is not None and drift>max(2.,min(a[i].shape[:2])*.025):issues.append("Possible excess movement for subtle motion")
        rows.append({"index":i,"flicker":None if flicker is None else round(flicker,4),"drift_pixels":None if drift is None else round(drift,2),"issues":issues})
    seam=distance(a[-1],a[0]) if loop else None
    if seam is not None and seam>max(.06,baseline*1.8):warnings.append("Loop boundary differs more than typical transitions")
    score=None if seam is None else round(100*(1-min(1.,max(0.,seam-baseline)*3)))
    regional=regional_report(a,loop,subtle)
    return {"regions":regional,"suggestions":suggestions(rows,regional,seam,baseline,loop),"frames":rows,"transition_distances":[round(x,4) for x in steps],"loop_score":score,"loop_distance":seam,"warnings":warnings,"limitations":"Advisory pixel and centroid metrics; intended motion, camera movement and effects can trigger warnings. No semantic motion recognition."}

def refine(images,index,region,strength=.5,loop=False,motion_aware=False):
    a=frames(images);n=len(a)
    if type(index) is not int or not 0<=index<n:raise ValueError("Invalid frame index")
    if n<3 or (not loop and index in (0,n-1)):raise ValueError("Select a frame with two neighbors")
    if not isinstance(region,list) or len(region)!=4 or any(type(v) is not int for v in region):raise ValueError("Select integer x, y, width, height")
    x,y,w,h=region;H,W=a[index].shape[:2]
    if x<0 or y<0 or w<1 or h<1 or x+w>W or y+h>H:raise ValueError("Region outside canvas")
    if isinstance(strength,bool) or not isinstance(strength,(int,float)) or not 0<=strength<=1:raise ValueError("Strength must be 0–1")
    p,c,q=a[(index-1)%n],a[index],a[(index+1)%n]
    if motion_aware:
        p,ps=align_neighbor(p,c)
        q,qs=align_neighbor(q,c)
    # Only stable opaque neighboring pixels; never blend silhouettes or dissimilar moving edges.
    mask=np.zeros((H,W),bool);mask[y:y+h,x:x+w]=True
    mask&=(p[...,3]==255)&(c[...,3]==255)&(q[...,3]==255)
    mask&=np.max(np.abs(p[...,:3].astype(int)-q[...,:3].astype(int)),axis=2)<=24
    out=c.copy()
    target=(p[mask,:3].astype(float)+q[mask,:3])/2
    delta=np.clip(target-c[mask,:3],-48,48)
    out[mask,:3]=np.rint(c[mask,:3]+strength*delta).clip(0,255).astype("uint8")
    return {"image":modular.png_uri(Image.fromarray(out,"RGBA")),"changed_pixels":int(np.any(out!=c,axis=2).sum()),"alignment": [ps,qs] if motion_aware else None}

def shift(a,dx,dy):
    h,w=a.shape[:2];out=np.zeros_like(a)
    if abs(dx)>=w or abs(dy)>=h:return out
    x0=max(0,dx);x1=min(w,w+dx);y0=max(0,dy);y1=min(h,h+dy)
    out[y0:y1,x0:x1]=a[y0-dy:y1-dy,x0-dx:x1-dx]
    return out

def align_neighbor(a,target):
    # Bounded whole-character translation estimated from opaque centroid.
    ca,cb=center(a),center(target)
    if ca is None or cb is None:return a,[0,0]
    dx,dy=np.rint(cb-ca).astype(int)
    if max(abs(dx),abs(dy))>8:return a,[0,0]
    moved=shift(a,dx,dy)
    # Require a better silhouette match before accepting alignment.
    def mismatch(x):return np.count_nonzero((x[...,3]>=128)!=(target[...,3]>=128))
    if mismatch(moved)>=mismatch(a):return a,[0,0]
    return moved,[int(dx),int(dy)]

def region_boxes(a):
    y,x=np.where(a[...,3]>=128)
    if not len(x):return {}
    l,t,r,b=int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
    w,h=r-l,b-t
    bands={"head":(.15,0,.85,.30),"eyes":(.25,.10,.75,.19),"mouth":(.30,.19,.70,.28),"torso":(.15,.30,.85,.65),"lower body":(0,.65,1,1)}
    result={}
    for k,(x0,y0,x1,y1) in bands.items():
        X,Y=l+int(w*x0),t+int(h*y0)
        R,B=max(X+1,l+int(w*x1)),max(Y+1,t+int(h*y1))
        result[k]=[X,Y,R-X,B-Y]
    return result

def regional_report(a,loop,subtle):
    boxes=region_boxes(a[0]);result=[]
    for i,c in enumerate(a):
        aligned,offset=align_neighbor(c,a[0])
        for name,(x,y,w,h) in boxes.items():
            base=a[0][y:y+h,x:x+w];crop=aligned[y:y+h,x:x+w]
            if not ((base[...,3]>=128).any() and (crop[...,3]>=128).any()):continue
            change=distance(base,crop)
            # Map reference rectangle back to the current frame coordinates.
            X,Y=x-offset[0],y-offset[1]
            H,W=c.shape[:2];R,B=min(W,X+w),min(H,Y+h);X,Y=max(0,X),max(0,Y)
            if R<=X or B<=Y:continue
            result.append({"index":i,"region":name,"rectangle":[X,Y,R-X,B-Y],"change":round(change,4),"warning":bool(subtle and change>(.07 if name in ("eyes","mouth") else .12))})
    return result

def suggestions(rows,regional,seam,baseline,loop):
    out=[]
    for row in rows:
        if row["flicker"] is not None and row["flicker"]>.045:
            out.append({"index":row["index"],"message":"Review transient flicker; preview motion-aware color correction on a selected rectangle."})
    for row in regional:
        if row["warning"]:
            out.append({"index":row["index"],"rectangle":row["rectangle"],"message":"Review possible excess "+row["region"]+" change in approximate region."})
    if loop and seam is not None and seam>max(.06,baseline*1.8):
        out.append({"index":len(rows)-1,"message":"Inspect loop boundary; preview a localized endpoint correction using wrapped neighbors."})
    return out[:64]

def semantic_report(images,root,model,device="cpu",subtle=False):
    from . import semantic_parts, appearance_quality as A
    arrays=frames(images)
    if len(arrays)>16:raise ValueError("Semantic review supports up to 16 frames at a time")
    ims=[Image.fromarray(a,"RGBA") for a in arrays]
    predictions=semantic_parts.predict_images(ims,root,model,device)
    masks=[A.semantic_masks(im,*p) for im,p in zip(ims,predictions)]
    rows=[]
    for i,(im,regions) in enumerate(zip(ims,masks)):
        for name in A.SEMANTIC_GROUPS:
            if name not in regions or name not in masks[0]:
                rows.append({"index":i,"region":name,"available":False})
                continue
            m,base=regions[name],masks[0][name]
            y,x=np.where(m);by,bx=np.where(base)
            c,bc=center(arrays[i]),center(arrays[0])
            delta=np.array([x.mean()-bx.mean(),y.mean()-by.mean()])
            if c is not None and bc is not None:delta-=c-bc
            drift=float(np.linalg.norm(delta))
            report=A.compare(A.masked_uri(im,m),A.masked_uri(ims[0],base),"part")
            ratio=float(m.sum()/base.sum())
            warning=bool(subtle and (drift>2 or ratio<.7 or ratio>1.4 or report["shape_similarity"]<65 or report["palette_similarity"]<55))
            rows.append({"index":i,"region":name,"available":True,"rectangle":[int(x.min()),int(y.min()),int(x.max()-x.min()+1),int(y.max()-y.min()+1)],"relative_drift":round(drift,2),"area_ratio":round(ratio,3),"palette_similarity":report["palette_similarity"],"shape_similarity":report["shape_similarity"],"warning":warning})
    return {"model":model,"regions":rows,"limitations":"Local parser detections relative to frame one; missing detections are unknown, not defects. Intentional expressions and poses can trigger warnings."}

def repair_comparison(images,index,region,loop=False,motion_aware=True):
    a=frames(images)
    def metrics(seq):
        p,c,q=seq[(index-1)%len(seq)],seq[index],seq[(index+1)%len(seq)]
        x,y,w,h=region
        raw=max(0.,min(distance(p,c),distance(c,q))-distance(p,q))
        if motion_aware:p,_=align_neighbor(p,c);q,_=align_neighbor(q,c)
        p,c,q=[v[y:y+h,x:x+w] for v in (p,c,q)]
        local=max(0.,min(distance(p,c),distance(c,q))-distance(p,q))
        return {"local_flicker":round(local,4),"global_flicker":round(raw,4),"loop_distance":round(distance(seq[-1],seq[0]),4) if loop else None}
    candidates=[]
    for strength in (.25,.5,.75):
        result=refine(images,index,region,strength,loop,motion_aware)
        seq=list(a);seq[index]=np.asarray(modular.decode(result["image"]))
        before=metrics(a);after=metrics(seq)
        candidates.append({**result,"strength":strength,"before":before,"after":after,"improved":after["local_flicker"]<before["local_flicker"] and after["global_flicker"]<=before["global_flicker"] and (not loop or after["loop_distance"]<=before["loop_distance"])})
    return {"candidates":candidates,"limitations":"Measured flicker reduction is not proof of better motion; review original and candidate before accepting."}
