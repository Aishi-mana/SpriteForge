"""Registered outfit staging and joint-guided geometric garment partition."""
import hashlib
import numpy as np
from PIL import Image
from . import modular, modular_assets, modular_rig, rig

ARMS=("l_arm_u","l_arm_l","r_arm_u","r_arm_l")
LEGS=("l_leg_u","l_leg_l","r_leg_u","r_leg_l")
LABELS={"torso":"Upper garment","lower":"Continuous lower garment",
        "l_arm_u":"Left upper sleeve","l_arm_l":"Left lower sleeve",
        "r_arm_u":"Right upper sleeve","r_arm_l":"Right lower sleeve",
        "l_leg_u":"Left thigh garment","l_leg_l":"Left shin garment",
        "r_leg_u":"Right thigh garment","r_leg_l":"Right shin garment"}

def roles(mode):
    if mode not in ("continuous","pants"):raise ValueError("Choose continuous or split-leg lower garment")
    return ("torso",*ARMS,*(LEGS if mode=="pants" else ("lower",)))

def preflight(recipe,mode):
    names=roles(mode)
    clean,images=modular.validate(recipe)
    active=[l for l in clean["layers"] if l["category"]=="body" and l["visible"] and l["opacity"]>0]
    if len(active)!=1:raise ValueError("Show exactly one active body base")
    if len(clean["layers"])+len(names)>modular.MAX_LAYERS:
        raise ValueError(f"Reserve {len(names)} free layer slots for this outfit layout")
    w,h=clean["width"],clean["height"]
    if sum(im.width*im.height for im in images)+len(names)*w*h>modular.MAX_SOURCE_PIXELS:
        raise ValueError("Not enough source pixel budget for the registered garment sections")
    body=modular.composite({**clean,"layers":[{**l,"visible":l["visible"] and l["category"]=="body"} for l in clean["layers"]]},images)
    marks=modular_assets.body_landmarks(body)
    key=hashlib.sha256(f"{w}x{h}:".encode()+body.tobytes()).hexdigest()
    saved=clean.get("rig")
    verified=saved is not None and saved["body_key"]==key
    joints=saved["joints"] if verified else rig.autoplace(body)
    if any(not (0<=x<=w and 0<=y<=h) for x,y in joints.values()):
        raise ValueError("Joint outside garment canvas")
    return clean,joints,marks,"saved_rig" if verified else "estimated_joints"

def plan(recipe,mode="continuous"):
    clean,joints,marks,method=preflight(recipe,mode)
    return {"size":[clean["width"],clean["height"]],"roles":list(roles(mode)),
            "joints":joints,"body":marks["body"],"joint_source":method,"review_required":True}

def split(outfit,joints,body_box,mode="continuous",waist_shift=0,sleeve_bias=100):
    names=roles(mode)
    shift=modular.integer(waist_shift,-15,15,"waist offset")
    bias=modular.integer(sleeve_bias,60,140,"sleeve assignment width")/100
    w,h=outfit.size
    waist=float(np.clip(joints["pelvis"][1]+(body_box[3]-body_box[1])*shift/100,0,h))
    yy,xx=np.ogrid[:h,:w];x=xx.astype(np.float32)+.5;y=yy.astype(np.float32)+.5
    def dist(a,b,weight):
        ax,ay=joints[a];bx,by=joints[b];dx,dy=bx-ax,by-ay
        t=np.clip(((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1e-6),0,1)
        return ((x-ax-t*dx)**2+(y-ay-t*dy)**2)/(weight*weight)
    best=dist("neck","pelvis",2.4)
    labels=np.zeros((h,w),np.int16)
    for n in ARMS:
        _,a,b,_,_,_=rig.BONES[rig.BONE_IDX[n]]
        d=dist(a,b,bias)
        # A sleeve must be near its own joint segment, not simply the
        # closest arm in a distant skirt hem or trouser leg.
        limit=(body_box[3]-body_box[1])*.14
        take=(d<best)&(d<=limit*limit);labels[take]=names.index(n);best[take]=d[take]
    # Arms can extend below the waist; compare with leg guides before assigning.
    leg_distance=np.full((h,w),np.inf,np.float32)
    for n in LEGS:
        _,a,b,_,_,weight=rig.BONES[rig.BONE_IDX[n]]
        leg_distance=np.minimum(leg_distance,dist(a,b,weight))
    lower=(y>=waist)&((labels==0)|(leg_distance<best))
    if mode=="continuous":
        labels[lower]=names.index("lower")
    else:
        best=np.full((h,w),np.inf,np.float32)
        for n in LEGS:
            _,a,b,_,_,weight=rig.BONES[rig.BONE_IDX[n]]
            d=dist(a,b,weight);take=lower&(d<best)
            labels[take]=names.index(n);best[take]=d[take]
    original=np.asarray(outfit.convert("RGBA"))
    out={}
    for i,name in enumerate(names):
        # Zero transparent RGB outside each assignment to keep PNGs small.
        a=np.zeros_like(original);take=labels==i;a[take]=original[take]
        out[name]=Image.fromarray(a)
    return out,round(waist,2)

def stage(recipe,source,mode="continuous",waist_shift=0,sleeve_bias=100,replace=True,name="Outfit"):
    if not isinstance(replace,bool) or not isinstance(name,str) or not name.strip() or len(name)>60:
        raise ValueError("Invalid outfit settings")
    clean,joints,marks,method=preflight(recipe,mode)
    size=(clean["width"],clean["height"])
    if not isinstance(source,dict) or source.get("category")!="outfit":
        raise ValueError("Choose a registered outfit candidate")
    im=modular.decode(source.get("image"))
    if im.size!=size or source.get("x",0)!=0 or source.get("y",0)!=0 or source.get("scale",100)!=100 or source.get("flip",False) or source.get("opacity",100)!=100 or not im.getchannel("A").getbbox():
        raise ValueError("Outfit must be a nonempty untransformed full-canvas registered layer")
    parts,waist=split(im,joints,marks["body"],mode,waist_shift,sleeve_bias)
    rows=[];empty=[]
    for role,part in parts.items():
        if not part.getchannel("A").getbbox():
            empty.append(role);continue
        rows.append(dict(name=(name.strip()+" · "+LABELS[role])[:80],category="outfit",image=modular.png_uri(part),
                         attachment="torso" if role=="lower" else role,slot="clothing",
                         x=0,y=0,scale=100,opacity=100,visible=True,flip=False,
                         occlusion={"depth":"front","bones":[]}))
    existing=[dict(l) for l in clean["layers"]]
    if replace:
        for l in existing:
            if l["category"]=="outfit":l["visible"]=False
    index=next((i for i,l in enumerate(existing) if modular.CATEGORIES.index(l["category"])>modular.CATEGORIES.index("outfit")),len(existing))
    existing[index:index]=rows
    result,images=modular.validate({**clean,"layers":existing})
    return {"layers":rows,"recipe":result,"preview":modular.png_uri(modular.composite(result,images)),
            "info":{"size":list(size),"waist":waist,"joints":joints,"joint_source":method,"empty":empty,
                    "roles":[r for r in roles(mode) if r not in empty],"method":"joint-guided geometric partition","review_required":True}}
