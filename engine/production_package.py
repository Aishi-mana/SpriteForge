"""Reviewed production checkpoint -> portable character archive.

Batch exports are atomic: validate all entries, then build one archive or fail.
No inference or generation occurs here.
"""
import io,json,zipfile,re
from . import modular, modular_rig, modular_production as P, anatomical_cutouts as A, rig

MAX_BYTES=160_000_000
MAX_BATCH=4
MAX_FRAMES=96

def _json(z,path,value):
    z.writestr(path,json.dumps(value,ensure_ascii=False,indent=2))

def _png(z,path,im):
    out=io.BytesIO();im.save(out,"PNG");z.writestr(path,out.getvalue())

def _name(value):
    if not isinstance(value,str) or not value.strip() or len(value)>80:raise ValueError("Invalid character name")
    return re.sub(r"[^a-zA-Z0-9_-]+","_",value.strip()).strip("_")[:60] or "character"

def prepare(entry):
    if not isinstance(entry,dict):raise ValueError("Invalid package entry")
    c=P.restore_checkpoint(entry.get("checkpoint"))
    clean,body,key,_,valid,_=modular_rig.prepare(c["recipe"])
    binding=clean.get("rig",{}).get("fine_binding")
    if c["body_key"]!=key or not valid or not binding or binding["signature"]!=A.binding_signature(clean["rig"]):
        raise ValueError("Review body and bind all anatomical parts before export")
    status=P.production_status(c["description"],c["groups"],clean,True,True)
    if status["next"]!="assembly":raise ValueError("Incomplete production task: "+status["next"])
    clips=entry.get("clips",["idle","walk"])
    if not isinstance(clips,list) or len(clips)>8 or any(not isinstance(x,str) or x not in rig.CLIPS for x in clips) or len(set(clips))!=len(clips):raise ValueError("Select up to eight distinct clips")
    motion=entry.get("motion",{})
    if not isinstance(motion,dict):raise ValueError("Invalid motion settings")
    count=modular.integer(motion.get("count",8),1,32,"frame count")
    fps=modular.integer(motion.get("fps",10),1,60,"FPS")
    pad=modular.integer(motion.get("pad",0),0,200,"padding")
    if clips and not pad:pad=max(1,max(round(rig.CLIP_PAD.get(x,.25)*max(body.size)) for x in clips))
    if pad>200:raise ValueError("Shared padding exceeds 200 px")
    pixels=(body.width+2*pad)*(body.height+2*pad)*count*len(clips)
    if entry.get("independent",False) is True:
        pixels*=15+len(clean["layers"])
    if pixels>32_000_000:raise ValueError("Animation package exceeds pixel budget")
    if body.width*body.height*len(A.PARTS)>16_000_000:raise ValueError("Anatomical package exceeds source budget")
    return c,clean,binding,clips,count,fps,pad,pixels,_name(entry.get("name","character")),{**motion,"independent":entry.get("independent",False) is True}

def _write(z,prefix,prepared):
    c,clean,binding,clips,count,fps,pad,_,name,motion=prepared
    def path(p):return prefix+p
    _,images=modular.validate(clean)
    _json(z,path("recipe.json"),clean)
    _json(z,path("checkpoint.json"),c)
    _json(z,path("rig.json"),clean["rig"])
    _png(z,path("identity.png"),modular.decode(c["identity"]["image"]))
    _png(z,path("character.png"),modular.replacement_composite(clean,images))
    body,visible,anatomy=A.extract(clean,binding["strokes"])
    rebuilt,masks=A.reconstruct(body,visible,anatomy,binding["radius"])
    A.apply_patches(visible,rebuilt,masks,anatomy,binding["patches"])
    A.apply_replacements(rebuilt,anatomy,binding.get("replacements",{}))
    if anatomy["missing"]:raise ValueError("Missing reviewed anatomy: "+", ".join(anatomy["missing"]))
    _png(z,path("anatomy/original.png"),body)
    for group,items in (("parts",rebuilt),("visible",visible),("inferred",masks)):
        for k,im in items.items():_png(z,path("anatomy/"+group+"/"+k+".png"),im)
    _json(z,path("anatomy/manifest.json"),anatomy)
    layers=[]
    for i,(layer,im) in enumerate(zip(clean["layers"],images)):
        file=f"layers/{i:02d}_{layer['category']}.png"
        _png(z,path(file),im)
        # Registration is the actual compositing transform, not a guessed offset.
        registered=f"registered/{i:02d}_{layer['category']}.png"
        _png(z,path(registered),modular.composite({**clean,"layers":[{**layer,"visible":True}]},[im]))
        layers.append({**{k:v for k,v in layer.items() if k!="image"},"file":file,"registered":registered})
    entries=[]
    from . import fine_motion_quality
    for clip in clips:
        streams={}
        from . import face_layers
        indices=[i for i,l in enumerate(clean["layers"]) if l["category"]!="body" and face_layers.included(l,clip,False)]
        def sink(part,fi,im):
            key=f"layer_{indices[part[1]]:02d}" if isinstance(part,tuple) else part
            file=f"animations/{clip}/independent/{key}/{fi:03d}.png"
            _png(z,path(file),im)
            streams.setdefault(key,[]).append(file)
            if z.fp.tell()>MAX_BYTES:raise ValueError("Package exceeds 160 MB")
        frames,meta=modular_rig.render(clean,clip,count,motion.get("facing","right"),motion.get("near","r"),motion.get("weapon","r"),motion.get("amp",1.),pad,softness=0,part_sink=sink if motion["independent"] else None)
        files=[]
        for i,im in enumerate(frames):
            file=f"animations/{clip}/{i:03d}.png";_png(z,path(file),im);files.append(file)
        entries.append({"name":clip,"frames":files,"fps":fps,"loop":clip not in rig.ONE_SHOT,"size":meta["size"],"pivot":meta["pivot"],"independent":streams,"quality":fine_motion_quality.inspect(frames,meta,clip not in rig.ONE_SHOT)})
    manifest={"version":1,"format":"spriteforge_production","name":name,"description":c["description"],"groups":c["groups"],"canvas":[clean["width"],clean["height"]],"pixel":clean["pixel"],"recipe":"recipe.json","rig":"rig.json","identity":"identity.png","anatomy":"anatomy/manifest.json","layers":layers,"animations":entries,"notes":["Registered layers retain saved opacity and transforms; hidden alternatives are exported individually.","Animations are baked composite PNG frames; fine rig settings remain in recipe.json."]}
    _json(z,path("manifest.json"),manifest)
    return {"name":name,"manifest":prefix+"manifest.json","parts":len(rebuilt),"layers":len(layers),"clips":len(entries)}

def batch(entries):
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_BATCH:raise ValueError("Select one to four character checkpoints")
    prepared=[prepare(e) for e in entries]
    if sum(p[4]*len(p[3]) for p in prepared)>MAX_FRAMES or sum(p[7] for p in prepared)>48_000_000:raise ValueError("Batch exceeds frame or pixel budget")
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        rows=[]
        for i,p in enumerate(prepared):
            prefix=f"{i+1:02d}_{p[8]}/"
            rows.append(_write(z,prefix,p))
            if out.tell()>MAX_BYTES:raise ValueError("Package exceeds 160 MB")
        _json(z,"batch.json",{"version":1,"characters":rows})
    if out.tell()>MAX_BYTES:raise ValueError("Package exceeds 160 MB")
    return out.getvalue()
