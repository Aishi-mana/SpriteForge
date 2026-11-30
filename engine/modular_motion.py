"""Deterministic editable motion templates for connected humanoid rigs."""
import math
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
def generate(profile,kind="idle",count=12,fps=12,intensity=1):
    p=custom_skeleton.validate(profile)
    if kind not in TEMPLATES:raise ValueError("Unknown motion template")
    count=modular.integer(count,4,32,"motion frame count")
    fps=modular.integer(fps,1,60,"motion FPS")
    intensity=custom_skeleton.number(intensity,.1,2,"motion intensity")
    ids={b["id"]:b for b in p["bones"]}
    mapped={role:next((k for k in aliases if k in ids),None) for role,aliases in ROLES.items()}
    required={"idle":("torso","head"),"walk":("l_leg","r_leg","l_knee","r_knee"),"run":("l_leg","r_leg","l_knee","r_knee"),"wave":("r_arm","r_elbow")}[kind]
    if any(mapped[r] is None for r in required):raise ValueError("Motion requires a compatible humanoid rig")
    tracks={}
    for role,values in TEMPLATES[kind].items():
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
