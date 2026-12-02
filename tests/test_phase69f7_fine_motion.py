from _common import *
from PIL import Image,ImageDraw
import numpy as np
from engine import rig, anatomical_cutouts as A
keys=A.validate_tracks({"idle":{"l_hand":[[.75,-30],[.25,30]]}})["idle"]["l_hand"]
ok(keys[0][0]==.25,"keys sorted")
ok(abs(rig.fine_angle(keys,0,True))<1e-6,"cyclic wrap interpolates")
ok(abs(rig.fine_angle(keys,.5,True))<1e-6,"interior eased interpolation")
ok(rig.fine_angle(keys,0,False)==30,"one shot clamps start")
ok(rig.fine_angle([],0,True,12)==12,"static fallback")
try:A.validate_tracks({"idle":{"l_hand":[[0,1],[0,2]]}})
except ValueError:ok(True,"duplicate phase rejected")
else:ok(False,"duplicate phase rejected")
im=Image.new("RGBA",(96,128))
ImageDraw.Draw(im).rectangle((20,10,76,118),fill=(180,120,90,255))
j=rig.autoplace(im)
part=Image.new("RGBA",im.size)
x,y=map(int,j["l_wrist"])
ImageDraw.Draw(part).rectangle((x-3,y,x+3,y+15),fill=(200,140,90,255))
surfaces=[("l_hand","l_arm_l",j["l_wrist"],part,0)]
a,_=rig.render(im,j,[],"idle",4,pad=20,ss=1,force_hd=True,fine_surfaces=surfaces)
b,_=rig.render(im,j,[],"idle",4,pad=20,ss=1,force_hd=True,fine_surfaces=surfaces,fine_tracks={"l_hand":[[0,0],[.5,45]]})
ok(not np.array_equal(np.asarray(a[2]),np.asarray(b[2])),"track changes rendered hand")
c,_=rig.render(im,j,[],"idle",4,pad=20,ss=1,force_hd=True,fine_surfaces=surfaces,fine_seam=4)
ok(np.count_nonzero(np.asarray(c[0])[...,3])>np.count_nonzero(np.asarray(a[0])[...,3]),"joint seam underlay extends coverage")
done("test_phase69f7_fine_motion")
