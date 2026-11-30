from _common import *
from PIL import Image
from engine import softmesh as S, body_binding as B, custom_skeleton as C
uv=np.array([[[0.,0.],[10.,0.]],[[0.,10.],[10.,10.]]])
bad=uv.copy();bad[1,1]=[-10,-10]
fixed=S.stabilize_correction(uv,uv,bad)
ok(np.all(S.triangle_areas(fixed)>0),"no new inverted triangles")
ok(not np.allclose(fixed,bad),"unsafe correction reduced")
good=uv+[2,3]
ok(np.allclose(S.stabilize_correction(uv,uv,good),good),"safe correction retained")
p=C.validate({"root_head":[.2,.5],"bones":[{"id":"l_arm_u","name":"Upper","parent":None,"tail":[.5,.5]},{"id":"l_arm_l","name":"Lower","parent":"l_arm_u","tail":[.8,.5],"angle":90}]})
a=np.zeros((80,80,4),np.uint8);a[36:44,16:41]=[100,120,140,255]
b=np.zeros_like(a);b[36:44,39:64]=[100,120,140,255]
parts={"l_arm_u":Image.fromarray(a),"l_arm_l":Image.fromarray(b)}
source=Image.alpha_composite(parts["l_arm_u"],parts["l_arm_l"])
mat,_=C.transforms(p,source.size)
patches=list(B.joint_underlay(source,p,mat,np.eye(3),parts))
ok(len(patches)==1 and patches[0].getbbox() is not None,"articulated covered joint gets patch")
ok(patches[0].getchannel("A").histogram()[255]<100,"patch bounded")
ok(not list(B.joint_underlay(source,p,mat,np.eye(3),{"l_arm_l":parts["l_arm_l"]})),"missing neighbor not bridged")
p["bones"][1]["angle"]=0
ok(not list(B.joint_underlay(source,p,C.transforms(p,source.size)[0],np.eye(3),parts)),"rest unaffected")
done("test_phase69d4_joint_seams")
