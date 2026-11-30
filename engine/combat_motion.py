"""Stylized game animation templates, not physical combat simulation."""
from . import custom_skeleton, custom_timeline, modular
from .modular_motion import ROLES

# Offsets from the current local pose at ready, anticipation, impact,
# follow-through and recovery. Right/left refer to canvas-side rig names.
MOVES={
    "punch":{"torso":[0,-12,12,8,0],"r_arm":[0,35,-65,-50,0],"r_elbow":[0,-95,-8,-25,0]},
    "kick":{"torso":[0,10,-15,-8,0],"r_leg":[0,30,-75,-35,0],"r_knee":[0,65,8,40,0]},
    "slash":{"torso":[0,-18,20,12,0],"r_arm":[0,65,-105,-75,0],"r_elbow":[0,-70,-15,-30,0]},
    "thrust":{"torso":[0,-8,15,8,0],"r_arm":[0,25,-75,-60,0],"r_elbow":[0,-85,-5,-25,0]},
    "block":{"torso":[0,-4,-8,-4,0],"r_arm":[0,-35,-55,-35,0],"r_elbow":[0,-80,-110,-80,0],"l_arm":[0,25,45,25,0],"l_elbow":[0,65,85,65,0]},
    "dodge":{"torso":[0,-12,35,18,0],"l_leg":[0,10,30,15,0],"r_leg":[0,-10,-30,-15,0],"l_knee":[0,15,45,20,0],"r_knee":[0,15,45,20,0]},
    "hit":{"torso":[0,0,-28,-12,0],"head":[0,0,-18,5,0],"r_arm":[0,0,35,15,0],"l_arm":[0,0,-35,-15,0]},
    "two_handed":{"torso":[0,-15,20,10,0],"r_arm":[0,60,-95,-65,0],"r_elbow":[0,-70,-30,-40,0],"l_arm":[0,-55,85,60,0],"l_elbow":[0,65,30,40,0]},
}
def generate(profile,moves,count=16,fps=12,intensity=1,side="right"):
    p=custom_skeleton.validate(profile)
    if not isinstance(moves,list) or not 1<=len(moves)<=3 or any(not isinstance(m,str) or m not in MOVES for m in moves):
        raise ValueError("Choose one to three supported combat actions")
    if side not in ("left","right"):raise ValueError("Invalid combat side")
    count=modular.integer(count,5,32,"combat frames")
    if count<5*len(moves):raise ValueError("Use at least five frames per action")
    fps=modular.integer(fps,1,60,"combat FPS")
    intensity=custom_skeleton.number(intensity,.1,2,"combat intensity")
    by={b["id"]:b for b in p["bones"]}
    mapped={r:next((k for k in aliases if k in by),None) for r,aliases in ROLES.items()}
    stages=[]
    for move in moves:
        offsets={}
        for role,values in MOVES[move].items():
            if side=="left":
                role=("l_"+role[2:] if role.startswith("r_") else "r_"+role[2:] if role.startswith("l_") else role)
                values=[-v for v in values]
            k=mapped[role]
            if k is None:raise ValueError("Combat action requires compatible humanoid bones: "+role)
            offsets[k]=values
        stages.append(offsets)
    ids=sorted(set().union(*(set(s) for s in stages)))
    tracks={k:[] for k in ids}
    events=[]
    for n,stage in enumerate(stages):
        start=n*count//len(stages);end=(n+1)*count//len(stages)-1
        frames=[start,start+(end-start)//4,start+(end-start)//2,start+3*(end-start)//4,end]
        events.append({"action":moves[n],"start":start,"impact":frames[2],"end":end})
        for k in ids:
            values=stage.get(k,[0]*5)
            for i,frame in enumerate(frames):
                angle=max(-180,min(180,by[k]["angle"]+intensity*values[i]))
                tracks[k].append({"frame":frame,"angle":round(angle,4),"curve":"ease" if i!=1 else "linear"})
    clip=custom_timeline.validate({"name":" + ".join(moves),"count":count,"fps":fps,"loop":False,"tracks":tracks},set(by))
    return {"timeline":clip,"phases":events}
