from _common import *
import io,json,zipfile
from engine import modular as M, modular_rig as R, artwork_parts as A, reconstructed_parts as P, rig
body,joints,_=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":False,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"]}
clean,body,key,joints,valid,_=R.prepare(recipe)
labels=A.animation_labels(body,joints,clean["rig"])
part="l_arm_u"
original=A.part_image(body,labels,part)
a=np.asarray(original).copy()
ys,xs=np.where((np.asarray(body)[...,3]>0)&(labels!=rig.BONE_IDX[part]))
a[ys[0],xs[0]]=[220,33,55,255]
recipe["rig"]=P.accept(recipe,part,M.png_uri(Image.fromarray(a)))
with zipfile.ZipFile(io.BytesIO(P.bundle(recipe))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok(manifest["body_key"]==key,"bundle identity")
    ok("inferred/"+part+".png" in z.namelist(),"inferred provenance")
    ok("complete/"+part+".png" in z.namelist(),"complete cutout")
    ok("recipe.json" in z.namelist(),"editable recipe")
frames,_=R.render(recipe,"idle",3,softness=50)
ok(len(frames)==3,"reconstructed soft clip renders")
done("test_phase69c3_cutouts")
