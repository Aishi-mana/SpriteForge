"""Registered hairstyle staging: two generated passes, geometric front partition."""
import numpy as np
from PIL import Image
from . import modular, modular_assets

ROLES=("rear","bangs","left_lock","right_lock")

def preflight(recipe):
    clean,images=modular.validate(recipe)
    active=[l for l in clean["layers"] if l["category"]=="body" and l["visible"] and l["opacity"]>0]
    if len(active)!=1:raise ValueError("Show exactly one active body base")
    if len(clean["layers"])+4>modular.MAX_LAYERS:raise ValueError("Reserve four free layer slots for a hairstyle")
    w,h=clean["width"],clean["height"]
    if sum(im.width*im.height for im in images)+4*w*h>modular.MAX_SOURCE_PIXELS:
        raise ValueError("Not enough source pixel budget for four registered hair layers")
    body=modular.composite({**clean,"layers":[{**l,"visible":l["visible"] and l["category"]=="body"} for l in clean["layers"]]},images)
    marks=modular_assets.body_landmarks(body)
    return clean,images,marks

def plan(recipe):
    clean,_,marks=preflight(recipe)
    return {"size":[clean["width"],clean["height"]],"head":marks["head"],"roles":list(ROLES),
            "method":"two AI passes; geometric partition of front hair; review required"}

def _source(layer,category,size):
    if not isinstance(layer,dict) or layer.get("category")!=category:
        raise ValueError("Invalid registered hair source")
    im=modular.decode(layer.get("image"))
    if im.size!=size or layer.get("x",0)!=0 or layer.get("y",0)!=0 or layer.get("scale",100)!=100 or layer.get("flip",False) or layer.get("opacity",100)!=100:
        raise ValueError("Hair passes must be untransformed full-canvas registered layers")
    if not im.getchannel("A").getbbox():raise ValueError("Hair source is transparent")
    return im

def split_front(front,head,side_width=25):
    side_width=modular.integer(side_width,10,45,"side section percentage")
    x,_,r,_=head
    if r<=x:raise ValueError("Invalid head registration")
    # Side labels refer to canvas sides, not anatomical left/right.
    left=x+(r-x)*side_width/100
    right=r-(r-x)*side_width/100
    cols=np.arange(front.width)+.5
    original=np.asarray(front)
    out={}
    for name,mask in (("left_lock",cols<left),("bangs",(cols>=left)&(cols<right)),("right_lock",cols>=right)):
        a=original.copy()
        a[:,~mask,3]=0
        out[name]=Image.fromarray(a)
    return out,[round(left,2),round(right,2)]

def stage(recipe,rear,front,side_width=25,replace=True,name="Hairstyle"):
    if not isinstance(replace,bool) or not isinstance(name,str) or not name.strip() or len(name)>60:
        raise ValueError("Invalid hairstyle settings")
    clean,_,marks=preflight(recipe)
    size=(clean["width"],clean["height"])
    back=_source(rear,"hair_back",size);fore=_source(front,"hair_front",size)
    parts,cuts=split_front(fore,marks["head"],side_width)
    parts["rear"]=back
    rows=[];empty=[]
    labels={"rear":"Back hair","bangs":"Bangs / center","left_lock":"Canvas left lock","right_lock":"Canvas right lock"}
    for role in ROLES:
        im=parts[role]
        if not im.getchannel("A").getbbox():
            empty.append(role);continue
        rows.append(dict(name=(name.strip()+" · "+labels[role])[:80],category="hair_back" if role=="rear" else "hair_front",
                         image=modular.png_uri(im),attachment="head",slot="hair",occlusion={"depth":"behind" if role=="rear" else "front","bones":[]},
                         x=0,y=0,scale=100,opacity=100,visible=True,flip=False))
    # Keep originals as hidden alternatives; no mutation, no category deletion.
    existing=[dict(l) for l in clean["layers"]]
    if replace:
        for l in existing:
            if l["category"] in ("hair_back","hair_front"):l["visible"]=False
    for row in rows:
        index=next((i for i,l in enumerate(existing) if modular.CATEGORIES.index(l["category"])>modular.CATEGORIES.index(row["category"])),len(existing))
        existing.insert(index,row)
    result,images=modular.validate({**clean,"layers":existing})
    return {"layers":rows,"recipe":result,"preview":modular.png_uri(modular.composite(result,images)),
            "info":{"size":list(size),"head":marks["head"],"cuts":cuts,"empty":empty,"roles":[r for r in ROLES if r not in empty],
                    "method":"geometric front partition, not semantic segmentation","review_required":True}}
