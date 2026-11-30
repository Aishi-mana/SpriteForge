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
        if clip not in rig.CLIPS or not isinstance(rows,list) or len(rows)>32:raise ValueError("Invalid facial keyframes")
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
