from _common import *
from PIL import Image
from engine import isometric_map as M, modular
import shutil, subprocess, json
img=modular.png_uri(Image.new("RGBA",(16,16),(20,80,30,255)))
d=dict(format="spriteforge-map",version=4,projection="isometric",width=2,height=2,tile_width=64,tile_height=32,height_step=16,tiles=[img],cells=[0,0,0,0],collision=[False,True,False,False],levels=[0,1,0,0],stairs={"0":"east"},props=[dict(x=1,y=0,fw=1,fh=1,sw=64,sh=96,ax=50,ay=100,src=img)])
v=M.validate(d)
ok(v["version"]==5 and v["stairs"]==d["stairs"] and v["props"]==d["props"],"v4 migration retains elevation and props")
ok(M.validate(json.loads(json.dumps(v)))==v,"v5 roundtrip")
empty={**d,"tiles":[],"cells":[-1]*4,"levels":[0]*4,"stairs":{},"props":[]}
ok(M.validate(empty)["cells"]==[-1]*4,"empty map save")
for patch in ({"cells":[0,9,0,0]},{"stairs":{"0":"south"}},{"levels":[0,9,0,0]},{"props":[{**d["props"][0],"fw":2}]},{"tiles":["https://example.invalid/x.png"]},{"terrain_labels":["a",None,None,None]}):
    try:M.validate({**d,**patch})
    except ValueError:ok(True,"invalid document rejected")
    else:ok(False,"invalid document rejected")
node=shutil.which("node")
if node:
    html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
    js=html.split("/*ISO70F-FILL-START*/",1)[1].split("/*ISO70F-FILL-END*/",1)[0]+r"""
const assert=require('assert');
const cells=['a','a','b','a','a','b','b','a','a'],labels=Array(9).fill(null),levels=[0,0,0,0,1,0,0,0,0];
assert.deepStrictEqual(iso70Region(cells,labels,levels,3,3,0).sort(),[0,1,3]);
labels[0]=labels[1]='a';cells[1]='variation';
assert.deepStrictEqual(iso70Region(cells,labels,levels,3,3,0).sort(),[0,1]);
console.log('PASS');
"""
    p=tmpdir()/"fill.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"logical fill "+r.stderr)
else:ok(True,"Node unavailable; fill skipped")
done("test_phase70f_map")
