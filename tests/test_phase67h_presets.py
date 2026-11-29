from _common import *
from engine import modular as M,equipment_presets as E,projects,asset_library
from PIL import Image
import copy,io,json,zipfile
def layer(n,cat,id,slot="none",visible=True):
    return {"name":n,"category":cat,"id":f"{id:032x}","slot":slot,"image":M.png_uri(Image.new("RGBA",(16,16),(id,40,80,255))),"visible":visible}
recipe={"width":32,"height":32,"pixel":True,"layers":[layer("body","body",1),layer("sword","accessory",2,"right_hand"),layer("shield","accessory",3,"left_hand"),layer("alt","accessory",4,"right_hand",False),layer("shirt","outfit",5,"clothing"),layer("sleeve","outfit",6,"clothing")]}
clean=E.capture(recipe,"travel")
ok(len(clean["outfit_presets"][0]["layers"])==4 and "outfit_presets" not in recipe,"capture references without mutation")
clean["layers"][1]["visible"]=False;clean["layers"][3]["visible"]=True
clean=E.capture(clean,"combat")
clean["layers"].reverse();next(l for l in clean["layers"] if l["name"]=="sword")["name"]="Renamed sword"
d=E.preview(clean,"travel")
ok(d["compatible"] and next(l for l in d["recipe"]["layers"] if l["name"]=="Renamed sword")["visible"],"stable references survive reorder and rename")
ok(not next(l for l in d["recipe"]["layers"] if l["name"]=="alt")["visible"],"alternative hidden")
ok(M.render(d["recipe"]).tobytes()==M.decode(d["preview"]).tobytes(),"preview matches recipe")
changed=copy.deepcopy(clean);next(l for l in changed["layers"] if l["category"]=="body")["x"]=2
ok(not E.preview(changed,"travel")["compatible"],"different body placement incompatible")
missing=copy.deepcopy(clean);missing["layers"]=[l for l in missing["layers"] if l["name"]!="Renamed sword"]
ok(not E.preview(missing,"travel")["compatible"],"removed equipment reported")
conflict=copy.deepcopy(clean);next(l for l in conflict["layers"] if l["name"]=="shield")["slot"]="right_hand"
ok(not E.preview(conflict,"combat")["compatible"],"exclusive slot conflict blocks preview")
try:E.capture(conflict,"bad");ok(False,"conflicting capture")
except ValueError:ok(True,"conflicting capture rejected")
ok(E.profile_slot("weapon","left")=="left_hand" and E.profile_slot("pauldron","right")=="right_shoulder","profile slot mapping")
root=tmpdir();projects.save(root,"slots",{"modular":clean})
loaded=projects.load(root,"slots")["modular"]
ok(loaded==M.validate(clean)[0],"project preset and slot persistence")
with zipfile.ZipFile(io.BytesIO(M.bundle(clean))) as z:
    ok(json.loads(z.read("recipe.json"))["outfit_presets"]==clean["outfit_presets"],"portable preset references")
bad=copy.deepcopy(clean);bad["layers"][1]["id"]=bad["layers"][0]["id"]
try:M.validate(bad);ok(False,"duplicate layer ID")
except ValueError:ok(True,"duplicate ID rejected")
done("test_phase67h_presets")
