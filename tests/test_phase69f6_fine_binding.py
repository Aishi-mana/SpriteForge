from _common import *
import numpy as np
from PIL import Image,ImageDraw
from engine import rig, anatomical_cutouts as A
im=Image.new("RGBA",(96,128))
d=ImageDraw.Draw(im)
d.rectangle((30,8,66,116),fill=(160,100,70,255))
d.rectangle((12,42,30,90),fill=(180,120,80,255))
j=rig.autoplace(im)
part=Image.new("RGBA",im.size)
ImageDraw.Draw(part).rectangle((14,66,25,82),fill=(220,130,80,255))
s=[("l_hand","l_arm_l",j["l_wrist"],part,0)]
a,meta=rig.render(im,j,[],"idle",2,pad=20,ss=1,force_hd=True,fine_surfaces=s)
b,_=rig.render(im,j,[],"idle",2,pad=20,ss=1,force_hd=True,fine_surfaces=[(*s[0][:4],45)])
ok(meta["fine_binding"] and len(a)==2,"fine render mode")
ok(not np.array_equal(np.asarray(a[0]),np.asarray(b[0])),"independent hand rotation affects rendered surface")
ok(a[0].getbbox() is not None,"fine surface visible")
profile={"body_key":"a"*64,"joints":j}
binding=A.validate_binding({"signature":A.binding_signature(profile),"angles":{"l_hand":45}})
ok(binding["angles"]["l_hand"]==45,"local angle persists")
ok(A.binding_signature({**profile,"fine_binding":binding})==binding["signature"],"signature excludes binding")
try:A.validate_binding({"signature":binding["signature"],"angles":{"l_hand":100}})
except ValueError:ok(True,"angle limit")
else:ok(False,"angle limit")
done("test_phase69f6_fine_binding")
