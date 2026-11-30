"""68F arbitrary artwork custom snapshot and directional retarget."""
from _common import *
from engine import modular as M, modular_rig as R, modular_binding as B, modular_directions as D, custom_skeleton as C, custom_timeline as T
from PIL import Image
body,joints,ovr=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":True,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"],"part_strokes":[["hair",w//2,h//8,4]]}
bound=B.bind(recipe,None)
p=bound["profile"]
ok("body_template" not in p and "modular_recipe" in p,"artwork snapshot without template")
rest,_=C.render(bound["source"],p,0)
ok(rest.tobytes()==M.render(recipe).tobytes(),"exact assembled rest")
p["timeline"]={"count":3,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":2,"angle":45}]}}
frames,meta=T.render(bound["source"],p,8)
ok(len(frames)==3 and frames[0].tobytes()!=frames[-1].tobytes(),"artwork custom timeline")
collection=D.capture(None,recipe,None,"front")
collection=D.capture(collection,recipe,None,"side")
ok(D.open_view(collection,"side")["recipe"]["rig"]==recipe["rig"],"direction preserves fitted binding")
m=D.motion(collection,"side",{**p,"artwork_size":[w,h]})
ok(m["profile"]["timeline"]["tracks"]["l_arm_u"][-1]["angle"]==45,"local motion reuse")
try:D.open_view(collection,"back");ok(False,"empty artwork slot")
except ValueError:ok(True,"empty artwork slot needs artwork")
done("test_phase68f_artwork")
