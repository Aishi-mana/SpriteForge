from _common import *
from engine import modular as M, modular_rig as R, anatomy_fit as F, rig
body,joints,_=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":False,"layers":[{"category":"body","image":M.png_uri(body)}]}
original=R.describe(recipe)
d=F.suggest(recipe)
ok(d["body_key"]==original["body_key"],"proposal retains body identity")
ok(set(d["joints"])==set(rig.JOINTS),"all joints proposed")
ok(len(d["report"])==len(rig.JOINTS),"review report complete")
ok(all(0<=x<=w and 0<=y<=h for x,y in d["joints"].values()),"joint bounds")
ok("rig" not in recipe,"proposal does not mutate recipe")
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"]}
frames,_=R.render(recipe,"walk",3,softness=50)
ok(len(frames)==3,"refined joints feed existing soft skinning")
done("test_phase69d_anatomy_fit")
