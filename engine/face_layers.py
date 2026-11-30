"""Head-bound facial overlays and per-clip stepped visibility tracks."""
from . import modular
ROLES=("eyebrows","eyes","mouth","details","clean_face")
def validate(value):
    if not isinstance(value,dict) or value.get("role") not in ROLES:raise ValueError("Invalid facial layer role")
    keys=value.get("keys",{})
    if not isinstance(keys,dict) or len(keys)>24:raise ValueError("Invalid facial clips")
    from . import rig
    out={}
    for clip,rows in keys.items():
        if clip not in (*rig.CLIPS,"custom") or not isinstance(rows,list) or len(rows)>32:raise ValueError("Invalid facial keyframes")
        clean=[]
        for row in rows:
            if not isinstance(row,list) or len(row)!=2 or type(row[1]) is not bool:raise ValueError("Invalid facial keyframe")
            clean.append([modular.integer(row[0],0,31,"facial frame"),row[1]])
        if len({r[0] for r in clean})!=len(clean):raise ValueError("Duplicate facial frame")
        out[clip]=sorted(clean)
    return {"role":value["role"],"keys":out}
def active(face,clip,frame,default=True):
    state=default
    for at,visible in face.get("keys",{}).get(clip,[]):
        if at>frame:break
        state=visible
    return state
def animated(layer,clip):
    return bool(layer.get("face",{}).get("keys",{}).get(clip))
def included(layer,clip,include_hidden=False):
    return bool(layer["opacity"] and (layer["visible"] or include_hidden or animated(layer,clip)))

def validate_presets(value,layers):
    if not isinstance(value,list) or len(value)>24:raise ValueError("At most 24 expression presets")
    ids={l.get("id") for l in layers if l.get("face") and l.get("id")}
    out=[];names=set()
    for p in value:
        if not isinstance(p,dict):raise ValueError("Invalid expression preset")
        name=p.get("name");wanted=p.get("layers")
        if not isinstance(name,str) or not name.strip() or len(name)>60 or name.strip().casefold() in names:raise ValueError("Invalid or duplicate expression name")
        if not isinstance(wanted,list) or any(not isinstance(i,str) or i not in ids for i in wanted) or len(set(wanted))!=len(wanted):raise ValueError("Expression references missing facial layer")
        names.add(name.strip().casefold());out.append({"name":name.strip(),"layers":wanted})
    return out
