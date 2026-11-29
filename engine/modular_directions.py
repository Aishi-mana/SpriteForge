"""Independent registered directional outfits with shared local animation tracks."""
from . import modular, body_base, modular_binding, custom_skeleton, custom_retarget, custom_timeline

VIEWS=body_base.VIEWS
MAX_BYTES=48_000_000

def identity(preset):
    p=body_base.validate_saved(preset)
    if p is None:raise ValueError("Choose a registered body template")
    return {k:v for k,v in p.items() if k!="view"}

def validate(value):
    if value is None:return None
    if not isinstance(value,dict) or value.get("version",1)!=1:raise ValueError("Invalid modular direction set")
    master=body_base.validate_saved(value.get("master"))
    if master is None:raise ValueError("Direction set requires a master template")
    views=value.get("views",{})
    if not isinstance(views,dict) or any(v not in VIEWS for v in views):raise ValueError("Invalid direction slots")
    result={};total=0
    for view,entry in views.items():
        if not isinstance(entry,dict):raise ValueError("Invalid direction entry")
        preset=body_base.validate_saved(entry.get("preset"))
        if preset is None or preset["view"]!=view or identity(preset)!=identity(master):
            raise ValueError("Direction template does not match master proportions and pose")
        clean,images=modular.validate(entry.get("recipe"))
        active={**clean,"layers":[l for l in clean["layers"] if l["visible"] and l["opacity"]]}
        modular_binding.validate_snapshot(active,preset)
        total+=sum(len(l["image"]) for l in clean["layers"])
        if total>MAX_BYTES:raise ValueError("Direction collection exceeds 48 MB encoded artwork budget")
        result[view]={"preset":preset,"recipe":clean}
    return {"version":1,"master":master,"views":result}

def capture(value,recipe,preset):
    p=body_base.validate_saved(preset)
    if p is None:raise ValueError("Choose an unchanged registered body template")
    clean=validate(value) if value is not None else {"version":1,"master":p,"views":{}}
    if identity(clean["master"])!=identity(p):raise ValueError("Template proportions, pose or sampling differ from direction set")
    return validate({**clean,"views":{**clean["views"],p["view"]:{"preset":p,"recipe":recipe}}})

def open_view(value,view):
    clean=validate(value)
    if clean is None or view not in VIEWS:raise ValueError("Choose a valid direction and master template")
    if view in clean["views"]:
        entry=clean["views"][view];recipe=entry["recipe"];preset=entry["preset"]
        existing=True
    else:
        preset={**clean["master"],"view":view}
        body=body_base.render(**preset)
        recipe=modular.validate({"width":body.width,"height":body.height,"pixel":preset["pixel"],
            "layers":[{"name":"Registered "+view+" body","category":"body","image":modular.png_uri(body)}]})[0]
        existing=False
    guide=body_base.describe(preset)
    return {"recipe":recipe,"preset":preset,"body":modular.png_uri(body_base.render(**preset)),
            "guide":guide,"existing":existing}

def motion(value,view,source):
    clean=validate(value)
    if clean is None or view not in clean["views"]:raise ValueError("Capture this direction before animating")
    if not isinstance(source,dict):raise ValueError("Create a registered custom animation first")
    # Motion-only source avoids redundant image validation and excludes source outfit.
    src=custom_skeleton.validate({k:v for k,v in source.items() if k!="modular_recipe"})
    if not src.get("body_template") or identity(src["body_template"])!=identity(clean["master"]):
        raise ValueError("Source timeline does not match direction master template")
    entry=clean["views"][view]
    dest=modular_binding.bind(entry["recipe"],entry["preset"])
    if src["body_template"]==entry["preset"]:
        if not src.get("timeline"):raise ValueError("Create a custom animation timeline first")
        dest["profile"]=custom_skeleton.validate({**src,"modular_recipe":dest["profile"]["modular_recipe"]})
        dest["report"]={"warnings":[],"mode":"same_view"}
    else:
        mapping={b["id"]:b["id"] for b in src["bones"]}
        ss=body_base.describe(src["body_template"])["size"]
        transferred=custom_retarget.transfer(src,dest["profile"],mapping,ss,dest["size"])
        dest["profile"]=transferred["profile"];dest["report"]={**transferred["report"],"mode":"local_rotation_retarget"}
    return dest

def render(value,view,source,padding=16,frame=None):
    dest=motion(value,view,source)
    frames,meta=custom_timeline.render(dest["source"],dest["profile"],padding,frame=frame)
    return {**meta,"view":view,"frames":[modular.png_uri(im) for im in frames],"report":dest["report"]}
