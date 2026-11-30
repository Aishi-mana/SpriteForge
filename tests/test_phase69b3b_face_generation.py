from _common import *
from engine import face_generation as F, modular as M
body=Image.new("RGBA",(32,32));body.paste((120,80,60,255),(4,4,28,28))
ids=np.zeros((32,32),np.uint8);ids[8:10,8:12]=1;ids[12:14,8:12]=2;ids[18:20,12:20]=3
scores=np.ones_like(ids,dtype=float)
parts=F.cutouts(body,ids,scores,{0:"skin",1:"l_brow",2:"l_eye",3:"upper_lip"},padding=0)
ok(set(parts)=={"eyebrows","eyes","mouth"},"recognized facial features")
ok(parts["eyes"]["pixels"]==8,"exact eye mask")
mask=F.region_mask(body,[8,8,8,8])
def fake(*args,**kwargs):return Image.new("RGB",args[6].size,(210,30,90))
patch,_=F.candidate(body,mask,False,fake,"ckpt","",1,"loras","prompt","",.55,20,5,0,64,art_style="custom")
a=np.asarray(patch)
ok(not np.any(a[~mask]) and np.all(a[mask,3]==255),"candidate restricted to selected visible region")
ok(np.asarray(body)[8,8,0]==120,"source remains unchanged")
done("test_phase69b3b_face_generation")
