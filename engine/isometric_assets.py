"""Reference-guided isometric artwork, separate from deterministic grid geometry."""
from PIL import Image
from . import world, world_style, world_blockout, modular

ROLES=("ground","tree","rock","building","wall","cliff","stairs","decoration")
LIGHTS=("upper left","upper right","diffuse overhead")

def settings(value):
    if not isinstance(value,dict):raise ValueError("Invalid isometric asset settings")
    role=value.get("role","ground")
    light=value.get("light","upper left")
    if role not in ROLES or light not in LIGHTS:raise ValueError("Invalid asset role or lighting")
    style=value.get("style","anime")
    if style not in world_blockout.STYLE_TEXT:raise ValueError("Invalid environment style")
    return dict(role=role,light=light,style=style,
        theme=world.label(value.get("theme",""),"environment theme",600),
        subject=world.label(value.get("subject",""),"asset description",600),
        tw=world.integer(value.get("tw",64),8,256,"tile width"),
        th=world.integer(value.get("th",32),8,256,"tile height"),
        profile=world_style.validate(value.get("profile")))

def prompt(value):
    o=settings(value)
    guide=world_style.guidance(o["profile"])
    common=[world_blockout.STYLE_TEXT[o["style"]],o["theme"],guide,
        "consistent material scale and lighting from "+o["light"],o["subject"]]
    if o["role"]=="ground":
        detail="single seamless square overhead material texture, flat surface only, no perspective, no objects, no border; texture will be projected onto the isometric grid"
    else:
        detail=("one isolated complete "+o["role"]+" game sprite, orthographic isometric projection, parallel edges, "
            f"ground diamond width to height ratio {o['tw']}:{o['th']}, visible ground contact, "
            "no horizon, no scenery, no text, no characters, generous empty margins, uniform background")
    return ", ".join(x for x in [*common,detail] if x)

def normalize(raw,value,bg,tol):
    o=settings(value)
    if o["role"]=="ground":
        if max(raw.size)>2048:raise ValueError("Generated texture exceeds budget")
        return modular.png_uri(raw.convert("RGB").convert("RGBA"))
    return world_blockout.normalize(raw,"tree",bg,tol,o["style"]=="pixel")
