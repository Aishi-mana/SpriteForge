"""Snapshot the active modular outfit onto the registered custom cutout skeleton.

The body is reconstructed from its procedural template; equipment is rendered
from separate registered surfaces. No live references to the editor's recipe.
"""
import numpy as np
from PIL import Image, ImageChops
from . import modular, body_base, body_binding, body_parts, rig, layer_motion, softmesh

def _body(clean,images):
    rows=clean["layers"]
    ids=[i for i,l in enumerate(rows) if l["category"]=="body" and l["visible"] and l["opacity"]]
    if len(ids)!=1:raise ValueError("Show exactly one active body")
    i=ids[0]
    return i,modular.composite({**clean,"layers":[rows[i]]},[images[i]])

def artwork_geometry(clean,body):
    """Connected humanoid topology from the fitted artwork joints."""
    from . import modular_rig
    _,_,key,j,valid,_=modular_rig.prepare(clean)
    if not valid:raise ValueError("Fit and save body joints before binding AI artwork")
    w,h=body.size
    def norm(p):return [max(0,min(1,p[0]/w)),max(0,min(1,p[1]/h))]
    def mid(a,b):return [(x+y)/2 for x,y in zip(j[a],j[b])]
    bones=[]
    def add(name,parent,p):
        tail=norm(p)
        head=root if parent is None else next(b["tail"] for b in bones if b["id"]==parent)
        if np.linalg.norm(np.asarray(tail)-head)<.001:raise ValueError("Coincident fitted joints: adjust "+name+" in Modular")
        bones.append(dict(id=name,name=name.replace("_"," ").title(),parent=parent,tail=tail,angle=0))
    pelvis=j["pelvis"]
    root=norm([pelvis[0],min(h,pelvis[1]+max(2,h*.03))])
    if root==norm(pelvis):root=norm([pelvis[0],max(0,pelvis[1]-max(2,h*.03))])
    add("pelvis",None,pelvis)
    add("torso","pelvis",mid("l_shoulder","r_shoulder"))
    add("neck","torso",j["neck"]);add("head","neck",j["head"])
    for s in ("l","r"):
        def p(n):return j[s+"_"+n]
        def tip(a,b):
            a,b=np.asarray(a),np.asarray(b);d=b-a
            if np.linalg.norm(d)<.001:raise ValueError("Coincident limb joints")
            t=b+d/np.linalg.norm(d)*max(2,h*.025)
            return [min(w,max(0,t[0])),min(h,max(0,t[1]))]
        add(s+"_shoulder","torso",p("shoulder"))
        add(s+"_arm_u",s+"_shoulder",p("elbow"))
        add(s+"_arm_l",s+"_arm_u",p("wrist"))
        add(s+"_hand",s+"_arm_l",tip(p("elbow"),p("wrist")))
        add(s+"_hip","pelvis",p("hip"))
        add(s+"_leg_u",s+"_hip",p("knee"))
        add(s+"_leg_l",s+"_leg_u",p("ankle"))
        add(s+"_foot",s+"_leg_l",tip(p("knee"),p("ankle")))
    return dict(version=1,root_head=root,pixel=clean["pixel"],bones=bones)

def signature(p):
    return (p["root_head"],p["pixel"],{b["id"]:(b["parent"],b["tail"]) for b in p["bones"]})

def validate_snapshot(recipe,template=None,profile=None):
    clean,images=modular.validate(recipe)
    if any(not l["opacity"] or (not l["visible"] and not l.get("face",{}).get("keys",{}).get("custom")) for l in clean["layers"]):
        raise ValueError("Custom modular snapshot must contain only active layers")
    i,body=_body(clean,images)
    if template is None:
        expected=artwork_geometry(clean,body)
        if profile is not None and (signature(profile)!=signature(expected) or profile.get("skin",{}).get("mode")=="weighted"):
            raise ValueError("Artwork snapshot rest geometry is locked; refit in Modular")
        clean.pop("outfit_presets",None)
        return clean
    expected=body_base.render(**template)
    if clean["pixel"]!=template["pixel"] or body.size!=expected.size or body.tobytes()!=expected.tobytes():
        raise ValueError("Active body must match the unchanged registered body template and canvas")
    clean.pop("rig",None);clean.pop("outfit_presets",None)
    return clean

def bind(recipe,template,previous=None):
    from . import custom_skeleton as cs
    template=body_base.validate_saved(template)

    clean,_=modular.validate(recipe)
    clean.pop("expression_presets",None)
    snapshot=validate_snapshot({**clean,"layers":[l for l in clean["layers"] if l["opacity"] and (l["visible"] or l.get("face",{}).get("keys",{}).get("custom"))]},template)
    profile=body_binding.geometry(template) if template is not None else artwork_geometry(snapshot,_body(*modular.validate(snapshot))[1])
    preserved=False
    if previous is not None:
        old=cs.validate(previous)
        if old.get("body_template")!=template or signature(old)!=signature(profile) or (template is None and old.get("modular_recipe",{}).get("rig")!=snapshot.get("rig")):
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
    def estimate_layer(l):
        mode=l["motion"]["mode"]
        count=1 if mode=="weighted" else l["motion"]["segments"] if mode=="spring" else len(rig.BONES) if l["attachment"]=="auto" else 1
        return count+int(mode!="rigid" or bool(l.get("occlusion",{}).get("bones")))
    estimate=14+sum(estimate_layer(l) for k,l in enumerate(clean["layers"]) if k!=idx)
    if body.width*body.height*estimate>32_000_000:
        raise ValueError("Custom modular attachment surfaces exceed memory budget; reduce canvas or auto-split layers")
    if profile.get("body_template") is not None:
        body_parts=body_binding.prepare(body,profile["body_template"])
        joints=body_base.describe(profile["body_template"])["joints"]
    else:
        from . import artwork_parts
        joints=clean["rig"]["joints"]
        labels=artwork_parts.animation_labels(body,joints,clean["rig"])
        from . import reconstructed_parts
        body_parts=reconstructed_parts.complete(body,labels,clean["rig"])
    order=modular.layer_order(clean["layers"],[i for i in range(len(images)) if i!=idx],idx)
    behind=[];front=[]
    for i in order:
        if i==idx:continue
        row=clean["layers"][i]
        placed=modular.composite({**clean,"layers":[{**row,"visible":True}]},[images[i]])
        if not placed.getchannel("A").getbbox():continue
        surfaces=behind if order.index(i)<order.index(idx) else front
        attachment=row["attachment"]
        motion=row["motion"]
        masks=row.get("occlusion",{}).get("bones",[]) if surfaces is front else []
        if row.get("face"):
            surfaces.append(("$face",{"image":placed,"face":row["face"],"visible":row["visible"]}))
            continue
        if motion["mode"]!="rigid" or masks:
            surfaces.append(("$effect",prepare_effect(placed,attachment,motion,masks,joints,not profile["pixel"])))
            continue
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
    binding={"body":body,"parts":body_parts,"behind":behind,"front":front}
    if mesh_triangles(binding)>120_000:
        raise ValueError("Custom modular meshes exceed triangle budget; reduce canvas or soft layers")
    return binding

def bone_name(bone):
    return "pelvis" if bone=="root" else bone

def prepare_effect(placed,attachment,motion,masks,joints,hd):
    arr=np.asarray(placed);mode=motion["mode"]
    effect={"source":placed,"motion":motion,"occlude":masks,"pieces":[],"spring":None,"relative":None}
    def part(bone,mask):
        a=np.zeros_like(arr);a[mask]=arr[mask]
        return (bone_name(bone),"image",Image.fromarray(a))
    if mode=="weighted":
        weights=motion["weights"]
        mesh=layer_motion.weighted_mesh(arr,weights,hd)
        if mesh is not None:
            effect["pieces"].append((bone_name(weights["bone_a"]),"mesh",(bone_name(weights["bone_b"]),mesh)))
    elif mode=="spring":
        pt=layer_motion.spring_geometry(arr,motion,rig.SEC_DEFAULTS[motion["preset"]])
        if pt is not None:
            effect["spring"]=pt
            effect["bone"]=bone_name(attachment)
            # Disjoint masks preserve source alpha, without duplicating translucent pixels.
            effect["pieces"]=[part(attachment,mask) for mask in layer_motion.spring_masks(pt,0)]
        else:effect["pieces"]=[(bone_name(attachment),"image",placed)]
    elif attachment=="auto":
        labels=rig.assign_parts(placed,joints,hd=True)
        meshes,children=layer_motion.garment_meshes(arr,labels,rig.BONES,rig.BONE_IDX,motion["softness"],hd) if mode=="soft" else ({},set())
        for n,bone in enumerate(rig.BONE_NAMES):
            if bone in children:continue
            if bone in meshes:
                child,mesh=meshes[bone]
                effect["pieces"].append((bone,"mesh",(child,mesh)))
            elif (labels==n).any():effect["pieces"].append(part(bone,labels==n))
    else:effect["pieces"]=[(bone_name(attachment),"image",placed)]
    return effect

def effects(binding):
    return [data for rows in (binding["behind"],binding["front"]) for bone,data in rows if bone=="$effect"]

def work_surfaces(binding):
    return len(binding["parts"])+sum(len(data["pieces"])+1 if bone=="$effect" else 1 for rows in (binding["behind"],binding["front"]) for bone,data in rows)

def mesh_triangles(binding):
    total=0
    for effect in effects(binding):
        for _,kind,data in effect["pieces"]:
            if kind=="mesh":
                _,mesh=data
                uv=mesh[1]
                total+=2*(uv.shape[0]-1)*(uv.shape[1]-1)
    return total

def prepare_clip(binding,profile):
    """Compute full clip trajectories once, even for a single requested frame."""
    springs=[e for e in effects(binding) if e["spring"] is not None]
    if not springs:return
    from . import custom_skeleton as cs, custom_timeline as ct, custom_ik
    size=binding["body"].size;clip=profile["timeline"]
    poses=[]
    for i in range(clip["count"]):
        p=ct.pose(profile,i)
        if p.get("ik"):p,_,_=custom_ik.solve(p,size,i)
        poses.append(cs.transforms(p,size)[0])
    for effect in springs:
        pt=effect["spring"];matrices=[m[effect["bone"]] for m in poses]
        angles=np.degrees(np.unwrap([np.arctan2(m[1,0],m[0,0]) for m in matrices]))
        anchors=np.array([(m@np.r_[pt["A"],1])[:2] for m in matrices])
        effect["relative"]=rig._simulate(pt,angles,anchors,"custom",clip["loop"],1,size[1],effect["motion"])

def needs_effect_render(binding,frame):
    if frame is not None and any(bone=="$face" for bone,_ in binding["front"]):return True
    for effect in effects(binding):
        if effect["occlude"]:return True
        rel=effect["relative"]
        if frame is not None and rel is not None and np.any(np.abs(rel[frame])>1e-8):return True
    return False

def deform(profile,matrices,shift,padding,binding,frame=None):
    body=binding["body"];w,h=body.size;size=(w+2*padding,h+2*padding)
    out=Image.new("RGBA",size)
    resample=Image.Resampling.NEAREST if profile["pixel"] else Image.Resampling.BICUBIC
    rest=all(b["angle"]==0 for b in profile["bones"])
    def placed(im):
        result=Image.new("RGBA",size);result.paste(im,(padding,padding));return result
    def surface(im,matrix):
        box=im.getchannel("A").getbbox()
        if not box:return Image.new("RGBA",size)
        x,y=box[:2];offset=np.array([[1.,0,x],[0,1.,y],[0,0,1.]])
        inv=np.linalg.inv(shift@matrix@offset)
        return im.crop(box).transform(size,Image.Transform.AFFINE,tuple(inv[:2].flatten()),resample=resample)
    from . import custom_skeleton
    _,segments=custom_skeleton.transforms(profile,body.size)
    parents={b["id"]:b["parent"] for b in profile["bones"]}
    wanted={b for e in effects(binding) for b in e["occlude"]}
    # Render each seam once; use the same pixels for the body and its
    # selective equipment occlusion. Stream patches to bound full surfaces.
    seam_layer=Image.new("RGBA",size)
    seam_alpha={}
    if not rest:
        for child,parent,patch in body_binding.joint_underlay(body,profile,matrices,shift,binding["parts"],tagged=True):
            seam_layer.alpha_composite(patch)
            alpha=patch.getchannel("A")
            for name in (child,parent):
                owner=name
                if name.endswith("_hand"):owner=name[0]+"_arm_l"
                if name.endswith("_foot"):owner=name[0]+"_leg_l"
                if owner not in wanted:continue
                seam_alpha[owner]=ImageChops.lighter(seam_alpha[owner],alpha) if owner in seam_alpha else alpha
    body_alpha={}
    for b in wanted:
        names=[b]
        # Standard forearm/shin masks include the respective hand/foot cutout.
        if b.endswith("_arm_l"):names.append(b[0]+"_hand")
        if b.endswith("_leg_l"):names.append(b[0]+"_foot")
        alpha=Image.new("L",size)
        for name in names:
            if name in binding["parts"]:
                alpha=ImageChops.lighter(alpha,surface(binding["parts"][name],matrices[name]).getchannel("A"))
        if b in seam_alpha:alpha=ImageChops.lighter(alpha,seam_alpha[b])
        body_alpha[b]=alpha
    def draw_effect(effect):
        pt=effect["spring"];rel=effect["relative"]
        angles=rel[frame] if rel is not None and frame is not None else None
        if rest and (angles is None or not np.any(np.abs(angles)>1e-8)):
            target=placed(effect["source"])
        else:
            target=Image.new("RGBA",size)
            if pt is not None:
                M=matrices[effect["bone"]]
                for i,(_,_,im) in enumerate(effect["pieces"]):
                    x,y=pt["pivots"][i]
                    if angles is not None:M=M@rig._rot(x,y,angles[i])
                    target.alpha_composite(surface(im,M))
            else:
                for bone,kind,data in effect["pieces"]:
                    if kind=="mesh":
                        child,mesh=data
                        pivot=segments[child][0] if parents.get(child)==bone else segments[bone][0] if parents.get(bone)==child else None
                        layer=softmesh.deform(mesh,shift@matrices[bone],shift@matrices[child],0,1,size,not profile["pixel"],pivot=pivot)
                    else:layer=surface(data,matrices[bone])
                    target.alpha_composite(layer)
        if effect["occlude"]:
            mask=Image.new("L",size)
            for b in effect["occlude"]:mask=ImageChops.lighter(mask,body_alpha[b])
            target.putalpha(ImageChops.multiply(target.getchannel("A"),ImageChops.invert(mask)))
        return target
    def draw(rows):
        for bone,im in rows:
            if bone=="$face":
                from . import face_layers
                if im["visible"] if frame is None else face_layers.active(im["face"],"custom",frame,im["visible"]):
                    out.alpha_composite(placed(im["image"]) if rest else surface(im["image"],matrices["head"]))
            else:out.alpha_composite(draw_effect(im) if bone=="$effect" else surface(im,matrices[bone]))
    draw(binding["behind"])
    out.alpha_composite(placed(body) if rest else body_binding.deform(body,profile,matrices,shift,padding,binding["parts"],underlays=[seam_layer]))
    draw(binding["front"])
    return out
