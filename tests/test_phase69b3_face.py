from _common import *
from engine import modular as M,modular_rig as R,face_layers as F
body,joints,_=synth_sprite()
w,h=body.size
eyes=Image.new("RGBA",(w,h));eyes.paste((251,2,199,255),(17,5,23,9))
recipe={"width":w,"height":h,"pixel":False,"layers":[{"category":"body","image":M.png_uri(body)},{"category":"other","image":M.png_uri(eyes),"attachment":"head","occlusion":{"depth":"front"},"visible":False,"face":{"role":"eyes","keys":{"idle":[[0,False],[1,True],[2,False]]}}}]}
clean,_=M.validate(recipe)
ok(clean["layers"][1]["face"]["role"]=="eyes","facial role persisted")
ok(F.active(clean["layers"][1]["face"],"idle",1,False),"stepped visibility")
seen={}
def sink(i,f,im):
    if i==0:seen[f]=bool(im.getchannel("A").getbbox())
R.render(recipe,"idle",3,layer_sink=sink)
ok(seen=={0:False,1:True,2:False},"head-bound track renders blank inactive frames")
done("test_phase69b3_face")
