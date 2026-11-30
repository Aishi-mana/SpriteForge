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
    if value.get("kind")=="artwork":return validate_artwork(value)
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

def capture(value,recipe,preset,view=None):
    if preset is None:
        if view not in VIEWS:raise ValueError("Choose an artwork direction")
        if value is not None and value.get("kind")!="artwork":raise ValueError("Clear template direction set before capturing artwork")
        return validate_artwork({"version":1,"kind":"artwork","views":{**(value or {}).get("views",{}),view:{"recipe":recipe}}})
    p=body_base.validate_saved(preset)
    if p is None:raise ValueError("Choose an unchanged registered body template")
    clean=validate(value) if value is not None else {"version":1,"master":p,"views":{}}
    if identity(clean["master"])!=identity(p):raise ValueError("Template proportions, pose or sampling differ from direction set")
    return validate({**clean,"views":{**clean["views"],p["view"]:{"preset":p,"recipe":recipe}}})

def open_view(value,view):
    clean=validate(value)
    if clean is None or view not in VIEWS:raise ValueError("Choose a valid direction and master template")
    if clean.get("kind")=="artwork":
        if view not in clean["views"]:raise ValueError("Generate or import and fit artwork for this direction first")
        recipe=clean["views"][view]["recipe"]
        return {"recipe":recipe,"preset":None,"existing":True}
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
    if clean.get("kind")=="artwork":
        if src.get("body_template") or not src.get("timeline"):raise ValueError("Choose an artwork custom timeline")
        dest=modular_binding.bind(clean["views"][view]["recipe"],None)
        if set(b["id"] for b in src["bones"])!=set(b["id"] for b in dest["profile"]["bones"]):raise ValueError("Source timeline must use fitted artwork topology")
        size=source.get("artwork_size") or dest["size"]
        transferred=custom_retarget.transfer(src,dest["profile"],{b["id"]:b["id"] for b in src["bones"]},size,dest["size"])
        dest["profile"]=transferred["profile"];dest["report"]={**transferred["report"],"mode":"artwork_local_rotation_retarget"}
        return dest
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


def validate_artwork(value):
    views=value.get("views",{})
    if not isinstance(views,dict) or any(v not in VIEWS for v in views):raise ValueError("Invalid artwork direction slots")
    result={};total=0
    for view,entry in views.items():
        if not isinstance(entry,dict):raise ValueError("Invalid artwork direction")
        clean,_=modular.validate(entry.get("recipe"))
        modular_binding.validate_snapshot({**clean,"layers":[l for l in clean["layers"] if l["visible"] and l["opacity"]]},None)
        total+=sum(len(l["image"]) for l in clean["layers"])
        if total>MAX_BYTES:raise ValueError("Direction collection exceeds 48 MB encoded artwork budget")
        result[view]={"preset":None,"recipe":clean}
    return {"version":1,"kind":"artwork","views":result}
