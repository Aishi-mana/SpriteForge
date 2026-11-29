"""Stable layer references, exclusive equipment slots and body-specific loadouts."""
import hashlib
import re
from . import modular

SLOTS=("none","hair","clothing","headwear","chest","belt","left_hand","right_hand",
       "left_shoulder","right_shoulder","left_forearm","right_forearm",
       "left_leg","right_leg","left_foot","right_foot","back","accessory")
STACKABLE={"none","hair","clothing","accessory"}
MAX_PRESETS=24

def layer_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"[a-f0-9]{32}",value):
        raise ValueError("Invalid stable layer ID")
    return value

def slot(value,category):
    if value not in SLOTS or (category=="body" and value!="none"):
        raise ValueError("Invalid equipment slot")
    return value

def profile_slot(profile,side):
    if profile in ("weapon","shield"):return side+"_hand"
    if profile=="pauldron":return side+"_shoulder"
    if profile=="bracer":return side+"_forearm"
    if profile=="greave":return side+"_leg"
    if profile=="single_boot":return side+"_foot"
    return {"helmet":"headwear","chestplate":"chest","belt":"belt","cape":"back","wings":"back",
            "long_hair":"hair","fringe":"hair","full_front_hair":"hair","full_outfit":"clothing","armor":"clothing"}.get(profile,"none")

def validate_presets(value):
    if not isinstance(value,list) or len(value)>MAX_PRESETS:raise ValueError("At most 24 outfit presets")
    out=[];seen=set()
    for p in value:
        if not isinstance(p,dict):raise ValueError("Invalid outfit preset")
        name=p.get("name")
        if not isinstance(name,str) or not name.strip() or len(name)>60 or name.strip().casefold() in seen:
            raise ValueError("Preset names must be unique and 1–60 characters")
        seen.add(name.strip().casefold())
        key=p.get("body_key")
        if not isinstance(key,str) or not re.fullmatch(r"[a-f0-9]{64}",key):raise ValueError("Invalid preset body key")
        ids=p.get("layers")
        if not isinstance(ids,list) or len(ids)>modular.MAX_LAYERS:raise ValueError("Invalid preset layer references")
        ids=[layer_id(i) for i in ids]
        if len(set(ids))!=len(ids):raise ValueError("Duplicate preset layer reference")
        pixel=p.get("pixel")
        if not isinstance(pixel,bool):raise ValueError("Invalid preset sampling mode")
        out.append(dict(name=name.strip(),body_key=key,layers=ids,pixel=pixel))
    return out

def body_key(recipe,images):
    rows=recipe["layers"]
    bodies=[i for i,l in enumerate(rows) if l["category"]=="body" and l["visible"] and l["opacity"]>0]
    if len(bodies)!=1:raise ValueError("Select exactly one active body")
    i=bodies[0]
    body=modular.composite({**recipe,"layers":[rows[i]]},[images[i]])
    if not body.getchannel("A").getbbox():raise ValueError("Active body is transparent")
    return hashlib.sha256(f"{body.width}x{body.height}:".encode()+body.tobytes()).hexdigest()

def conflicts(rows):
    groups={}
    for l in rows:
        s=l.get("slot","none")
        if l["category"]!="body" and l["visible"] and l["opacity"]>0 and s not in STACKABLE:
            groups.setdefault(s,[]).append(l["name"])
    return [{"slot":s,"layers":names} for s,names in groups.items() if len(names)>1]

def capture(recipe,name):
    clean,images=modular.validate(recipe)
    if not isinstance(name,str) or not name.strip() or len(name.strip())>60:raise ValueError("Enter a preset name (1–60 characters)")
    key=body_key(clean,images)
    if conflicts(clean["layers"]):raise ValueError("Resolve exclusive slot conflicts before saving a preset")
    active=[l for l in clean["layers"] if l["category"]!="body" and l["visible"] and l["opacity"]>0]
    if any("id" not in l for l in active):raise ValueError("Active layers need stable IDs before saving")
    preset=dict(name=name.strip(),body_key=key,pixel=clean["pixel"],layers=[l["id"] for l in active])
    presets=[p for p in clean.get("outfit_presets",[]) if p["name"].casefold()!=name.strip().casefold()]
    clean["outfit_presets"]=validate_presets(presets+[preset])
    return clean

def preview(recipe,name):
    clean,images=modular.validate(recipe)
    return preview_validated(clean,images,name)

def preview_validated(clean,images,name,render=True):
    """Internal helper: validated inputs only; reuse decoded images without mutating source."""
    clean={**clean,"layers":[dict(l) for l in clean["layers"]]}
    if not isinstance(name,str):raise ValueError("Choose an outfit preset")
    p=next((p for p in clean.get("outfit_presets",[]) if p["name"]==name),None)
    if p is None:raise ValueError("Outfit preset not found")
    errors=[]
    try:
        if body_key(clean,images)!=p["body_key"] or clean["pixel"]!=p["pixel"]:
            errors.append("Preset belongs to a different body, canvas or sampling mode")
    except ValueError as e:errors.append(str(e))
    wanted=set(p["layers"]);by={l.get("id"):l for l in clean["layers"] if "id" in l}
    for key in p["layers"]:
        l=by.get(key)
        if l is None:errors.append("A saved equipment layer is missing: "+key[:8])
        elif l["category"]=="body" or not l["opacity"]:errors.append("Saved equipment layer is no longer wearable: "+l["name"])
    for l in clean["layers"]:
        if l["category"]!="body":l["visible"]=l.get("id") in wanted
    issues=conflicts(clean["layers"])
    for item in issues:errors.append("Exclusive slot conflict: "+item["slot"]+" ("+", ".join(item["layers"])+")")
    if errors:return {"compatible":False,"errors":errors,"conflicts":issues}
    result={"compatible":True,"errors":[],"conflicts":[],"recipe":clean}
    if render:result["preview"]=modular.png_uri(modular.composite(clean,images))
    return result
