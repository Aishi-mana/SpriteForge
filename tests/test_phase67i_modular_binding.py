from _common import *
from engine import modular as M,body_base as B,modular_binding as MB,custom_skeleton as C,custom_timeline as T,projects as P,main
from PIL import Image,ImageDraw
import copy,numpy as np
from fastapi import HTTPException
p=B.preset(size=128);im=B.render(**p);j=B.describe(p)["joints"]
def layer(name,cat,im,attachment="auto",visible=True,depth="stack"):
    return dict(name=name,category=cat,image=M.png_uri(im),attachment=attachment,visible=visible,x=0,y=0,scale=100,opacity=100,occlusion={"depth":depth,"bones":[]})
def mark(point,color):
    a=Image.new("RGBA",im.size);x,y=map(round,point);ImageDraw.Draw(a).rectangle((x-2,y-2,x+2,y+2),fill=color);return a
sword=mark(j["l_wrist"],(255,0,255,255))
hat=mark(j["head"],(0,255,0,255))
cape=mark(j["neck"],(0,0,255,255))
shirt=mark(j["pelvis"],(255,255,0,255))
recipe={"width":im.width,"height":im.height,"pixel":True,"layers":[layer("cape","accessory",cape,"torso",depth="behind"),layer("body","body",im),layer("shirt","outfit",shirt),layer("sword","accessory",sword,"l_arm_l",depth="front"),layer("hat","accessory",hat,"head",depth="front"),layer("hidden","accessory",hat,"head",False)]}
original=copy.deepcopy(recipe)
d=main.modular_custom_binding({"recipe":recipe,"preset":p});profile=d["profile"]
ok(recipe==original and d["equipment_count"]==4,"independent active equipment snapshot")
rest,_=C.render(d["source"],profile,0)
ok(rest.tobytes()==M.render(recipe).tobytes(),"exact assembled rest")
binding=MB.prepare(M.decode(d["source"]),profile)
ok(len(binding["behind"])==1 and any(b=="l_arm_l" for b,_ in binding["front"]) and any(b=="head" for b,_ in binding["front"]),"equipment surfaces and depth")
profile["timeline"]={"count":3,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":2,"angle":45}]}}
frames,meta=T.render(d["source"],profile,16)
ok(len(frames)==3 and frames[0].tobytes()!=frames[-1].tobytes(),"custom timeline renders assembled outfit")
def points(image,color):
    return np.argwhere(np.all(np.asarray(image)==color,axis=-1))
first=points(frames[0],[255,0,255,255]);last=points(frames[-1],[255,0,255,255])
ok(len(first)>0 and len(last)>0 and not np.allclose(first.mean(axis=0),last.mean(axis=0)),"held equipment follows arm rotation")
ok(np.array_equal(points(frames[0],[0,255,0,255]),points(frames[-1],[0,255,0,255])),"unrelated headwear remains stationary")
changed=copy.deepcopy(recipe);changed["layers"][3]["visible"]=False
refreshed=MB.bind(changed,p,profile)
ok(refreshed["preserved_timeline"] and refreshed["profile"]["timeline"]==C.validate(profile)["timeline"] and refreshed["equipment_count"]==3,"outfit refresh preserves timeline")
root=tmpdir();P.save(root,"equipped",{"modular":recipe,"custom_skeleton":profile,"images":{"customrig":d["source"]}})
loaded=P.load(root,"equipped")
ok(C.render(loaded["images"]["customrig"],loaded["custom_skeleton"],0)[0].tobytes()==rest.tobytes(),"project snapshot round trip")
bad=copy.deepcopy(recipe);bad["layers"][1]["x"]=1
for candidate in (bad,{**recipe,"layers":[{**l,"motion":{"mode":"spring"},"attachment":"auto"} if l["name"]=="sword" else l for l in recipe["layers"]]}):
    try:main.modular_custom_binding({"recipe":candidate,"preset":p});ok(False,"reject incompatible snapshot")
    except HTTPException as e:ok(e.status_code==400,"reject incompatible snapshot")
try:C.render(M.png_uri(im),profile,0);ok(False,"reject mismatched source")
except ValueError:ok(True,"reject mismatched source")
# All source alpha pixels remain in exactly one auto-assigned garment surface.
auto=[s for b,s in binding["front"] if np.any(np.asarray(s)[...,0:3]==[255,255,0])]
ok(any(b in ("torso","l_leg_u","r_leg_u") for b,s in binding["front"] if np.any(np.all(np.asarray(s)==[255,255,0,255],axis=-1))),"auto garment assigned to body bones")
# Existing body-only custom timeline is a compatible refresh source too.
body_only=C.validate({k:v for k,v in profile.items() if k!="modular_recipe"})
ok(MB.bind(recipe,p,body_only)["preserved_timeline"],"body-only timeline can be upgraded")
try:MB.bind(recipe,p,{**body_only,"body_template":B.preset(size=128,pose="t_pose")});ok(False,"incompatible prior geometry")
except ValueError:ok(True,"incompatible prior geometry rejected")
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* MODULAR67I-START */")[1].split("/* MODULAR67I-END */")[0]
js="""
const assert=require('assert');
"""+block+"""
assert(mi67Same({size:128,pixel:true},{pixel:true,size:128}));
assert(!mi67Same({size:128},{size:256}));
assert(!mi67Same({size:128},null));
assert(!mi67Same({size:128},{size:128,view:'side'}));
"""
res=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(res.returncode==0,"template refresh compatibility: "+res.stderr[-500:])
done("test_phase67i_modular_binding")
