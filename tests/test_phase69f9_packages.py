from _common import *
import io,json,zipfile
from PIL import Image,ImageDraw
from engine import modular as M, modular_rig as R, anatomical_cutouts as A, modular_production as P, production_package as E
im=Image.new("RGBA",(128,160))
d=ImageDraw.Draw(im)
d.rectangle((48,8,80,35),fill=(180,120,90,255))
d.rectangle((44,35,84,91),fill=(180,120,90,255))
for x in (20,92):d.rectangle((x,53,x+15,105),fill=(180,120,90,255))
for x in (45,68):d.rectangle((x,89,x+15,149),fill=(180,120,90,255))
recipe={"width":128,"height":160,"pixel":False,"layers":[{"name":"Artwork","category":"body","image":M.png_uri(im)}]}
_,_,key,j,_,_=R.prepare(recipe)
recipe["rig"]={"body_key":key,"joints":j}
# Guarantee all fifteen parts have a visible sample using reviewed correction strokes.
_,_,report=A.extract(recipe)
strokes=[]
for i,part in enumerate(report["missing"]):strokes.append([part,50+i*3,20,1])
recipe["rig"],_=A.bind(recipe,strokes,2)
c=P.checkpoint("Hero",[],recipe,{"description":"Hero","image":M.png_uri(im),"pixel":False},True)
entry={"checkpoint":c,"name":"Hero","clips":["idle"],"motion":{"count":2,"pad":20}}
with zipfile.ZipFile(io.BytesIO(E.batch([{**entry,"independent":True},entry]))) as z:
    batch=json.loads(z.read("batch.json"))
    ok(len(batch["characters"])==2,"two independent characters")
    prefix="01_Hero/"
    manifest=json.loads(z.read(prefix+"manifest.json"))
    ok(all(prefix+x in z.namelist() for x in ["identity.png","character.png","recipe.json","rig.json","checkpoint.json","anatomy/manifest.json"]),"core files")
    a=json.loads(z.read(prefix+"anatomy/manifest.json"))
    ok(len(a["parts"])==15 and all(prefix+"anatomy/"+p["file"] in z.namelist() for p in a["parts"]),"15 reviewed cutouts")
    ok(all(prefix+l["registered"] in z.namelist() for l in manifest["layers"]),"registered layer files")
    ok(len(manifest["animations"][0]["frames"])==2,"animation frames")
    streams=manifest["animations"][0]["independent"]
    ok(len(streams)==15 and all(len(v)==2 for v in streams.values()),"15 synchronized independent streams")
    ok(all(prefix+file in z.namelist() for files in streams.values() for file in files),"independent frame files exist")
    # Verify actual decoded PNG registration, not just manifest paths.
    ok(z.testzip() is None,"archive CRC integrity")
    for row in batch["characters"]:
        base=row["manifest"].rsplit("/",1)[0]+"/"
        m=json.loads(z.read(row["manifest"]))
        for clip in m["animations"]:
            files=clip["frames"]+[f for stream in clip["independent"].values() for f in stream]
            for file in files:
                with Image.open(io.BytesIO(z.read(base+file))) as frame:
                    frame.load()
                    ok(frame.mode=="RGBA" and list(frame.size)==list(clip["size"]),"registered RGBA frame: "+file)
            ok(all(len(s)==len(clip["frames"]) for s in clip["independent"].values()),"shared frame counts")
        for layer in m["layers"]:
            with Image.open(io.BytesIO(z.read(base+layer["registered"]))) as registered:
                registered.load()
                ok(registered.mode=="RGBA" and list(registered.size)==m["canvas"],"registered layer canvas")

try:E.batch([{**entry,"checkpoint":{**c,"groups":["hair"]}}])
except ValueError:ok(True,"missing required appearance rejected")
else:ok(False,"missing required appearance rejected")
done("test_phase69f9_packages")
