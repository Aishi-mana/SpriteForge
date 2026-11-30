"""Deterministic editable motion templates for connected humanoid rigs."""
import math
import re
from . import custom_skeleton, custom_timeline, modular

# Local angular offsets at quarter-cycle intervals. Side denotes canvas side.
ROLES={
    "torso":("torso",),"head":("head",),
    "l_arm":("l_arm_u","left_arm"),"r_arm":("r_arm_u","right_arm"),
    "l_elbow":("l_arm_l","left_forearm"),"r_elbow":("r_arm_l","right_forearm"),
    "l_leg":("l_leg_u","left_thigh"),"r_leg":("r_leg_u","right_thigh"),
    "l_knee":("l_leg_l","left_shin"),"r_knee":("r_leg_l","right_shin"),
}
TEMPLATES={
    "idle":{"torso":[0,2,0,-2],"head":[0,-2,0,2],"l_arm":[0,2,0,-2],"r_arm":[0,-2,0,2]},
    "walk":{"torso":[0,3,0,-3],"l_arm":[18,0,-18,0],"r_arm":[-18,0,18,0],
            "l_leg":[-22,0,22,0],"r_leg":[22,0,-22,0],"l_knee":[0,28,0,5],"r_knee":[0,5,0,28]},
    "run":{"torso":[8,12,8,4],"l_arm":[35,0,-35,0],"r_arm":[-35,0,35,0],
           "l_elbow":[-25,-35,-25,-35],"r_elbow":[25,35,25,35],
           "l_leg":[-40,0,40,0],"r_leg":[40,0,-40,0],"l_knee":[5,55,5,15],"r_knee":[5,15,5,55]},
    "wave":{"torso":[0,0,0,0],"r_arm":[-45,-45,-45,-45],"r_elbow":[-65,-95,-65,-35]},
}
def generate(profile,kind="idle",count=12,fps=12,intensity=1,side="right",scope="all"):
    if side not in ("left","right"):raise ValueError("Invalid motion side")
    if scope not in ("all","upper"):raise ValueError("Invalid motion scope")
    if scope=="upper" and kind in ("walk","run"):raise ValueError("Locomotion requires lower body motion")
    p=custom_skeleton.validate(profile)
    if kind not in TEMPLATES:raise ValueError("Unknown motion template")
    count=modular.integer(count,4,32,"motion frame count")
    fps=modular.integer(fps,1,60,"motion FPS")
    intensity=custom_skeleton.number(intensity,.1,2,"motion intensity")
    ids={b["id"]:b for b in p["bones"]}
    mapped={role:next((k for k in aliases if k in ids),None) for role,aliases in ROLES.items()}
    required={"idle":("torso","head"),"walk":("l_leg","r_leg","l_knee","r_knee"),"run":("l_leg","r_leg","l_knee","r_knee"),"wave":("r_arm","r_elbow")}[kind]
    if kind=="wave" and side=="left":required=("l_arm","l_elbow")
    if any(mapped[r] is None for r in required):raise ValueError("Motion requires a compatible humanoid rig")
    tracks={}
    for role,values in TEMPLATES[kind].items():
        if kind=="wave" and side=="left" and role.startswith("r_"):
            role="l_"+role[2:];values=[-v for v in values]
        if scope=="upper" and role.endswith(("_leg","_knee")):continue
        k=mapped[role]
        if k is None:continue
        keys=[]
        for i in range(count):
            phase=4*i/count
            a=int(phase);t=phase-a;t=t*t*(3-2*t)
            value=values[a]*(1-t)+values[(a+1)%4]*t
            # Motion is relative to the user's local pose, never changes rest geometry.
            angle=max(-180,min(180,ids[k]["angle"]+intensity*value))
            keys.append({"frame":i,"angle":round(angle,4),"curve":"linear"})
        tracks[k]=keys
    return custom_timeline.validate({"name":kind.title()+" motion","count":count,"fps":fps,"loop":True,"tracks":tracks},set(ids))

def interpret(prompt):
    """Bounded English vocabulary; never silently invent unsupported actions."""
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>400:
        raise ValueError("Enter a motion instruction of 1–400 characters")
    words=set(re.findall(r"[a-z]+",prompt.lower()))
    text=prompt.lower()
    groups={"idle":{"idle","breathing","breathe"},"walk":{"walk","walking","stroll"},"run":{"run","running","sprint"},"wave":{"wave","waving"}}
    matches=[kind for kind,aliases in groups.items() if words & aliases]
    if len(matches)!=1:raise ValueError("Describe one supported motion: idle, walk, run or wave")
    kind=matches[0]
    if words & {"not","never","no","without","stop","dont","don't"} or re.search(r"\bdon['’]t\b",text):
        raise ValueError("Negated instructions are not supported yet")
    if words & {"then","after","before","jump","attack","dance","kick","punch","turn","sit","crouch","slash","backward","backwards","spin","nod","blink","smile"}:
        raise ValueError("Combined or unsupported actions are not supported yet")
    slow=bool(words & {"slow","slowly","relaxed"})
    fast=bool(words & {"fast","quick","quickly","rapid","rapidly"})
    gentle=bool(words & {"subtle","gentle","gently","minimal","slight","slightly"})
    strong=bool(words & {"exaggerated","strong","dramatic","energetic"})
    if slow and fast or gentle and strong:raise ValueError("Conflicting speed or intensity")
    if "left" in words and "right" in words:raise ValueError("Choose one side")
    if kind!="wave" and words & {"left","right"}:raise ValueError("Side selection is supported for waves only")
    upper=bool(re.search(r"\b(lower body|legs|feet)\s+(still|stationary|fixed)\b",text) or "upper body only" in text)
    if upper and kind in ("walk","run"):raise ValueError("Locomotion cannot keep the lower body still")
    # Known vocabulary is deliberately small; report every unhandled word.
    known=set().union(*groups.values(),{"slow","slowly","relaxed","fast","quick","quickly","rapid","rapidly","subtle","gentle","gently","minimal","slight","slightly","exaggerated","strong","dramatic","energetic","left","right","hand","arm","keep","the","lower","upper","body","legs","feet","still","stationary","fixed","only","with","a","an","and","of","in","place","movement","movements","motion","animation","please","make","character","to","at","loop","looping"})
    ignored=sorted(words-known)
    if re.search(r"\d",text):ignored.append("numeric settings (use frame/FPS controls)")
    return {"kind":kind,"count":12,"fps":8 if slow else 18 if fast else 12,
            "intensity":.35 if gentle else 1.65 if strong else 1.,
            "side":"left" if "left" in words else "right","scope":"upper" if upper else "all",
            "warnings":["Uninterpreted: "+", ".join(ignored)] if ignored else []}
