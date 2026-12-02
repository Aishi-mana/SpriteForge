from _common import *
import numpy as np
from PIL import Image,ImageDraw
from engine import rig, softmesh, modular_rig, fine_motion_quality as Q
im=Image.new("RGBA",(64,64))
ImageDraw.Draw(im).rectangle((20,20,35,45),fill=(200,120,90,255))
mesh=rig.fine_flex_mesh(np.asarray(im),(27,21),12,True)
tex,uv,weight,origin=mesh
ok(weight.min()<.1 and weight.max()==1,"local flex transitions to rigid")
a=np.eye(3);b=rig._rot(27,21,40)
out=softmesh.deform(mesh,a,b,0,1,im.size,True,pivot=(27,21))
ok(out.getbbox() is not None,"flex rasterized")
clean={"layers":[{"category":"body"},{"category":"accessory","visible":True,"opacity":100,"slot":"right_hand","attachment":"r_arm_l","motion":{"mode":"rigid"}},{"category":"accessory","visible":True,"opacity":100,"slot":"right_hand","attachment":"torso","motion":{"mode":"rigid"}}]}
ok(modular_rig.fine_equipment_map(clean)=={0:"r_hand"},"only compatible explicit equipment follows joint")
empty=Image.new("RGBA",im.size)
edge=Image.new("RGBA",im.size);ImageDraw.Draw(edge).rectangle((0,0,10,10),fill="red")
q=Q.inspect([im,empty,edge],{},True)
ok(any(x["kind"]=="empty" for x in q["issues"]),"empty frame diagnostic")
ok(any(x["kind"]=="canvas_edge" for x in q["issues"]),"clipping diagnostic")
ok(q["loop_change"] is not None,"loop diagnostic")
done("test_phase69f7_deformation_quality")
