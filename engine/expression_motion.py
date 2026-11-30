"""Non-destructive timing for existing registered modular facial variants."""
import copy
from . import custom_skeleton, modular

def generate(profile,mode="blink",variants=None,secondary=False):
    p=custom_skeleton.validate(profile)
    if "modular_recipe" not in p or "timeline" not in p:
        raise ValueError("Bind a modular character and create a timeline first")
    if mode not in ("none","blink","action","hit"):raise ValueError("Unknown expression timing")
    if type(secondary) is not bool:raise ValueError("Invalid secondary motion flag")
    if variants is None:variants={}
    if not isinstance(variants,dict) or any(k not in ("eyes","eyebrows","mouth") or not isinstance(v,str) for k,v in variants.items()):
        raise ValueError("Choose facial variant IDs by role")
    if mode=="blink" and set(variants)!={"eyes"}:raise ValueError("Choose a closed-eye variant for blinking")
    if mode in ("action","hit") and not variants:raise ValueError("Choose at least one expression variant")
    if mode=="none" and variants:raise ValueError("Select an expression timing mode")
    p=copy.deepcopy(p)
    layers=p["modular_recipe"]["layers"];count=p["timeline"]["count"]
    selected={}
    for role,key in variants.items():
        candidates=[l for l in layers if l.get("id")==key and l.get("face",{}).get("role")==role]
        if len(candidates)!=1:raise ValueError("Variant must exist in the registered snapshot: "+role)
        selected[role]=candidates[0]
    changed=[]
    if mode!="none":
        if count<4:raise ValueError("Expression timing requires at least four frames")
        start=max(1,count//2 if mode=="blink" else count//3)
        end=min(count-1,start+max(1,round(p["timeline"]["fps"]*.1)) if mode=="blink" else max(start+1,3*count//4))
        for role,variant in selected.items():
            group=[l for l in layers if l.get("face",{}).get("role")==role]
            if not any(l["visible"] for l in group):raise ValueError("Choose a visible resting expression for "+role)
            if variant["visible"]:raise ValueError("Choose an alternate variant hidden at rest: "+role)
            for l in group:
                initial=l["visible"]
                # Replace only this role's custom keys, preserve other clips.
                l["face"]["keys"]["custom"]=[[0,initial],[start,l is variant],[end,initial]]
                changed.append(l["name"])
    springs=[]
    if secondary:
        for l in layers:
            # Only obvious hair categories; never guess which accessory is a cape.
            if l["category"] in ("hair_front","hair_back") and not l.get("face") and l["attachment"]=="head" and l["motion"]["mode"]=="rigid":
                l["motion"]=modular.motion_settings({**l["motion"],"mode":"spring","preset":"hair","flutter":.5})
                springs.append(l["name"])
    return {"profile":custom_skeleton.validate(p),"facial_layers":changed,"spring_layers":springs}
