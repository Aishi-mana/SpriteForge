from _common import *
from PIL import Image
from engine import body_base as B, modular as M, modular_binding as MB, expression_motion as E, custom_timeline as T, face_layers as F
preset=B.preset()
body=B.render(**preset)
w,h=body.size
overlay=M.png_uri(Image.new("RGBA",(2,2),(10,20,30,255)))
def face(name,visible):
    return {"id":("a" if visible else "b")*32,"name":name,"category":"other","image":overlay,"attachment":"head","visible":visible,"occlusion":{"depth":"front"},"face":{"role":"eyes","keys":{} if visible else {"custom":[[0,False]]}}}
recipe={"width":w,"height":h,"pixel":preset["pixel"],"layers":[{"name":"Body","category":"body","image":M.png_uri(body)},face("open_eyes",True),face("closed_eyes",False),{"name":"Hair","category":"hair_front","image":overlay,"attachment":"head"}]}
p=MB.bind(recipe,preset)["profile"]
p["timeline"]={"name":"idle","count":12,"fps":12,"loop":True,"tracks":{}}
before=M.render(p["modular_recipe"]).tobytes()
d=E.generate(p,"blink",{"eyes":"b"*32},True)
q=d["profile"]
ok(q["timeline"]==p["timeline"],"timeline preserved")
ok(M.render(q["modular_recipe"]).tobytes()==before,"rest artwork preserved")
layers={l["name"]:l for l in q["modular_recipe"]["layers"]}
ok(F.active(layers["closed_eyes"]["face"],"custom",6,False),"closed at blink")
ok(not F.active(layers["open_eyes"]["face"],"custom",6,True),"open eyes hidden at blink")
ok(F.active(layers["open_eyes"]["face"],"custom",11,True),"restored eyes")
ok(layers["Hair"]["motion"]["mode"]=="spring","hair spring enabled")
ok(p["modular_recipe"]["layers"][-1]["motion"]["mode"]=="rigid","original unchanged")
done("test_phase69e5_expression_motion")
