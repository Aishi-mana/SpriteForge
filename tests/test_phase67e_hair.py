from _common import *
from engine import modular as M,modular_assets as A,hair_layout as H,body_base as B,main
from PIL import Image,ImageDraw,ImageChops
from fastapi import HTTPException
import copy
p=B.preset(size=128);body=B.render(**p)
def layer(name,cat,im):
    return dict(name=name,category=cat,image=M.png_uri(im),visible=True,x=0,y=0,scale=100,opacity=100)
recipe={"width":128,"height":128,"pixel":True,"layers":[layer("body","body",body)]}
head=H.plan(recipe)["head"]
x,y,r,b=head
front=Image.new("RGBA",body.size);ImageDraw.Draw(front).rectangle((max(0,x-4),max(0,y-3),min(127,r+4),b),fill=(80,120,170,155))
rear=Image.new("RGBA",body.size);ImageDraw.Draw(rear).rectangle((x,y,r,min(127,b+25)),fill=(60,80,140,255))
parts,cuts=H.split_front(front,head)
out=Image.new("RGBA",front.size)
for im in parts.values():out.alpha_composite(im)
ok(out.tobytes()==front.tobytes(),"front split exactly reconstructs visible pixels and alpha")
old=layer("old hair","hair_front",front);recipe["layers"].append(old);original=copy.deepcopy(recipe)
d=H.stage(recipe,layer("rear","hair_back",rear),layer("front","hair_front",front))
ok(recipe==original and len(d["layers"])==4,"four staged sections without mutation")
ok(all(l["attachment"]=="head" for l in d["layers"]),"shared head attachment")
ok(next(l for l in d["recipe"]["layers"] if l["name"]=="old hair")["visible"] is False,"old hair hidden, retained")
ok(next(l for l in d["recipe"]["layers"] if l["name"]=="body")["image"]==M.png_uri(body),"body unchanged")
ok(M.render(d["recipe"]).tobytes()==M.decode(d["preview"]).tobytes(),"assembled preview matches accepted recipe")
keep=H.stage(recipe,layer("rear","hair_back",rear),layer("front","hair_front",front),replace=False)
ok(next(l for l in keep["recipe"]["layers"] if l["name"]=="old hair")["visible"],"optional retain visible old hair")
ok(A.asset_profile("hair_front","full_front_hair")["attachment"]=="head","front generation profile")
ok(A.specialized_guide(body,"hair_front","full_front_hair")[0][3]>head[3],"front guide allows side locks")
for invalid in ({**recipe,"layers":[]},{**recipe,"layers":recipe["layers"]*11}):
    try:main.modular_hair_plan({"recipe":invalid});ok(False,"invalid plan")
    except HTTPException as e:ok(e.status_code==400,"invalid plan")
try:H.stage(recipe,layer("rear","hair_back",rear),{**layer("front","hair_front",front),"x":1});ok(False,"reject shifted pass")
except ValueError:ok(True,"reject shifted pass")
# UI state regression: changes or cancellation never accept a stale candidate.
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* HAIR67-START */")[1].split("/* HAIR67-END */")[0]
js="""
const assert=require('assert');
const nodes={};
const $=id=>nodes[id]||(nodes[id]={value:25,checked:true,disabled:false,removeAttribute(){},replaceChildren(){}});
const MD={epoch:1,revision:1,recipe:{layers:[{category:'body',visible:true,opacity:100}]}};
const MA={busy:false};const G67={busy:false};const maStamp=()=>JSON.stringify(MD.recipe);const show=()=>{};const mdRefresh=()=>{};
"""+block+"""
H67.epoch=1;H67.revision=1;H67.stamp=maStamp();H67.candidate={width:25,replace:true};
hair67Refresh();assert(!$('hair67Accept').disabled);
$('hair67Width').value=30;hair67Refresh();assert($('hair67Accept').disabled);
$('hair67Width').value=25;MD.revision++;hair67Refresh();assert($('hair67Accept').disabled);
const old=H67.ticket;hair67Cancel();assert(H67.ticket===old+1);
hair67Reset();assert(!H67.candidate&&!H67.passes);
"""
r=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(r.returncode==0,"hairstyle state guards: "+r.stderr[-500:])
done("test_phase67e_hair")
