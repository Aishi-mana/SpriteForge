from _common import *
from engine import modular as M,modular_assets as A,garment_layout as G,body_base as B,modular_rig as R,main
from PIL import Image,ImageDraw
from fastapi import HTTPException
import copy
p=B.preset(size=128);body=B.render(**p)
def layer(name,cat,im):
    return dict(name=name,category=cat,image=M.png_uri(im),visible=True,x=0,y=0,scale=100,opacity=100)
recipe={"width":128,"height":128,"pixel":True,"layers":[layer("body","body",body)]}
plan=G.plan(recipe,"pants")
ok(plan["joint_source"]=="estimated_joints" and len(plan["roles"])==9,"estimated plan")
rig=R.describe(recipe);recipe["rig"]={"body_key":rig["body_key"],"joints":B.describe(p)["joints"]}
plan=G.plan(recipe,"pants")
ok(plan["joint_source"]=="saved_rig","matching saved joints used")
outfit=Image.new("RGBA",body.size);ImageDraw.Draw(outfit).rectangle((22,35,105,111),fill=(60,100,155,180))
source=layer("source","outfit",outfit)
recipe["layers"] += [layer("old outfit","outfit",outfit),layer("hair","hair_front",outfit)]
original=copy.deepcopy(recipe)
for mode in ("continuous","pants"):
    d=G.stage(recipe,source,mode=mode)
    ok(recipe==original and len(d["layers"])<=len(G.roles(mode)),"non-destructive stage "+mode)
    combined=Image.new("RGBA",outfit.size)
    for row in d["layers"]:
        combined.alpha_composite(M.decode(row["image"]))
        ok(row["attachment"] in M.ATTACHMENTS and M.decode(row["image"]).size==outfit.size,"registered section attachment")
    ok(combined.tobytes()==outfit.tobytes(),"exact visible garment reconstruction "+mode)
    ok(next(l for l in d["recipe"]["layers"] if l["name"]=="old outfit")["visible"] is False,"old outfit retained hidden")
    ok(next(l for l in d["recipe"]["layers"] if l["name"]=="hair")["visible"],"hair unchanged")
    ok(M.render(d["recipe"]).tobytes()==M.decode(d["preview"]).tobytes(),"preview matches recipe")
d=G.stage(recipe,source,mode="pants",waist_shift=10,sleeve_bias=130,replace=False)
ok(d["info"]["waist"]>plan["joints"]["pelvis"][1],"adjustable waist")
ok(next(l for l in d["recipe"]["layers"] if l["name"]=="old outfit")["visible"],"keep old outfit option")
ok(A.asset_profile("outfit","full_outfit")["attachment"]=="auto","generation profile")
parts,_=G.split(outfit,plan["joints"],plan["body"],"pants")
ok(all(parts[n].getpixel((30,110))[3]==0 for n in G.ARMS),"distant hem not assigned to sleeves")
ok(sum(parts[n].getpixel((30,110))[3] for n in G.LEGS)==180,"lower garment pixel assigned once")
stale={**recipe,"rig":{**recipe["rig"],"body_key":"0"*64}}
ok(G.plan(stale)["joint_source"]=="estimated_joints","stale saved joints not used")
for bad in ({**recipe,"layers":[]},{**recipe,"layers":recipe["layers"]*6}):
    try:main.modular_garment_plan({"recipe":bad,"mode":"pants"});ok(False,"reject invalid plan")
    except HTTPException as e:ok(e.status_code==400,"reject invalid plan")
try:G.stage(recipe,{**source,"x":1});ok(False,"reject transformed source")
except ValueError:ok(True,"reject transformed source")
# UI review controls and source freshness.
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* GARMENT67-START */")[1].split("/* GARMENT67-END */")[0]
js="""
const assert=require('assert'),nodes={};
const $=id=>nodes[id]||(nodes[id]={value:id==='garment67Mode'?'pants':id==='garment67Sleeve'?100:0,checked:true,disabled:false,removeAttribute(){},replaceChildren(){}});
const MD={epoch:1,revision:1,recipe:{layers:[{category:'body',visible:true,opacity:100}]}};
const MA={busy:false},H67={busy:false};const maStamp=()=>JSON.stringify(MD.recipe),show=()=>{};
"""+block+"""
G67.epoch=1;G67.revision=1;G67.stamp=maStamp();G67.candidate={settings:garment67Settings()};
garment67Refresh();assert(!$('garment67Accept').disabled);
$('garment67Waist').value=10;garment67Refresh();assert($('garment67Accept').disabled);
$('garment67Waist').value=0;MD.revision++;garment67Refresh();assert($('garment67Accept').disabled);
const old=G67.ticket;garment67Cancel();assert(G67.ticket===old+1&&!G67.candidate);
"""
res=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(res.returncode==0,"garment review guards: "+res.stderr[-500:])
done("test_phase67f_garment")
