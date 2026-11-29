from _common import *
from engine import modular as M, body_base as B, modular_binding as MB, custom_skeleton as C, custom_timeline as T, projects as P
from PIL import Image,ImageDraw
import numpy as np,copy
p=B.preset(size=128);body=B.render(**p);j=B.describe(p)["joints"]
def layer(name,cat,im,attach="auto",motion=None,depth="front",bones=None):
    return dict(name=name,category=cat,image=M.png_uri(im),attachment=attach,motion=motion or {"mode":"rigid"},occlusion={"depth":depth,"bones":bones or []})
def rect(box,c):
    im=Image.new("RGBA",body.size);ImageDraw.Draw(im).rectangle(tuple(map(round,box)),fill=c);return im
hair=rect((12,18,25,85),(230,30,140,255))
arm=j["l_elbow"];cloth=rect((arm[0]-9,arm[1]-20,arm[0]+9,arm[1]+22),(30,200,110,255))
cover=rect((0,0,127,127),(100,40,230,255))
recipe={"width":128,"height":128,"pixel":True,"layers":[layer("body","body",body),layer("hair","hair_front",hair,"head",{"mode":"spring","preset":"hair","segments":4}),layer("cloth","outfit",cloth,"auto",{"mode":"soft","softness":80}),layer("weighted","outfit",cloth,"auto",{"mode":"weighted","weights":{"bone_a":"l_arm_u","bone_b":"l_arm_l","base":.5}})]}
d=MB.bind(recipe,p);profile=d["profile"]
profile["timeline"]={"count":6,"loop":True,"tracks":{"head":[{"frame":0,"angle":0},{"frame":2,"angle":55},{"frame":5,"angle":0}],"l_arm_l":[{"frame":0,"angle":0},{"frame":3,"angle":65},{"frame":5,"angle":0}]}}
clean=C.validate(profile);binding=MB.prepare(M.decode(d["source"]),clean)
fx=MB.effects(binding)
ok(len(fx)==3 and fx[0]["spring"]["nseg"]==4,"spring geometry and all effect modes prepared")
ok(any(kind=="mesh" for _,kind,_ in fx[1]["pieces"]),"soft elbow garment mesh")
ok(any(kind=="mesh" for _,kind,_ in fx[2]["pieces"]) and MB.mesh_triangles(binding)>0,"manual weighted mesh")
MB.prepare_clip(binding,clean)
ok(fx[0]["relative"].shape==(6,4) and np.any(np.abs(fx[0]["relative"])>.1),"spring responds to keyed motion")
frames,meta=T.render(d["source"],profile,12)
single,_=T.render(d["source"],profile,12,frame=3)
ok(single[0].tobytes()==frames[3].tobytes(),"single frame matches full simulation")
again,_=T.render(d["source"],profile,12)
ok(all(a.tobytes()==b.tobytes() for a,b in zip(frames,again)),"deterministic spring timeline")
pose,_=C.render(d["source"],profile,0)
ok(pose.tobytes()==M.render(recipe).tobytes(),"static rest exact without masks")
# Isolated body-bone masking must reveal body while preserving other pixels.
masked={"width":128,"height":128,"pixel":True,"layers":[layer("body","body",body),layer("cover","accessory",cover,"torso",bones=["l_arm_l"])]}
m=MB.bind(masked,p)
pose,_=C.render(m["source"],m["profile"],0)
x,y=map(round,j["l_wrist"])
ok(pose.getpixel((x,y))!=cover.getpixel((x,y)) and pose.getpixel((0,0))==cover.getpixel((0,0)),"forearm/hand occlusion applies even at rest")
m["profile"]["timeline"]={"count":2,"loop":False,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":1,"angle":30}]}}
masked_frames,_=T.render(m["source"],m["profile"],12)
ok(masked_frames[0].tobytes()!=masked_frames[1].tobytes(),"occlusion follows animated body")
# Degenerate spring geometry remains a rigid attachment.
tiny=rect((12,18,12,18),(230,30,140,255))
small=MB.bind({**recipe,"layers":[recipe["layers"][0],layer("tiny","hair_front",tiny,"head",{"mode":"spring"})]},p)
small_fx=MB.effects(MB.prepare(M.decode(small["source"]),small["profile"]))[0]
ok(small_fx["spring"] is None and len(small_fx["pieces"])==1,"tiny spring rigid fallback")
before=copy.deepcopy(recipe)
root=tmpdir();P.save(root,"secondary",{"modular":recipe,"custom_skeleton":profile,"images":{"customrig":d["source"]}})
loaded=P.load(root,"secondary")
ok(loaded["custom_skeleton"]["modular_recipe"]["layers"][1]["motion"]["mode"]=="spring" and recipe==before,"motion settings persisted and source unchanged")
done("test_phase67j_secondary")
