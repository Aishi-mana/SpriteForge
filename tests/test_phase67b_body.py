from _common import *
from engine import body_base as B,main as M,projects as P,modular
from fastapi import HTTPException
from unittest.mock import patch
for aspect in B.ASPECTS:
    for pose in B.POSES:
        for prop in B.PROPORTIONS:
            p=B.preset(proportions=prop,pose=pose,size=128,aspect=aspect,head_scale=1.2,shoulder_scale=1.2,hip_scale=1.2,leg_scale=1.2,limb_scale=1.2)
            im=B.render(**p);guide=B.describe(p);w,h=im.size
            box=im.getchannel("A").getbbox()
            ok(list(im.size)==guide["size"] and box and box[0]>0 and box[1]>0 and box[2]<w and box[3]<h,"bounded "+aspect+" "+pose+" "+prop)
            ok(all(0<=x<w and 0<=y<h for x,y in guide["joints"].values()),"joint guide within canvas")
            ok(all(im.getpixel((min(w-1,round(x)),min(h-1,round(y))))[3]>0 for x,y in guide["joints"].values()),"guide follows rendered geometry")
a=B.preset(size=256,aspect="portrait",pixel=False)
b=B.preset(size=256,aspect="portrait",head_scale=1.2,pixel=False)
ok(B.render(**a).tobytes()!=B.render(**b).tobytes(),"head adjustment affects actual geometry")
ok(B.describe(a)["joints"]!=B.describe(b)["joints"],"guide follows adjustment")
ok(B.render(**a).tobytes()==B.render(**a).tobytes(),"deterministic geometry")
for key,value in (("aspect","invalid"),("head_scale",1.4),("leg_scale",float("nan"))):
    try:B.preset(**{key:value});ok(False,"reject invalid "+key)
    except ValueError:ok(True,"reject invalid "+key)
res=M.character_body_base(M.BodyBaseParams(**b))
ok(res["size"]==[192,256] and res["preset"]==b and len(res["joints"])==15,"endpoint returns geometry and preset")
root=tmpdir();P.save(root,"base",{"body_base_preset":b,"images":{"bodybase":res["sprite"]}})
ok(P.load(root,"base")["body_base_preset"]==b,"preset persists independently of controls")
P.duplicate(root,"base","copy")
ok(P.load(root,"copy")["body_base_preset"]==b,"preset survives portable project")
P.save(root,"legacy",{})
ok(P.load(root,"legacy")["body_base_preset"] is None,"legacy compatible")
done("test_phase67b_body")
