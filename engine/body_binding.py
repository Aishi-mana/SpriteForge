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

def joint_underlay(original,profile,matrices,shift,parts,tagged=False):
    """Small source-textured patches at articulated, actually covered joints.

    Draw behind reconstructed cutouts; do not invent colors or bridge empty
    source regions. Only joints with two present neighboring cutouts qualify.
    """
    from . import custom_skeleton
    _,segments=custom_skeleton.transforms(profile,original.size)
    by={b["id"]:b for b in profile["bones"]}
    for name in body_parts.PARTS:
        if name not in parts or name not in by:continue
        b=by[name]
        parent=b["parent"]
        chain=[name]
        # Shoulder/hip connector bones have no independent cutout.
        while parent is not None and parent not in parts:
            chain.append(parent)
            parent=by[parent]["parent"]
        if parent is None:continue
        # Each connector rotates about its own pivot; patch each active hinge.
        for hinge in chain:
            if not by[hinge]["angle"]:continue
            yield from _hinge_patch(original,profile,matrices,shift,parts,segments,by,name,parent,hinge,tagged)


def _hinge_patch(original,profile,matrices,shift,parts,segments,by,name,parent,hinge,tagged):
    from . import rig
    w,h=original.size
    src=np.asarray(original)
    b=by[hinge]
    pivot=segments[hinge][0]
    radius=max(1.,min(8.,min(w,h)*.025))
    x,y=pivot
    x0=max(0,int(np.floor(x-radius)));x1=min(w,int(np.ceil(x+radius)))
    y0=max(0,int(np.floor(y-radius)));y1=min(h,int(np.ceil(y+radius)))
    if x0>=x1 or y0>=y1:return
    yy,xx=np.mgrid[y0:y1,x0:x1]
    circle=(xx+.5-x)**2+(yy+.5-y)**2<=radius**2
    a=np.asarray(parts[parent].getchannel("A"))[y0:y1,x0:x1]
    c=np.asarray(parts[name].getchannel("A"))[y0:y1,x0:x1]
    if not np.any(circle & (a>0)) or not np.any(circle & (c>0)):return
    patch=src[y0:y1,x0:x1].copy()
    patch[~(circle & ((a>0)|(c>0)))]=0
    # Half-angle transform around the same rest pivot as the child.
    from . import rig
    M=matrices[b["parent"]]@rig._rot(x,y,b["angle"]*.5)
    offset=np.array([[1.,0,x0],[0,1.,y0],[0,0,1.]])
    result=Image.fromarray(patch).transform(
        (w+int(2*shift[0,2]),h+int(2*shift[1,2])),
        Image.Transform.AFFINE,tuple(np.linalg.inv(shift@M@offset)[:2].flatten()),
        resample=Image.Resampling.NEAREST if profile["pixel"] else Image.Resampling.BICUBIC)
    yield (name,parent,result) if tagged else result


def deform(original,profile,matrices,shift,padding,parts,underlays=None):
    w,h=original.size;size=(w+2*padding,h+2*padding)
    out=Image.new("RGBA",size)
    resample=Image.Resampling.NEAREST if profile["pixel"] else Image.Resampling.BICUBIC
    for patch in (joint_underlay(original,profile,matrices,shift,parts) if underlays is None else underlays):
        out.alpha_composite(patch)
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
