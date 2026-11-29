from _common import *
from engine import modular as M,modular_seams as S,custom_cleanup as A,modular_binding as MB,body_base as B,custom_timeline as T,main
from PIL import Image,ImageDraw
from fastapi import HTTPException
import numpy as np,copy
# Deliberately introduce a color seam and narrow gap near one elbow.
im=Image.new("RGBA",(64,64));d=ImageDraw.Draw(im)
d.rectangle((8,18,27,42),fill=(100,30,30,255))
d.rectangle((29,18,48,42),fill=(30,120,180,255))
d.rectangle((14,22,20,38),fill=(180,100,100,255))
points={"l_arm_l":[[27,30],[42,30]],"r_leg_l":[[52,52],[58,58]]}
opts=A.settings({"mode":"seams","target":"elbows","radius":15})
locked,rows=S.analyze(im,points,opts)
alpha=np.asarray(im)[...,3]>0
ok(locked.any() and np.all(alpha[locked]) and rows[0]["bone"]=="l_arm_l","focused seam and locked alpha")
open_opts={**opts,"alpha_lock":False}
unlocked,_=S.analyze(im,points,open_opts)
ok(np.any(unlocked&~alpha) and np.all(unlocked[locked]),"small gap repair optional")
ok(not S.analyze(im,points,{**opts,"target":"knees"})[0].any(),"unrelated region excluded")
mask=A.mask_for(im,points,{**opts,"mode":"seams_brush","strokes":[[.7,.5,.04]]})
ok(mask.sum()>=locked.sum(),"brush extends seam suggestion")
def fake(*args,**kw):return Image.new("RGB",args[6].size,(39,80,200))
out,info=A.cleanup(im,locked,opts,fake,"x","",1,"l","repair","",.35,20,5,1,512,True,"pixel")
ok(np.array_equal(np.asarray(im)[~locked],np.asarray(out)[~locked]) and np.array_equal(np.asarray(im)[...,3],np.asarray(out)[...,3]),"AI repair preserves unmasked pixels and alpha")
p=B.preset(size=64);base=B.render(**p)
shirt=Image.new("RGBA",base.size);ImageDraw.Draw(shirt).rectangle((15,17,48,35),fill=(20,80,160,255))
recipe={"width":64,"height":64,"pixel":True,"layers":[{"name":"base","category":"body","image":M.png_uri(base)},{"name":"shirt","category":"outfit","image":M.png_uri(shirt),"attachment":"torso"}]}
bound=MB.bind(recipe,p);profile=bound["profile"];profile["timeline"]={"count":3,"tracks":{"l_arm_u":[{"frame":0,"angle":0},{"frame":2,"angle":40}]}}
body={"image":bound["source"],"profile":profile,"padding":8,"frame":1,"mask":{"mode":"seams","target":"all","radius":12}}
before=copy.deepcopy(body)
data=main.custom_cleanup_mask(body)
ok(data["pixels"]>0 and data["seam_suggestions"] and body==before,"modular mask API non-destructive")
frames,meta=T.render(bound["source"],profile,8)
ok(data["fingerprint"]==meta["fingerprint"] and M.decode(data["original"]).tobytes()==frames[1].tobytes(),"same rendered frame provenance")
try:main.custom_cleanup_mask({**body,"fingerprint":"0"*64});ok(False,"stale seam")
except HTTPException:ok(True,"stale seam rejected")
try:A.settings({"mode":"seams","target":"unknown"});ok(False,"unknown target")
except ValueError:ok(True,"unknown target rejected")
# Accepted seam corrections retain the existing frame-specific export contract.
frame,actual,settings,prepared=A.prepare(body)
fixed,_=A.cleanup(frame,actual,settings,fake,"x","",1,"l","repair","",.35,20,5,1,512,True,"pixel")
accepted={"fingerprint":prepared["fingerprint"],"frames":{"1":M.png_uri(fixed)}}
mixed=A.apply(frames,meta,accepted)
ok(mixed[0].tobytes()==frames[0].tobytes() and mixed[1].tobytes()==fixed.tobytes() and mixed[2].tobytes()==frames[2].tobytes(),"only reviewed frame corrected for export")
try:A.prepare({**body,"profile":{k:v for k,v in profile.items() if k!="modular_recipe"},"image":M.png_uri(base)});ok(False,"nonmodular seam mode")
except ValueError:ok(True,"nonmodular seam mode rejected")
done("test_phase67l_seams")
