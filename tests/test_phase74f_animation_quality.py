from _common import *
from PIL import Image, ImageDraw
import numpy as np
from engine import animation_quality as A, modular

def frame(color=(100,100,100,255),x=4):
    im=Image.new("RGBA",(24,24))
    ImageDraw.Draw(im).rectangle((x,4,x+11,15),fill=color)
    return modular.png_uri(im)

normal=frame()
flash=frame((240,20,20,255))
d=A.inspect([normal,normal,flash,normal,normal],True,True)
ok(d["frames"][2]["flicker"]>.045,"transient flicker detected")
ok(d["loop_score"]==100,"identical loop boundary")
ok(A.inspect([normal,frame(x=10),normal],False,True)["frames"][1]["drift_pixels"]==6,"centroid movement measured")
ok(A.inspect([normal,normal,normal,flash],True)["warnings"]!=[],"abrupt loop boundary warned")
ok(A.inspect([normal,normal],False)["loop_score"] is None,"nonloop has no seam score")
out=A.refine([normal,flash,normal],1,[5,5,4,4],1)
a=np.asarray(modular.decode(flash));b=np.asarray(modular.decode(out["image"]))
mask=np.zeros((24,24),bool);mask[5:9,5:9]=True
ok(out["changed_pixels"]==16,"localized color correction")
ok(np.array_equal(a[~mask],b[~mask]),"outside rectangle exactly preserved")
ok(np.array_equal(a[...,3],b[...,3]),"alpha exactly preserved")
ok(np.max(np.abs(a.astype(int)-b.astype(int)))<=48,"bounded correction")
ok(A.refine([normal,flash,normal],1,[5,5,4,4],0)["changed_pixels"]==0,"zero strength unchanged")
try:A.refine([normal,flash,normal],0,[5,5,4,4])
except ValueError:ok(True,"nonloop endpoint rejected")
else:ok(False,"nonloop endpoint accepted")
base=np.asarray(modular.decode(normal))
moved=np.asarray(modular.decode(frame(x=7)))
aligned,offset=A.align_neighbor(moved,base)
ok(offset==[-3,0] and np.array_equal(aligned,base),"bounded translation alignment")
ok(np.all(A.shift(base,24,0)==0),"shift does not wrap canvas")
face=Image.fromarray(base.copy())
ImageDraw.Draw(face).rectangle((7,6,10,6),fill=(255,0,0,255))
facial=modular.png_uri(face)
report=A.inspect([normal,facial,normal],False,True)
ok(any(r["region"]=="mouth" and r["warning"] for r in report["regions"]),"approximate mouth change detected")
ok(any("mouth" in r["message"] for r in report["suggestions"]),"regional repair suggestion")
out=A.refine([frame(x=7),flash,frame(x=7)],1,[5,5,4,4],1,False,True)
ok(out["alignment"]==[[-3,0],[-3,0]],"motion-aware neighbor offsets")
ok(np.array_equal(np.asarray(modular.decode(out["image"]))[~mask],a[~mask]),"motion-aware correction preserves outside region")
ok(A.refine([flash,normal,normal],0,[5,5,4,4],1,True,True)["changed_pixels"]==16,"wrapped endpoint correction")
from engine import semantic_parts
from unittest.mock import patch
ids=np.zeros((24,24),int);ids[5:7,7:10]=1
moved_ids=np.zeros_like(ids);moved_ids[10:12,7:10]=1
confidence=np.ones_like(ids,dtype=float)
with patch.object(semantic_parts,"predict_images",return_value=[(ids,confidence,{1:"mouth"}),(moved_ids,confidence,{1:"mouth"})]):
    semantic=A.semantic_report([normal,normal],"unused","mock",subtle=True)
    mouth=next(r for r in semantic["regions"] if r["index"]==1 and r["region"]=="mouth")
    ok(mouth["relative_drift"]==5 and mouth["warning"],"semantic mouth drift detected")
    ok(any(not r["available"] for r in semantic["regions"] if r["region"]=="eyes"),"missing labels not treated as defects")
repairs=A.repair_comparison([normal,flash,normal],1,[5,5,4,4])
ok(len(repairs["candidates"])==3,"three repair strengths")
ok(all(c["after"]["local_flicker"]<c["before"]["local_flicker"] for c in repairs["candidates"]),"measured local flicker reduction")
for c in repairs["candidates"]:
    restored=np.asarray(modular.decode(c["image"]))
    ok(np.array_equal(restored[~mask],a[~mask]) and np.array_equal(restored[...,3],a[...,3]),"candidate preserves outside region and alpha")
done("test_phase74f_animation_quality")
