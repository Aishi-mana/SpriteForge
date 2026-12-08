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
    return {"frames":rows,"transition_distances":[round(x,4) for x in steps],"loop_score":score,"loop_distance":seam,"warnings":warnings,"limitations":"Advisory pixel and centroid metrics; intended motion, camera movement and effects can trigger warnings. No semantic motion recognition."}

def refine(images,index,region,strength=.5,loop=False):
    a=frames(images);n=len(a)
    if type(index) is not int or not 0<=index<n:raise ValueError("Invalid frame index")
    if n<3 or (not loop and index in (0,n-1)):raise ValueError("Select a frame with two neighbors")
    if not isinstance(region,list) or len(region)!=4 or any(type(v) is not int for v in region):raise ValueError("Select integer x, y, width, height")
    x,y,w,h=region;H,W=a[index].shape[:2]
    if x<0 or y<0 or w<1 or h<1 or x+w>W or y+h>H:raise ValueError("Region outside canvas")
    if isinstance(strength,bool) or not isinstance(strength,(int,float)) or not 0<=strength<=1:raise ValueError("Strength must be 0–1")
    p,c,q=a[(index-1)%n],a[index],a[(index+1)%n]
    # Only stable opaque neighboring pixels; never blend silhouettes or dissimilar moving edges.
    mask=np.zeros((H,W),bool);mask[y:y+h,x:x+w]=True
    mask&=(p[...,3]==255)&(c[...,3]==255)&(q[...,3]==255)
    mask&=np.max(np.abs(p[...,:3].astype(int)-q[...,:3].astype(int)),axis=2)<=24
    out=c.copy()
    target=(p[mask,:3].astype(float)+q[mask,:3])/2
    delta=np.clip(target-c[mask,:3],-48,48)
    out[mask,:3]=np.rint(c[mask,:3]+strength*delta).clip(0,255).astype("uint8")
    return {"image":modular.png_uri(Image.fromarray(out,"RGBA")),"changed_pixels":int(np.any(out!=c,axis=2).sum())}
