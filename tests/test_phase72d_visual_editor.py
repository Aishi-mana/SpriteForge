from _common import *
import subprocess
html=(ROOT/"ui/index.html").read_text(encoding="utf-8")
for id in ("mg72Editor","mg72AssetTabs","mg72AssetGrid","mg72PartsGrid","mg72AssetWear","mg72AssetAdjust","mdpreview","mdlayers"):
    ok(html.count('id="'+id+'"')==1,"unique control "+id)
js=html.split("/*MG72D-START*/",1)[1].split("/*MG72D-END*/",1)[0]+"""
const assert=require('assert');
const layers=[{category:'body',visible:true},{category:'body',visible:false},{category:'other',face:{role:'eyes'}},{category:'accessory',slot:'left_hand',visible:true},{category:'accessory',slot:'left_hand',visible:false},{category:'hair_back',slot:'hair',visible:true},{category:'hair_front',slot:'hair',visible:false}];
assert.equal(mg72AssetRows(layers,'face')[0].index,2);
assert.equal(mg72AssetRows(layers,'other').length,0);
assert.equal(mg72AssetRows(layers,'all').length,7);
assert(mg72EquipLayer(layers,1,['hair']));
assert(!layers[0].visible&&layers[1].visible);
assert(mg72EquipLayer(layers,4,['hair']));
assert(!layers[3].visible&&layers[4].visible);
assert(mg72EquipLayer(layers,6,['hair']));
assert(layers[5].visible&&layers[6].visible);
assert(!mg72EquipLayer(layers,99,[]));
console.log('PASS');
"""
p=tmpdir()/"visual.js";p.write_text(js,encoding="utf-8")
r=subprocess.run(["node",str(p)],capture_output=True,text=True)
ok(r.returncode==0 and "PASS" in r.stdout,"category and equip semantics "+r.stderr)
done("test_phase72d_visual_editor")
