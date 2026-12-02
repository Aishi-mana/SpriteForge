from _common import *
import io,json,zipfile
import numpy as np
from PIL import Image,ImageDraw
from engine import anatomical_cutouts as A, modular as M, modular_rig as R
im=Image.new("RGBA",(128,160))
d=ImageDraw.Draw(im)
d.rectangle((48,8,80,35),fill=(180,120,90,255))
d.rectangle((44,35,84,91),fill=(180,120,90,255))
for x in (20,92):
    d.rectangle((x,53,x+15,105),fill=(180,120,90,255))
for x in (45,68):
    d.rectangle((x,89,x+15,149),fill=(180,120,90,255))
recipe={"width":128,"height":160,"pixel":False,"layers":[{"name":"Artwork","category":"body","image":M.png_uri(im)}]}
_,_,key,j,_,_=R.prepare(recipe)
recipe["rig"]={"body_key":key,"joints":j}
body,images,m=A.extract(recipe)
ok(len(images)==15 and "waist" in images,"complete anatomy manifest")
source=np.asarray(body)
stack=np.stack([np.asarray(v) for v in images.values()])
ok(np.array_equal((stack[...,3]>0).sum(axis=0),source[...,3]>0),"exclusive foreground coverage")
ok(np.array_equal(stack.sum(axis=0)[source[...,3]>0],source[source[...,3]>0]),"source foreground unchanged")
ok(all(v.size==body.size for v in images.values()),"registered full canvas")
_,edited,report=A.extract(recipe,[["waist",60,20,2]])
ok(np.asarray(edited["waist"])[20,60,3]==255,"fine correction")
ok(report["strokes"]==[["waist",60,20,2]],"correction provenance")
with zipfile.ZipFile(io.BytesIO(A.bundle(recipe))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok(len(manifest["parts"])==15 and all(p["file"] in z.namelist() for p in manifest["parts"]),"registered PNG package")
    ok(all(len(p["pivot"])==2 and p["offset"]==[0,0] for p in manifest["parts"]),"pivot metadata")
done("test_phase69f3_anatomical_cutouts")
