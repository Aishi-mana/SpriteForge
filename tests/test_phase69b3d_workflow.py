from _common import *
from engine import face_generation as F, modular as M
body,joints,_=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":True,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=F.suggest(recipe)
ok(set(d["regions"])=={"clean_face","eyebrows","eyes","mouth","details"},"all face regions suggested")
for x,y,rw,rh in d["regions"].values():
    ok(0<=x<w and 0<=y<h and 1<=rw<=w-x and 1<=rh<=h-y,"region within canvas")
im=Image.new("RGBA",(32,32),(100,100,100,255))
ids=np.zeros((32,32),np.uint8);ids[5:8,7:12]=1
parts=F.cutouts(im,ids,np.ones_like(ids,dtype=float),{0:"skin",1:"eye"},padding=0)
ok(parts["eyes"]["region"]==[7,5,5,3],"parser returns exact region")
done("test_phase69b3d_workflow")
