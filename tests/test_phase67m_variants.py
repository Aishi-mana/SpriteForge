"""Phase 67M: independent outfit batches, compatibility, bounded exports."""
from _common import *
from engine import modular as M, equipment_presets as E, modular_variants as V
import copy, io, json, zipfile
body=M.png_uri(Image.new("RGBA",(16,16),(220,120,80,255)))
red=M.png_uri(Image.new("RGBA",(4,4),(255,0,0,255)))
blue=M.png_uri(Image.new("RGBA",(4,4),(0,0,255,255)))
r={"width":32,"height":32,"layers":[
    {"name":"Body","category":"body","image":body,"x":8,"y":8},
    {"name":"Red","category":"outfit","image":red,"id":"a"*32,"x":8,"y":8},
    {"name":"Blue","category":"outfit","image":blue,"id":"b"*32,"x":8,"y":8,"visible":False}]}
r=E.capture(r,"Red")
r["layers"][1]["visible"]=False
r["layers"][2]["visible"]=True
r=E.capture(r,"Blue")
before=copy.deepcopy(r)
rows=V.preview(r,["Red","Blue","Missing"])
ok([v["compatible"] for v in rows]==[True,True,False],"independent compatibility results")
ok(M.decode(rows[0]["preview"]).getpixel((8,8))==(255,0,0,255),"red preview")
ok(M.decode(rows[1]["preview"]).getpixel((8,8))==(0,0,255,255),"blue preview")
with zipfile.ZipFile(io.BytesIO(V.bundle(r,["Red","Blue"]))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok([v["name"] for v in manifest["variants"]]==["Red","Blue"],"ordered manifest")
    for v in manifest["variants"]:
        recipe=json.loads(z.read(v["recipe"]))
        ok(len(recipe["layers"])==2,"portable variant retains body and selected equipment")
        im=Image.open(io.BytesIO(z.read(v["sprite"])))
        ok(M.render(recipe).tobytes()==im.tobytes(),"recipe matches exported sprite")
ok(r==before,"source unchanged")
# Mock render to verify identical settings and frame metadata without GPU or deformation.
original=V.modular_rig.render
calls=[]
def fake(recipe,*args,**kwargs):
    calls.append((recipe,args,kwargs))
    return [M.render(recipe)]*args[1],{"size":[32,32],"pivot":[16,30]}
try:
    V.modular_rig.render=fake
    with zipfile.ZipFile(io.BytesIO(V.bundle(r,["Red","Blue"],{"anim":"idle","count":2,"fps":12}))) as z:
        manifest=json.loads(z.read("manifest.json"))
        ok(all(v["animation"]["fps"]==12 and len(v["animation"]["frames"])==2 for v in manifest["variants"]),"shared timing")
        ok(all(f in z.namelist() for v in manifest["variants"] for f in v["animation"]["frames"]),"frame files present")
        ok(calls[0][1:]==calls[1][1:],"identical motion options")
finally:V.modular_rig.render=original
for names,motion in [(["Red","Red"],None),(["Missing"],None),(["Red","Blue"],{"count":33})]:
    try:V.bundle(r,names,motion);ok(False,"invalid batch rejected")
    except ValueError:ok(True,"invalid batch rejected")
r["layers"][0]["x"]+=1
ok(not V.preview(r,["Red"])[0]["compatible"],"changed body invalidates saved preset")
done("test_phase67m_variants")
