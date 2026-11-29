from _common import *
from engine import body_base as B,body_binding as D,body_parts as S,custom_skeleton as C,custom_timeline as T,modular as M,main,projects as P
from fastapi import HTTPException
import copy,numpy as np
for view,pose,pixel in (("front","a_pose",True),("back","t_pose",False),("side","neutral",True),("three_quarter","a_pose",False)):
    p=B.preset(size=128,aspect="tall",view=view,pose=pose,pixel=pixel)
    im=B.render(**p);uri=M.png_uri(im)
    d=D.bind(uri,p);profile=d["profile"]
    ok(len(profile["bones"])==20 and len(d["bindings"])==14,"shared connected rig and all 14 assignments")
    mats,segments=C.transforms(profile,im.size)
    guide=B.describe(p)
    for part in S.PARTS:
        ok(np.allclose(segments[part][0],guide["joints"][S.JOINTS[part]],atol=.001),"registered pivot "+part)
    rest,_=C.render(uri,profile,0)
    ok(rest.tobytes()==im.tobytes(),"exact original at rest")
    moving=copy.deepcopy(profile)
    next(b for b in moving["bones"] if b["id"]=="l_arm_u")["angle"]=35
    changed,points=C.render(uri,moving,16)
    ok(changed.size==(im.width+32,im.height+32) and changed.getbbox() is not None,"posed registered cutouts")
    mm,_=C.transforms(moving,im.size)
    ok(not np.allclose(mm["l_hand"],np.eye(3)) and np.allclose(mm["r_hand"],np.eye(3)),"parent rotation inherited only by its subtree")
    ok(not np.allclose(points["l_hand"][0],segments["l_hand"][0]+16),"hand joint follows upper arm")
p=B.preset(size=64);im=B.render(**p);uri=M.png_uri(im)
profile=main.character_body_binding({"image":uri,"preset":p})["profile"]
profile["timeline"]={"count":3,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":2,"angle":40}]}}
frames,meta=T.render(uri,profile,0)
ok(len(frames)==3 and frames[0].tobytes()==im.tobytes() and frames[-1].tobytes()!=frames[0].tobytes(),"existing custom timeline uses cutout binding")
root=tmpdir();P.save(root,"bound",{"custom_skeleton":profile,"images":{"customrig":uri}})
loaded=P.load(root,"bound")
ok(loaded["custom_skeleton"]["body_template"]==p,"binding persists in existing project profile")
rest,_=C.render(loaded["images"]["customrig"],loaded["custom_skeleton"],0)
ok(rest.tobytes()==im.tobytes(),"reopened project retains exact rest image")
bad=copy.deepcopy(profile);bad["bones"][0]["tail"][0]+=.01
for candidate in (bad,{**profile,"skin":{"mode":"weighted"}}):
    try:C.validate(candidate);ok(False,"reject incompatible geometry or skin")
    except ValueError:ok(True,"reject incompatible geometry or skin")
im.putpixel((0,0),(255,0,0,255))
try:main.character_body_binding({"image":M.png_uri(im),"preset":p});ok(False,"reject edited source")
except HTTPException as e:ok(e.status_code==400,"reject edited source")
try:C.render(M.png_uri(im),profile,0);ok(False,"reject stale source on pose")
except ValueError:ok(True,"reject stale source on pose")
done("test_phase67d_binding")
