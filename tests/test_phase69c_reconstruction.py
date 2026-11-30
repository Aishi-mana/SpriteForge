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
original=A.part_image(body,labels,part)
a=np.asarray(original).copy()
ys,xs=np.where((np.asarray(body)[...,3]>0)&(labels!=rig.BONE_IDX[part]))
y,x=int(ys[0]),int(xs[0])
a[y,x]=[220,33,55,255]
recipe["rig"]=P.accept(recipe,part,M.png_uri(Image.fromarray(a)))
ok(part in recipe["rig"]["reconstructed_parts"],"approved patch persisted")
complete=P.complete(body,labels,recipe["rig"])[part]
ok(np.array_equal(np.asarray(complete)[y,x],a[y,x]),"hidden pixel included")
visible=np.asarray(original)[...,3]>0
ok(np.array_equal(np.asarray(complete)[visible],np.asarray(original)[visible]),"original visible pixels exact")
frames,_=R.render(recipe,"idle",3)
ok(len(frames)==3,"standard rig consumes reconstruction")
done("test_phase69c_reconstruction")
