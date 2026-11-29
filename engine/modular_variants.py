"""Bounded batch production from existing body-specific outfit presets."""
import io
import json
import zipfile
from . import modular, equipment_presets as ep, modular_rig, rig

MAX_VARIANTS = 12
MAX_FRAMES = 64
MAX_OUTPUT = 64_000_000

def selections(recipe, names):
    clean, images = modular.validate(recipe)
    if not isinstance(names, list) or not 1 <= len(names) <= MAX_VARIANTS:
        raise ValueError("Select 1–12 saved outfit presets")
    if any(not isinstance(n, str) or not n or len(n)>60 for n in names) or len(set(names)) != len(names):
        raise ValueError("Select distinct saved outfit names")
    if clean["width"]*clean["height"]*len(names)>8_000_000:
        raise ValueError("Too many large variants; select fewer outfits")
    return clean, images, names

def preview(recipe, names):
    clean, images, names = selections(recipe, names)
    results=[]
    for name in names:
        try:
            d=ep.preview_validated(clean,images,name)
            results.append({"name":name,"compatible":d["compatible"],"errors":d["errors"],
                            **({"preview":d["preview"]} if d["compatible"] else {})})
        except ValueError as e:
            results.append({"name":name,"compatible":False,"errors":[str(e)]})
    if sum(len(r.get("preview","")) for r in results)>MAX_OUTPUT:
        raise ValueError("Preview exceeds batch output budget; select fewer outfits")
    return results

def bundle(recipe, names, motion=None):
    clean,images,names=selections(recipe,names)
    if motion is not None:
        if not isinstance(motion,dict):raise ValueError("Invalid motion settings")
        count=modular.integer(motion.get("count",8),1,32,"frame count")
        fps=modular.integer(motion.get("fps",10),1,60,"FPS")
        anim=motion.get("anim","idle")
        if not isinstance(anim,str) or anim not in rig.CLIPS:raise ValueError("Choose a standard animation")
        pad=modular.integer(motion.get("pad",0),0,200,"padding")
        margin=pad or round(rig.CLIP_PAD.get(anim,.25)*max(clean["width"],clean["height"]))
        if count*len(names)>MAX_FRAMES or (clean["width"]+2*margin)*(clean["height"]+2*margin)*count*len(names)>32_000_000:
            raise ValueError("Batch motion exceeds frame budget; choose fewer outfits or frames")
        amp=motion.get("amp",1.)
        if isinstance(amp,bool) or not isinstance(amp,(int,float)):raise ValueError("Invalid amplitude")
        softness=modular.integer(motion.get("softness",0),0,100,"softness")
    buf=io.BytesIO()
    manifest={"version":1,"variants":[]}
    total=0
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        def write(path,data):
            nonlocal total
            if isinstance(data,str):data=data.encode("utf-8")
            total+=len(data)
            if total>MAX_OUTPUT:raise ValueError("Batch exceeds 64 MB output budget; select fewer outfits")
            z.writestr(path,data)
        def png(path,im):
            b=io.BytesIO();im.save(b,"PNG");write(path,b.getvalue())
        for i,name in enumerate(names,1):
            result=ep.preview_validated(clean,images,name)
            if not result["compatible"]:raise ValueError(name+": "+"; ".join(result["errors"]))
            variant=result["recipe"]
            # Keep only active layers in each portable variant, while retaining the body rig.
            variant["layers"]=[l for l in variant["layers"] if l["visible"] and l["opacity"]]
            variant.pop("outfit_presets",None)
            folder=f"variant_{i:02d}"
            write(folder+"/recipe.json",json.dumps(variant,ensure_ascii=False))
            png(folder+"/character.png",modular.decode(result["preview"]))
            entry={"name":name,"folder":folder,"recipe":folder+"/recipe.json","sprite":folder+"/character.png"}
            if motion is not None:
                frames,meta=modular_rig.render(variant,anim,count,motion.get("facing","right"),
                    motion.get("near","r"),motion.get("weapon","r"),amp,pad,softness=softness)
                files=[]
                for j,frame in enumerate(frames):
                    path=f"{folder}/frames/{j:03d}.png";png(path,frame);files.append(path)
                entry["animation"]={"clip":anim,"fps":fps,"loop":anim not in rig.ONE_SHOT,
                                    "size":list(meta["size"]),"pivot":list(meta["pivot"]),"frames":files}
            manifest["variants"].append(entry)
        write("manifest.json",json.dumps(manifest,ensure_ascii=False,indent=2))
    return buf.getvalue()
