from _common import *
from PIL import Image,ImageDraw
from engine import modular_production as P, modular_assets as A
plan=P.plan("Silver-haired traveler")
tasks={t["id"] for t in plan["tasks"] if t["group"] in P.OPTIONAL}
ok(tasks==set(P.APPEARANCE_TASKS),"all planned appearance tasks have routes")
for key in tasks:
    d=P.appearance_task("Silver-haired traveler",key,"blue accents","soft shading")
    ok(d["id"]==key and d["review_required"] and "blue accents" in d["prompt"],"task routing "+key)
    if d["route"]!="face":A.asset_profile(d["category"],d["profile"])
ok(P.appearance_task("Hero","eyes_closed")["category"]=="eyes","closed eye role")
ok(P.appearance_task("Hero","underwear")["profile"]=="underwear","independent base garment profile")
im=Image.new("RGBA",(128,160))
ImageDraw.Draw(im).rectangle((35,10,92,149),fill=(180,120,90,255))
rect,mask,_=A.specialized_guide(im,"outfit","underwear")
ok(mask.size==im.size and rect[1]>10 and rect[3]<150,"base garment guide excludes head and feet")
try:P.appearance_task("Hero","unknown")
except ValueError:ok(True,"invalid task rejected")
else:ok(False,"invalid task rejected")
done("test_phase69f5_appearance")
