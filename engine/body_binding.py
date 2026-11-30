"""Geometry-derived connected cutout rig for unchanged procedural body templates."""
import math
import numpy as np
from PIL import Image
from . import body_base, body_parts, modular

def geometry(value):
    p=body_base.validate_saved(value)
    if p is None:raise ValueError("Choose a body template")
    guide=body_base.describe(p);w,h=guide["size"];j=guide["joints"]
    def normal(pt):return [pt[0]/w,pt[1]/h]
    def mid(a,b):return [(x+y)/2 for x,y in zip(a,b)]
    bones=[]
    def add(id,parent,tail):
        bones.append(dict(id=id,name=id.replace("_"," ").title(),parent=parent,tail=normal(tail),angle=0))
    pelvis=j["pelvis"]
    root=[pelvis[0],min(h-1,pelvis[1]+h*.025)]
    add("pelvis",None,pelvis)
    add("torso","pelvis",mid(j["l_shoulder"],j["r_shoulder"]))
    add("neck","torso",j["neck"]);add("head","neck",j["head"])
    for s in ("l","r"):
        def joint(n):return j[s+"_"+n]
        def tip(a,b,length):
            dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy)
            return [min(w-1,max(0,b[0]+dx/d*length)),min(h-1,max(0,b[1]+dy/d*length))]
        add(s+"_shoulder","torso",joint("shoulder"))
        add(s+"_arm_u",s+"_shoulder",joint("elbow"))
        add(s+"_arm_l",s+"_arm_u",joint("wrist"))
        add(s+"_hand",s+"_arm_l",tip(joint("elbow"),joint("wrist"),h*.018))
        add(s+"_hip","pelvis",joint("hip"))
        add(s+"_leg_u",s+"_hip",joint("knee"))
        add(s+"_leg_l",s+"_leg_u",joint("ankle"))
        add(s+"_foot",s+"_leg_l",[joint("ankle")[0],min(h-1,joint("ankle")[1]+h*.016)])
    return dict(version=1,root_head=normal(root),pixel=p["pixel"],bones=bones,body_template=p)

def validate_geometry(profile,template):
    expected=geometry(template)
    def signature(p):
        return (p["root_head"],{b["id"]:(b["parent"],b["tail"]) for b in p["bones"]})
    if signature(profile)!=signature(expected):
        raise ValueError("Template cutout joints and hierarchy are locked; use a regular skeleton for manual geometry edits")
    if profile.get("skin",{}).get("mode")=="weighted":
        raise ValueError("Template cutout binding uses rigid reconstructed parts, not nearest-pixel mesh weights")
    return expected["body_template"]

def prepare(image,template):
    uri=image if isinstance(image,str) else modular.png_uri(image)
    _,parts,_=body_parts.separate(template,uri)
    return {name:parts[name]["reconstructed"] for name in body_parts.PARTS}

def bind(image,template):
    from . import custom_skeleton
    profile=custom_skeleton.validate(geometry(template))
    prepare(image,profile["body_template"])
    return {"profile":profile,"bindings":[{"part":name,"bone":name} for name in body_parts.PARTS],
            "size":body_base.describe(profile["body_template"])["size"]}

def deform(original,profile,matrices,shift,padding,parts):
    w,h=original.size;size=(w+2*padding,h+2*padding)
    out=Image.new("RGBA",size)
    resample=Image.Resampling.NEAREST if profile["pixel"] else Image.Resampling.BICUBIC
    for name in body_parts.PARTS:
        im=parts.get(name)
        if im is None:continue  # artwork cutouts combine hands/feet with forearms/shins
        box=im.getchannel("A").getbbox()
        if not box:continue
        x,y=box[:2]
        offset=np.array([[1.,0,x],[0,1.,y],[0,0,1.]])
        inv=np.linalg.inv(shift@matrices[name]@offset)
        surface=im.crop(box).transform(size,Image.Transform.AFFINE,tuple(inv[:2].flatten()),resample=resample)
        out.alpha_composite(surface)
    return out
