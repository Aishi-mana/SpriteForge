"""Bounded multibone linear blend skinning for the custom skeleton.
Auto weights use at most four nearby bones; manual strokes can add any valid bone.
"""
import numpy as np
from PIL import Image
from . import softmesh

MAX_STAMPS=256

def grid(size,resolution):
    w,h=size
    nx,ny=min(w,resolution),min(h,resolution)
    gy,gx=np.meshgrid(np.linspace(0,h,ny+1),np.linspace(0,w,nx+1),indexing="ij")
    return np.stack((gx,gy),axis=-1)

def build_weights(profile,size,segments):
    settings=profile["skin"]
    uv=grid(size,settings["resolution"])
    ids=[b["id"] for b in profile["bones"]]
    distances=[]
    for k in ids:
        a,b=segments[k];v=b-a
        t=np.clip(((uv-a)@v)/max(float(v@v),1e-9),0,1)
        distances.append(np.linalg.norm(uv-a-t[...,None]*v,axis=-1))
    d=np.stack(distances,axis=-1)
    radius=max(.5,settings["blend"]*max(size))
    # Subtract nearest distance before exponentiation to avoid underflow.
    base=np.exp(-((d-d.min(axis=-1,keepdims=True))/radius)**2)
    if len(ids)>4:
        nearest=np.argsort(d,axis=-1,kind="stable")[...,:4]
        keep=np.zeros_like(base,dtype=bool)
        np.put_along_axis(keep,nearest,True,axis=-1)
        base[~keep]=0
    if settings.get("automatic","distance")=="anatomy":
        # The nearest bone owns each mesh vertex. Only its direct parent
        # and children can share automatic influence; unrelated branches
        # cannot pull a crossing limb toward themselves.
        nearest=np.argmin(d,axis=-1)
        allowed=np.eye(len(ids),dtype=bool)
        for bone in profile["bones"]:
            parent=bone["parent"]
            if parent is not None:
                i,j=ids.index(bone["id"]),ids.index(parent)
                allowed[i,j]=allowed[j,i]=True
        base[~allowed[nearest]]=0
        # Avoid spreading weights far along long bones: influence is
        # localized around the shared endpoint, with smooth falloff.
        for i,bone in enumerate(profile["bones"]):
            parent=bone["parent"]
            if parent is None:continue
            j=ids.index(parent)
            pivot=segments[bone["id"]][0]
            distance=np.linalg.norm(uv-pivot,axis=-1)
            fade=np.clip(1-distance/(radius*2),0,1)
            fade=fade*fade*(3-2*fade)
            base[...,i]*=np.where(nearest==j,fade,1)
            base[...,j]*=np.where(nearest==i,fade,1)
    base/=base.sum(axis=-1,keepdims=True)
    weights=base.copy()
    w,h=size
    for stamp in settings["strokes"]:
        k=ids.index(stamp["bone"])
        if len(ids)==1:continue
        x,y,r,v,opacity=(stamp[n] for n in ("x","y","radius","value","strength"))
        distance=np.hypot(uv[...,0]-x*w,uv[...,1]-y*h)/max(r*max(size),.5)
        strength=np.clip(1-distance,0,1);strength=strength*strength*(3-2*strength)*opacity
        old=weights[...,k].copy()
        target=old+(v-old)*strength
        # Redistribute remaining influence in proportion to existing other weights.
        # If the selected bone had all influence, use the nearest other bone.
        other=weights.copy();other[...,k]=0
        total=other.sum(axis=-1,keepdims=True)
        fallback=base.copy();fallback[...,k]=0
        ftotal=fallback.sum(axis=-1,keepdims=True)
        # Auto weights may have underflowed to zero for other bones.
        mask=ftotal[...,0]<=1e-12
        if mask.any():
            dd=d.copy();dd[...,k]=np.inf
            idx=np.argmin(dd,axis=-1)
            fallback[mask]=np.eye(len(ids))[idx[mask]]
            ftotal=fallback.sum(axis=-1,keepdims=True)
        fallback/=np.maximum(ftotal,1e-12)
        share=np.where(total>1e-12,other/np.maximum(total,1e-12),fallback)
        weights=share*(1-target[...,None]);weights[...,k]=target
    weights/=np.maximum(weights.sum(axis=-1,keepdims=True),1e-12)
    return uv,weights,ids

def deform_vertices(profile,uv,weights,ids,matrices,segments):
    """Linear blend plus bounded connected-joint angular correction.

    Rotation about the shared pivot avoids the chord shrinkage of linear
    blending. Pair corrections fade with both influences, including at
    painted boundaries. Unrelated influences retain their linear behavior.
    """
    dst=np.zeros_like(uv)
    for i,k in enumerate(ids):
        M=matrices[k]
        dst+=(uv@M[:2,:2].T+M[:2,2])*weights[...,i,None]
    if profile["skin"].get("automatic","distance")!="anatomy":
        return dst
    baseline=dst.copy()
    index={k:i for i,k in enumerate(ids)}
    for bone in profile["bones"]:
        k,parent=bone["id"],bone["parent"]
        if parent is None or not bone["angle"]:continue
        a,b=weights[...,index[parent]],weights[...,index[k]]
        strength=4*a*b
        if not np.any(strength>0):continue
        t=np.divide(b,a+b,out=np.zeros_like(b),where=a+b>0)
        pivot=segments[k][0]
        P=matrices[parent]
        local=(uv-pivot)@P[:2,:2].T
        angle=np.deg2rad(bone["angle"])
        # Use the actual signed transform rather than assuming a screen
        # rotation convention. Both transforms share the rest pivot.
        relative=matrices[k][:2,:2]@P[:2,:2].T
        signed=np.arctan2(relative[1,0],relative[0,0])
        if abs(abs(angle)-np.pi)<1e-9:
            signed=np.copysign(np.pi,signed)
        c,s=np.cos(t*signed),np.sin(t*signed)
        arc=np.stack((c*local[...,0]-s*local[...,1],
                      s*local[...,0]+c*local[...,1]),axis=-1)
        chord=(1-t[...,None])*local+t[...,None]*(local@relative.T)
        dst+=strength[...,None]*(arc-chord)
    return softmesh.stabilize_correction(uv,baseline,dst) if uv.shape[0]>1 and uv.shape[1]>1 else dst

def deform(image,profile,matrices,segments,padding,binding=None):
    uv,weights,ids=binding if binding is not None else build_weights(profile,image.size,segments)
    dst=deform_vertices(profile,uv,weights,ids,matrices,segments)
    dst+=padding
    w,h=image.size
    return softmesh.rasterize(np.asarray(image),uv,dst,(w+2*padding,h+2*padding),not profile["pixel"])

def heatmap(profile,size,segments,bone):
    uv,weights,ids=build_weights(profile,size,segments)
    if bone not in ids:raise ValueError("Unknown weight bone")
    values=weights[...,ids.index(bone)]
    # Grid sample centers approximate the painted mesh; output bounded to source.
    im=Image.fromarray(np.rint(values*255).astype(np.uint8),"L")
    return im.resize(size,Image.Resampling.BILINEAR)
