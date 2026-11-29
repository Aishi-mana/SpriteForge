"""CPU regression: multi-clip runtime package and stable outfit mapping."""
from _common import *
from engine import modular as M, equipment_presets as E, modular_game as G
import copy
body,joints,_=synth_sprite()
w,h=body.size
hat=Image.new("RGBA",(w,h));hat.paste((255,0,0,255),(16,0,24,6))
r={"width":w,"height":h,"layers":[
 {"name":"Body","category":"body","image":M.png_uri(body)},
 {"name":"Hat","category":"accessory","slot":"headwear","id":"a"*32,"attachment":"head","image":M.png_uri(hat)}]}
r=E.capture(r,"Hat")
r["layers"][1]["visible"]=False
r=E.capture(r,"Plain")
before=copy.deepcopy(r)
root=tmpdir()
d=G.export(r,["idle","walk"],{"count":2,"fps":10,"columns":2},root)
p=Path(d["dir"]);pack=json.loads((p/"package.json").read_text())
ok(pack["default_clip"]=="idle" and len(pack["clips"])==2,"named clips in package")
ms=[json.loads((p/c["manifest"]).read_text()) for c in pack["clips"]]
ok(all(m["character_id"]==pack["character_id"] for m in ms),"shared identity")
ok(ms[0]["cell"]==ms[1]["cell"] and ms[0]["padding"]==ms[1]["padding"],"shared canvas and padding")
for m,c in zip(ms,pack["clips"]):
    ok(m["outfit_presets"]==[{"name":"Hat","layers":["layer_01"]},{"name":"Plain","layers":[]}],"compatible runtime outfits")
    ok(m["layers"][1]["slot"]=="headwear" and m["layers"][1]["stable_id"]=="a"*32,"slot and stable ID")
    ok((p/c["manifest"]).parent.joinpath(m["layers"][1]["sheet"]).is_file(),"hidden equipment sheet present")
ok((p/"runtime/godot/SpriteForgeCharacter.gd").is_file() and (p/"runtime/unity/SpriteForgeCharacter.cs").is_file(),"runtime bundled once")
ok(r==before,"source recipe unchanged")
for clips in [[],["idle","idle"],["../bad"]]:
    try:G.export(r,clips,{},root);ok(False,"invalid clip list")
    except ValueError:ok(True,"invalid clip list rejected")
done("test_phase67n_game")
