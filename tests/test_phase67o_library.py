"""Phase 67O: library snapshots, shared validation, and saved-character export."""
from _common import *
from engine import modular as M, equipment_presets as E, modular_variants as V, asset_library as L
import copy
body,joints,_=synth_sprite()
w,h=body.size
hat=Image.new("RGBA",(w,h));hat.paste((255,0,0,255),(16,0,24,6))
r={"width":w,"height":h,"layers":[{"name":"Body","category":"body","image":M.png_uri(body)},
 {"name":"Hat","category":"accessory","id":"a"*32,"attachment":"head","slot":"headwear","image":M.png_uri(hat)}]}
r=E.capture(r,"Hat")
r["layers"][1]["visible"]=False
r=E.capture(r,"Plain")
before=copy.deepcopy(r)
original=M.validate
calls=[]
def counted(recipe):
    calls.append(1)
    return original(recipe)
try:
    M.validate=counted
    rows=V.preview(r,["Hat","Plain"])
    ok(len(calls)==1 and all(v["compatible"] for v in rows),"batch decodes recipe once")
finally:M.validate=original
ok(r==before,"preview leaves source unchanged")
root=tmpdir()
parent=L.save(root,{"kind":"character","name":"Hero","recipe":r})
variant=L.save_outfit(root,{"recipe":r,"outfit":"Hat","name":"Hero hat","parent_id":parent["id"],"relation":"outfit"})
saved=L.load(root,variant["id"])["payload"]["recipe"]
ok(len(saved["layers"])==2 and saved["layers"][1]["visible"],"outfit saved independently")
ok(L.load(root,parent["id"])["payload"]["recipe"]==M.validate(r)[0],"parent unchanged")
ok(L.relationships(root,variant["id"])["parent"]["id"]==parent["id"],"optional provenance")
plain=L.save_outfit(root,{"recipe":r,"outfit":"Plain","name":"Plain"})
ok(len(L.apply(root,plain["id"],None)["layers"])==1,"plain variant restores")
d=L.export_game(root,parent["id"],["idle"],{"count":2,"fps":8})
ok((Path(d["dir"])/"package.json").is_file(),"saved character exports game package")
ok(L.integrity(root)["verified"]==3,"all snapshots integrity verified")
try:L.save_outfit(root,{"recipe":r,"outfit":"Missing","name":"Bad"});ok(False,"invalid outfit")
except ValueError:ok(True,"invalid outfit rejected")
ok(len(L.list_entries(root))==3,"failed save leaves library unchanged")
done("test_phase67o_library")
