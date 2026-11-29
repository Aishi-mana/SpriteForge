"""Snapshot the active modular outfit onto the registered custom cutout skeleton.

The body is reconstructed from its procedural template; equipment is rendered
from separate registered surfaces. No live references to the editor's recipe.
"""
import numpy as np
from PIL import Image
from . import modular, body_base, body_binding, rig

def _body(clean,images):
    rows=clean["layers"]
    ids=[i for i,l in enumerate(rows) if l["category"]=="body" and l["visible"] and l["opacity"]]
    if len(ids)!=1:raise ValueError("Show exactly one active body")
    i=ids[0]
    return i,modular.composite({**clean,"layers":[rows[i]]},[images[i]])

def validate_snapshot(recipe,template):
    clean,images=modular.validate(recipe)
    if any(not l["visible"] or not l["opacity"] for l in clean["layers"]):
        raise ValueError("Custom modular snapshot must contain only active layers")
    i,body=_body(clean,images)
    expected=body_base.render(**template)
    if clean["pixel"]!=template["pixel"] or body.size!=expected.size or body.tobytes()!=expected.tobytes():
        raise ValueError("Active body must match the unchanged registered body template and canvas")
    for l in clean["layers"]:
        if l["category"]=="body":continue
        if l["motion"]["mode"]!="rigid" or l.get("occlusion",{}).get("bones"):
            raise ValueError("Custom modular timeline currently supports rigid equipment without body-bone masks; review layer motion settings")
    clean.pop("rig",None);clean.pop("outfit_presets",None)
    return clean

def bind(recipe,template,previous=None):
    from . import custom_skeleton as cs
    template=body_base.validate_saved(template)
    if template is None:raise ValueError("Generate or reopen an unchanged body template first")
    clean,_=modular.validate(recipe)
    snapshot=validate_snapshot({**clean,"layers":[l for l in clean["layers"] if l["visible"] and l["opacity"]]},template)
    profile=body_binding.geometry(template)
    preserved=False
    if previous is not None:
        old=cs.validate(previous)
        if old.get("body_template")!=template:
            raise ValueError("Existing timeline belongs to a different registered template")
        profile={**old}
        preserved=True
    profile["modular_recipe"]=snapshot
    profile=cs.validate(profile)
    source=modular.render(snapshot)
    return {"profile":profile,"source":modular.png_uri(source),"size":list(source.size),
            "equipment_count":len(snapshot["layers"])-1,"preserved_timeline":preserved}

def prepare(image,profile):
    clean,images=modular.validate(profile["modular_recipe"])
    idx,body=_body(clean,images)
    original=modular.composite(clean,images)
    if image.size!=original.size or image.tobytes()!=original.tobytes():
        raise ValueError("Custom modular source differs from the registered outfit snapshot; refresh from Modular")
    # Bound the preparation allocation before generating up to ten surfaces
    # per auto-assigned layer. A large HD outfit should fail clearly, not OOM.
    estimate=14+sum(len(rig.BONES) if l["attachment"]=="auto" else 1 for k,l in enumerate(clean["layers"]) if k!=idx)
    if body.width*body.height*estimate>32_000_000:
        raise ValueError("Custom modular attachment surfaces exceed memory budget; reduce canvas or auto-split layers")
    body_parts=body_binding.prepare(body,profile["body_template"])
    order=modular.layer_order(clean["layers"],[i for i in range(len(images)) if i!=idx],idx)
    behind=[];front=[]
    joints=body_base.describe(profile["body_template"])["joints"]
    for i in order:
        if i==idx:continue
        row=clean["layers"][i]
        placed=modular.composite({**clean,"layers":[row]},[images[i]])
        if not placed.getchannel("A").getbbox():continue
        surfaces=behind if order.index(i)<order.index(idx) else front
        attachment=row["attachment"]
        if attachment=="auto":
            # Existing standard modular bone labels; keep every alpha pixel in HD assignment.
            labels=rig.assign_parts(placed,joints,hd=True)
            arr=np.asarray(placed)
            for n,bone in enumerate(rig.BONE_NAMES):
                take=labels==n
                if take.any():
                    part=np.zeros_like(arr);part[take]=arr[take]
                    surfaces.append((bone,Image.fromarray(part)))
        else:surfaces.append(("pelvis" if attachment=="root" else attachment,placed))
    return {"body":body,"parts":body_parts,"behind":behind,"front":front}

def work_surfaces(binding):
    return len(binding["parts"])+len(binding["behind"])+len(binding["front"])

def deform(profile,matrices,shift,padding,binding):
    body=binding["body"];w,h=body.size;size=(w+2*padding,h+2*padding)
    out=Image.new("RGBA",size)
    resample=Image.Resampling.NEAREST if profile["pixel"] else Image.Resampling.BICUBIC
    def draw(rows):
        for bone,im in rows:
            box=im.getchannel("A").getbbox()
            if not box:continue
            x,y=box[:2];offset=np.array([[1.,0,x],[0,1.,y],[0,0,1.]])
            inv=np.linalg.inv(shift@matrices[bone]@offset)
            surface=im.crop(box).transform(size,Image.Transform.AFFINE,tuple(inv[:2].flatten()),resample=resample)
            out.alpha_composite(surface)
    draw(binding["behind"])
    out.alpha_composite(body_binding.deform(body,profile,matrices,shift,padding,binding["parts"]))
    draw(binding["front"])
    return out
