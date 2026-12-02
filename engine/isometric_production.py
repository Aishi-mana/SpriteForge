"""Review-gated environment production recipes and portable checkpoints."""
from . import world, isometric_assets as A

TASKS=(
 ("ground","ground","Primary ground surface material"),
 ("path","ground","Walkable path surface material"),
 ("water","ground","Water surface material"),
 ("tree","tree","Characteristic tree"),
 ("rock","rock","Characteristic rock or boulder"),
 ("building","building","Characteristic building"),
 ("wall","wall","Modular wall segment"),
 ("cliff","cliff","Modular cliff face"),
 ("stairs","stairs","Stair segment"),
 ("decoration","decoration","Small environmental decoration"),
)
def plan(body):
    if not isinstance(body,dict):raise ValueError("Invalid production plan")
    roles=body.get("tasks",[t[0] for t in TASKS])
    if not isinstance(roles,list) or not roles or any(type(r) is not str for r in roles) or len(set(roles))!=len(roles) or any(r not in {t[0] for t in TASKS} for r in roles):
        raise ValueError("Select valid unique asset tasks")
    common=A.settings({**body,"role":"ground","subject":"Environment asset"})
    common.pop("role");common.pop("subject")
    return {"format":"spriteforge-environment-kit","version":1,"common":common,
            "tasks":[{"id":key,"role":role,"subject":subject,"image":None,"seed":None} for key,role,subject in TASKS if key in roles]}

def validate(d):
    if not isinstance(d,dict) or d.get("format")!="spriteforge-environment-kit" or type(d.get("version")) is not int or d["version"]!=1:
        raise ValueError("Invalid environment kit")
    tasks=d.get("tasks")
    if not isinstance(tasks,list) or not 1<=len(tasks)<=len(TASKS) or any(not isinstance(t,dict) for t in tasks):raise ValueError("Invalid kit tasks")
    common=d.get("common")
    if not isinstance(common,dict):raise ValueError("Missing shared settings")
    out=plan({**common,"tasks":[t.get("id") for t in tasks]})
    byid={t["id"]:t for t in tasks};budget=0;pixels=0
    for t in out["tasks"]:
        v=byid[t["id"]]
        if v.get("role")!=t["role"]:raise ValueError("Task role mismatch")
        t["subject"]=world.label(v.get("subject"),"asset description",600)
        im=v.get("image");seed=v.get("seed")
        if im is not None:
            if not isinstance(im,str):raise ValueError("Invalid asset image")
            budget+=len(im)
            if budget>48_000_000:raise ValueError("Kit exceeds encoded image budget")
            pic=world.image(im);pixels+=pic.width*pic.height
            if pixels>24_000_000:raise ValueError("Kit exceeds decoded image budget")
            lo,hi=pic.getchannel("A").getextrema()
            if t["role"]=="ground" and lo!=255:raise ValueError("Ground must be opaque")
            if t["role"]!="ground" and (lo==255 or hi<128):raise ValueError("Upright asset needs visible transparent cutout")
            t["image"]=im;t["seed"]=world.integer(seed,0,4294967295,"seed")
        elif seed is not None:raise ValueError("Pending task cannot have seed")
    return out
