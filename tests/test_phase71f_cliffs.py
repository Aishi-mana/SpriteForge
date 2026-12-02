from _common import *
import io,json,zipfile,shutil,subprocess
from PIL import Image
from engine import isometric_map as M,isometric_export as E,modular
ground=modular.png_uri(Image.new("RGBA",(16,16),(70,140,80,255)))
side=modular.png_uri(Image.new("RGBA",(16,16),(130,90,60,255)))
doc=dict(format="spriteforge-map",version=5,projection="isometric",width=2,height=1,tile_width=64,tile_height=32,tiles=[ground],cells=[0,0],collision=[False,False],levels=[2,1])
ok(M.validate(doc)["cliff_mode"]=="color","legacy default")
for mode in ("auto","custom"):
    d=M.validate(dict(doc,cliff_mode=mode,cliff_texture=side if mode=="custom" else None))
    ok(M.validate(json.loads(json.dumps(d)))==d,"material roundtrip")
    with zipfile.ZipFile(io.BytesIO(E.bundle(dict(map=d)))) as z:
        m=json.loads(z.read("manifest.json"))
        ok(m["map"]["cliff_mode"]==mode,"material mode exported")
        aid=m["map"]["cliff_asset"] if mode=="custom" else next(iter(m["map"]["cliff_material_by_ground"].values()))
        a=m["assets"][aid]
        ok(a["kind"]=="cliff_material" and a["png"] in z.namelist(),"independent side texture")
try:M.validate(dict(doc,cliff_mode="custom"))
except ValueError:ok(True,"missing custom artwork rejected")
else:ok(False,"missing custom artwork rejected")
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    js=html.split("/*ISO71F-CLIFF-START*/",1)[1].split("/*ISO71F-CLIFF-END*/",1)[0]+r"""
const assert=require('assert');
assert.strictEqual(iso71CliffMaterial('auto','custom','ground'),'ground');
assert.strictEqual(iso71CliffMaterial('custom','custom','ground'),'custom');
assert.strictEqual(iso71CliffMaterial('color','custom','ground'),null);
assert.strictEqual(iso71FaceSegments(2,2),0);
assert.strictEqual(iso71FaceSegments(3,1),2);
assert.strictEqual(iso71FaceSegments(1,3),0);
assert.deepStrictEqual(iso71FaceTransform([32,16],[0,32],12),[-32,16,0,12,32,16]);
console.log('PASS');
"""
    p=tmpdir()/"cliffs.js";p.write_text(js,encoding="utf-8")
    result=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(result.returncode==0 and "PASS" in result.stdout,"face geometry "+result.stderr)
else:ok(True,"Node unavailable; geometry regression skipped")
done("test_phase71f_cliffs")
