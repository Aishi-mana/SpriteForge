from _common import *
from PIL import Image, ImageDraw
from engine import isometric_layout as L,isometric_production as P,isometric_map as M,modular
import copy
ground=modular.png_uri(Image.new("RGBA",(32,32),(70,140,80,255)))
path=modular.png_uri(Image.new("RGBA",(32,32),(160,130,90,255)))
im=Image.new("RGBA",(32,48));ImageDraw.Draw(im).rectangle((8,4,23,43),fill=(40,90,50,255))
tree=modular.png_uri(im)
kit=P.plan(dict(theme="Forest village",tasks=["ground","path","tree"],tw=64,th=32,style="anime"))
for t,img in zip(kit["tasks"],[ground,path,tree]):t.update(image=img,seed=42)
w,h=12,10
doc=dict(format="spriteforge-map",version=5,projection="isometric",width=w,height=h,tile_width=64,tile_height=32,tiles=[],cells=[-1]*(w*h),collision=[False]*(w*h))
original=copy.deepcopy(doc)
for mode in ("trail","crossroads","village"):
    body=dict(map=doc,kit=kit,seed=5,density=40,composition=mode)
    a=L.propose(body);b=L.propose(body)
    ok(a==b and doc==original,"deterministic non-destructive proposal")
    d=M.validate(a["map"]);pathset=set(a["path"]);seen={min(pathset)};queue=list(seen)
    while queue:
        i=queue.pop()
        for x,y in ((i%w+1,i//w),(i%w-1,i//w),(i%w,i//w+1),(i%w,i//w-1)):
            j=y*w+x
            if 0<=x<w and 0<=y<h and j in pathset and j not in seen:seen.add(j);queue.append(j)
    ok(seen==pathset,"connected paths")
    ok(all(not d["collision"][i] for i in pathset),"paths stay walkable")
    ok(a["objects"]>0 and all(p["y"]*w+p["x"] not in pathset for p in d["props"]),"objects avoid paths")
done("test_phase71b_layout")
