from _common import *
from engine import body_base as B,modular as M,modular_directions as D,modular_binding as MB,custom_skeleton as C,projects as P,main
from PIL import Image
import copy,subprocess
p=B.preset(size=64,aspect="portrait")
def recipe(p):
    body=B.render(**p);return {"width":body.width,"height":body.height,"pixel":p["pixel"],"layers":[{"name":"base","category":"body","image":M.png_uri(body)}]}
r=recipe(p);doc=D.capture(None,r,p)
for view in B.VIEWS:
    d=D.open_view(doc,view)
    ok(d["preset"]["view"]==view and D.identity(d["preset"])==D.identity(p),"matching template "+view)
    ok(M.render(d["recipe"]).tobytes()==B.render(**d["preset"]).tobytes(),"registered directional body "+view)
    doc=D.capture(doc,d["recipe"],d["preset"])
ok(len(doc["views"])==4 and len(r["layers"])==1,"independent direction snapshots")
for bad in ({**p,"pose":"t_pose"},{**p,"size":128}):
    try:D.capture(doc,recipe(bad),bad);ok(False,"incompatible master")
    except ValueError:ok(True,"incompatible master rejected")
bad=copy.deepcopy(doc);bad["views"]["side"]["recipe"]=r
try:D.validate(bad);ok(False,"wrong view body")
except ValueError:ok(True,"wrong view body rejected")
src=MB.bind(r,p)["profile"];src["timeline"]={"count":3,"loop":False,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":2,"angle":40}]}}
for view in B.VIEWS:
    dest=D.motion(doc,view,src)
    ok(dest["profile"]["body_template"]["view"]==view and dest["profile"]["timeline"]["tracks"]["l_arm_u"][-1]["angle"]==40,"reused local keys "+view)
    clip=D.render(doc,view,src,8);single=D.render(doc,view,src,8,frame=1)
    ok(len(clip["frames"])==3 and single["frames"][0]==clip["frames"][1],"directional preview "+view)
# Capture a separately fitted accessory only in the side view.
side=D.open_view(doc,"side")
gear=Image.new("RGBA",(side["recipe"]["width"],side["recipe"]["height"]))
gear.paste((255,0,200,255),(2,10,8,16))
side["recipe"]["layers"].append({"name":"Side equipment","category":"accessory","attachment":"head","image":M.png_uri(gear)})
doc=D.capture(doc,side["recipe"],side["preset"])
ok(len(doc["views"]["front"]["recipe"]["layers"])==1 and len(doc["views"]["side"]["recipe"]["layers"])==2,"equipment independent per view")
ok(D.motion(doc,"side",src)["equipment_count"]==1 and D.motion(doc,"front",src)["equipment_count"]==0,"direction-specific equipment binding")
# Preview never modifies the captured collection or the source animation.
before=copy.deepcopy(doc);source_before=copy.deepcopy(src)
D.render(doc,"side",src,8,frame=2)
ok(doc==before and src==source_before,"non-destructive shared animation")
try:D.motion(doc,"side",{**src,"body_template":B.preset(size=128)});ok(False,"incompatible animation")
except ValueError:ok(True,"incompatible animation rejected")
root=tmpdir();P.save(root,"directions",{"modular":r,"modular_directions":doc})
ok(P.load(root,"directions")["modular_directions"]==doc,"project direction set round trip")
ok(P.load(root,"directions")["modular"]==M.validate(r)[0],"current recipe separate from direction slots")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* DIRECTION67K-START */")[1].split("/* DIRECTION67K-END */")[0]
js="""
const assert=require('assert'),MD={epoch:1,revision:2},BB61={revision:1},CS={epoch:1,revision:2,profile:{timeline:{count:3}}};
const maStamp=()=>JSON.stringify(MD);
"""+block+"""
const s=mk67Stamp(),t=MK67.ticket;assert(mk67Fresh(s,t));
CS.profile.timeline.count=4;assert(!mk67Fresh(s,t));CS.profile.timeline.count=3;
MK67.ticket++;assert(!mk67Fresh(s,t));
"""
res=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(res.returncode==0,"direction result freshness "+res.stderr[-500:])
done("test_phase67k_directions")
