"""68E fitted character guides and guarded difference extraction."""
from _common import *
from engine import modular as M, modular_rig as R, modular_assets as A
from PIL import Image
import numpy as np
body,joints,ovr=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":True,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"]}
clean,source,key,j,valid,attachments=R.prepare(recipe)
rect,guide,marks=A.character_guide(clean,source,"hair_front")
ok(marks["joint_source"]=="saved_rig" and guide.size==source.size,"fitted head guide")
for cat in ("outfit","footwear","hair_back","accessory"):
    rect,guide,marks=A.character_guide(clean,source,cat)
    ok(0<=rect[0]<rect[2]<=w and 0<=rect[1]<rect[3]<=h,"bounded fitted "+cat)
stale={**clean,"rig":{**clean["rig"],"body_key":"0"*64}}
ok(A.character_guide(stale,source,"outfit")[2]["joint_source"]=="silhouette_bands","stale joints ignored")
ctx=A.consistency_context(source)
ok(len(ctx["palette"])<=5 and ctx["reference_size"]==[w,h],"descriptive palette")
asset=Image.new("RGBA",(w,h),(50,90,120,255))
mask=Image.new("L",(w,h),0);mask.paste(255,(0,0,4,4))
out,removed=A.restrict_extraction(asset,mask)
ok(removed==w*h-16 and out.getpixel((0,0))==asset.getpixel((0,0)) and out.getpixel((4,4))[3]==0,"exact guide restriction")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok(ui.count("character_fit:$('ae68Fit').checked")==3,"all generators share character fitting settings")
done("test_phase68e_character_assets")
