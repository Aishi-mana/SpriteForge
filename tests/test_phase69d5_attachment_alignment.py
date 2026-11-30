from _common import *
from PIL import Image
from engine import body_binding as B, custom_skeleton as C, modular_binding as M
p=C.validate({"root_head":[.2,.5],"bones":[
    {"id":"torso","name":"Torso","parent":None,"tail":[.5,.5]},
    {"id":"l_shoulder","name":"Shoulder","parent":"torso","tail":[.55,.5],"angle":90},
    {"id":"l_arm_u","name":"Arm","parent":"l_shoulder","tail":[.8,.5]}]})
a=np.zeros((80,80,4),np.uint8);a[37:43,16:40]=[100,120,140,255]
b=np.zeros_like(a);b[37:43,40:64]=[100,120,140,255]
parts={"torso":Image.fromarray(a),"l_arm_u":Image.fromarray(b)}
source=Image.alpha_composite(parts["torso"],parts["l_arm_u"])
mat,_=C.transforms(p,source.size)
patches=list(B.joint_underlay(source,p,mat,np.eye(3),parts,tagged=True))
ok(len(patches)==1,"connector-only rotation produces seam")
child,parent,patch=patches[0]
ok((child,parent)==("l_arm_u","torso") and patch.getbbox() is not None,"seam has correct owners")
# A fully opaque front attachment should be clipped by the same joint patch
# as the body. Use a rigid effect with selective upper-arm occlusion.
overlay=Image.new("RGBA",source.size,(255,0,0,255))
effect={"source":overlay,"spring":None,"relative":None,"pieces":[("torso","image",overlay)],"occlude":["l_arm_u"]}
binding={"body":source,"parts":parts,"behind":[],"front":[("$effect",effect)]}
out=M.deform(p,mat,np.eye(3),0,binding)
mask=np.asarray(patch)[...,3]==255
ok(mask.any() and np.all(np.asarray(out)[mask,0]!=255),"opaque seam occludes front attachment")
p["bones"][1]["angle"]=0
ok(not list(B.joint_underlay(source,p,C.transforms(p,source.size)[0],np.eye(3),parts,tagged=True)),"rest does not generate seams")
done("test_phase69d5_attachment_alignment")
