"""Production planning contract. No inference or generation is performed here."""
from . import modular

BODY_PARTS=("head","torso","waist","l_upper_arm","l_forearm","l_hand","r_upper_arm","r_forearm","r_hand","l_thigh","l_shin","l_foot","r_thigh","r_shin","r_foot")
OPTIONAL=("hair","face","underwear","clothes","footwear","equipment")
def plan(description,groups=None):
    if not isinstance(description,str) or not description.strip() or len(description)>4000:
        raise ValueError("Describe your character in 1–4000 characters")
    if groups is None:groups=list(OPTIONAL)
    if not isinstance(groups,list) or any(not isinstance(g,str) or g not in OPTIONAL for g in groups) or len(set(groups))!=len(groups):
        raise ValueError("Invalid production asset groups")
    description=description.strip()
    tasks=[]
    def add(key,group,depends,kind,detail):
        tasks.append({"id":key,"group":group,"depends":depends,"kind":kind,"detail":detail,"status":"planned"})
    add("identity","base",[],"generate","Character identity reference from the original description")
    add("base","base",["identity"],"prepare","Aligned body reference without baked hair or outer garments; preserve identity")
    add("joints","rig",["base"],"fit","Fit joints to actual artwork")
    for part in BODY_PARTS:
        add(part,"body",["base","joints"],"extract","Transparent registered cutout; reconstruct hidden joint overlap as needed")
    extras={"hair":("front_hair","back_hair"),"face":("eyebrows","eyes_open","eyes_closed","mouth_neutral","mouth_alt"),
            "underwear":("underwear",),"clothes":("outfit",),"footwear":("footwear",),"equipment":("equipment",)}
    for group in OPTIONAL:
        if group in groups:
            for key in extras[group]:
                add(key,group,["identity","base"],"generate","Reference-matched transparent asset, aligned to base")
    add("assembly","rig",[t["id"] for t in tasks if t["group"] not in ("base","rig")],"assemble","Review alignment, layer order and joints")
    add("package","export",["assembly"],"export","Individual PNGs, registration metadata, rig and editable recipe")
    return {"version":1,"description":description,"groups":list(groups),"tasks":tasks,"status":"plan_only","notes":["Body cutouts are package assets, not 15 additional recipe layers.","Waist cutout and automated orchestration require subsequent implementation."]}


def identity_prompts(description,base_notes=""):
    """Separate identity design from reference-conditioned body instructions."""
    description=plan(description,[])["description"]
    if not isinstance(base_notes,str) or len(base_notes)>1500:raise ValueError("Base notes must be at most 1500 characters")
    return {
        "identity":description+"; single full-body character, neutral standing A-pose, head and feet visible, simple plain background",
        "base":"Same character as reference. Preserve face shape, skin tone, body proportions and drawing style. Full body neutral A-pose, arms separated from torso, legs separated, hands and feet visible. Plain fitted base garment, no outer clothing, accessories, weapons or obstructing hair. Plain background. "+base_notes.strip(),
    }

def prepare_candidate(image,options=None):
    from . import modular_prepare
    result=modular_prepare.prepare(image,options)
    result["warnings"].append("Review anatomy, identity and baked clothing/hair before accepting. Preparation does not remove garments or infer anatomy.")
    return result


# Explicit routing to existing generation engines; the plan remains review-driven.
APPEARANCE_TASKS={
    "front_hair":("asset","hair_front","full_front_hair","Front hair and side locks only; preserve face opening"),
    "back_hair":("asset","hair_back","long_hair","Rear hairstyle only; coordinate with front hair"),
    "eyebrows":("face","eyebrows","","Neutral eyebrows matching the character"),
    "eyes_open":("face","eyes","","Open eyes, preserve iris color and eye shape"),
    "eyes_closed":("face","eyes","","Closed eyes matching the original eye shape"),
    "mouth_neutral":("face","mouth","","Neutral relaxed mouth"),
    "mouth_alt":("face","mouth","","Alternate expression, gentle smile"),
    "underwear":("asset","outfit","underwear","Separate fitted base undergarment, no outerwear"),
    "outfit":("garment","outfit","full_outfit","Coordinated outer outfit, excluding footwear and accessories"),
    "footwear":("asset","footwear","boots","Matching footwear only"),
    "equipment":("asset","accessory","auto","One detachable equipment item or accessory"),
}

def appearance_task(description,task,notes="",style=""):
    description=plan(description,[])["description"]
    if not isinstance(task,str) or task not in APPEARANCE_TASKS:raise ValueError("Unknown appearance task")
    if not isinstance(notes,str) or len(notes)>600:raise ValueError("Asset notes must be at most 600 characters")
    if not isinstance(style,str) or len(style)>300:raise ValueError("Style notes must be at most 300 characters")
    route,category,profile,instruction=APPEARANCE_TASKS[task]
    # Prioritize explicit asset notes; character description is contextual, not a request to draw the whole body.
    prompt=instruction+(". "+notes.strip() if notes.strip() else "")+". Character design context: "+description[:300]
    return {"id":task,"route":route,"category":category,"profile":profile,"prompt":prompt[:900],
            "style_context":style.strip(),"review_required":True}


def production_status(description,groups,recipe,identity_selected=False,base_reviewed=False):
    """Derive actionable next step from actual saved recipe; never infer review from a plan."""
    from . import modular_rig, anatomical_cutouts
    p=plan(description,groups)
    steps=[{"id":"identity","status":"ready" if identity_selected else "pending"},
           {"id":"base","status":"ready" if base_reviewed else "pending"}]
    if not identity_selected:return {"steps":steps,"next":"identity"}
    if not base_reviewed:return {"steps":steps,"next":"base"}
    try:
        clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    except ValueError:return {"steps":steps,"next":"base"}
    steps.append({"id":"joints","status":"ready" if valid else "pending"})
    if not valid:return {"steps":steps,"next":"joints"}
    binding=clean["rig"].get("fine_binding")
    bound=bool(binding and binding["signature"]==anatomical_cutouts.binding_signature(clean["rig"]))
    steps.append({"id":"anatomy","status":"ready" if bound else "pending"})
    if not bound:return {"steps":steps,"next":"anatomy"}
    # Named explicit production outputs only; generic existing layers require manual review.
    names={l["name"] for l in clean["layers"] if l["category"]!="body"}
    for t in p["tasks"]:
        if t["id"] in APPEARANCE_TASKS:
            steps.append({"id":t["id"],"status":"ready" if "Production: "+t["id"] in names else "pending"})
    pending=next((t["id"] for t in steps if t["status"]=="pending"),None)
    return {"steps":steps,"next":pending or "assembly","body_key":key}


def checkpoint(description,groups,recipe,identity,reviewed,completed=None):
    """Portable checkpoint with validated recipe and explicit review provenance."""
    from . import modular_rig
    p=plan(description,groups)
    clean,_=modular.validate(recipe)
    if not isinstance(identity,dict) or identity.get("description")!=p["description"] or not isinstance(identity.get("image"),str):raise ValueError("Select identity before saving")
    im=modular.decode(identity["image"])
    if max(im.size)>2048:raise ValueError("Identity too large")
    key=None
    if reviewed:
        _,_,key,_,_,_=modular_rig.prepare(clean)
    allowed={t["id"] for t in p["tasks"] if t["id"] in APPEARANCE_TASKS}
    completed=completed or {}
    if not isinstance(completed,dict) or any(k not in allowed or not isinstance(v,str) for k,v in completed.items()):raise ValueError("Invalid completed tasks")
    ids={l.get("id") for l in clean["layers"] if l["category"]!="body"}
    completed={k:v for k,v in completed.items() if v in ids}
    return {"version":1,"description":p["description"],"groups":p["groups"],"recipe":clean,"identity":{"image":identity["image"],"description":p["description"],"pixel":bool(identity.get("pixel"))},"body_key":key,"completed":completed}

def restore_checkpoint(value):
    if not isinstance(value,dict) or value.get("version")!=1:raise ValueError("Unsupported production checkpoint")
    result=checkpoint(value.get("description"),value.get("groups"),value.get("recipe"),value.get("identity"),bool(value.get("body_key")),value.get("completed"))
    if result["body_key"]!=value.get("body_key"):raise ValueError("Checkpoint body changed")
    return result
