from _common import *
from engine import modular as M, modular_rig as R, artwork_parts as A, reconstructed_parts as P, rig
body,joints,_=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":False,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"]}
clean,body,key,joints,valid,_=R.prepare(recipe)
labels=A.animation_labels(body,joints,clean["rig"])
part="head"
hints=P.suggest(recipe,part)
ok(hints["body_key"]==key,"suggestions belong to body")
for hint in hints["suggestions"]:
    x,y,rw,rh=hint["region"]
    ok(0<=x<w and 0<=y<h and 1<=rw<=w-x and 1<=rh<=h-y,"bounded overlap hint")
original=A.part_image(body,labels,part)
ys,xs=np.where((np.asarray(body)[...,3]>0)&(labels!=rig.BONE_IDX[part]))
for y,x in zip(ys[:2],xs[:2]):
    a=np.asarray(original).copy();a[y,x]=[220,33,55,255]
    recipe["rig"]=P.accept(recipe,part,M.png_uri(Image.fromarray(a)),1)
patch=M.decode(recipe["rig"]["reconstructed_parts"][part])
ok(np.count_nonzero(np.asarray(patch)[...,3])==2,"multiple approved patches accumulate")
ok(np.asarray(patch)[ys[0],xs[0],3]<255,"inward feather")
frames,_=R.render(recipe,"idle",3,softness=50)
ok(len(frames)==3,"hybrid soft and reconstructed clip renders")
done("test_phase69c2_refinement")
