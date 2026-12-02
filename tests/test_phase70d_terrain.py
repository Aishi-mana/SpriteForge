from _common import *
import numpy as np
from PIL import Image
from engine import isometric_terrain as I, modular, world
import shutil, subprocess
a=np.random.default_rng(42).integers(0,256,(32,32,3),dtype=np.uint8)
b=np.random.default_rng(43).integers(0,256,(32,32,3),dtype=np.uint8)
body={"a":modular.png_uri(Image.fromarray(a)),"b":modular.png_uri(Image.fromarray(b)),"size":32,"pixel":True,"kind":"blob47"}
d=I.kit(body)
ok(len(d["tiles"])==47 and len(d["lookup"])==256,"complete blob kit")
ok(all(0<=i<47 for i in d["lookup"]),"valid mask lookup")
base=np.array(world.image(d["ground"]))
ok(np.array_equal(base[0],base[-1]) and np.array_equal(base[:,0],base[:,-1]),"canonical opposite edges")
for v in d["variants"]:
    im=np.array(world.image(v))
    ok(all(np.array_equal(x,y) for x,y in [(im[0],base[0]),(im[-1],base[-1]),(im[:,0],base[:,0]),(im[:,-1],base[:,-1])]),"variation preserves all border pixels")
ok(d["seams"]["a"]["after"]==0 and d["seams"]["b"]["after"]==0,"canonical seam score")
ok(len(I.kit({**body,"kind":"edge16"})["tiles"])==16,"edge kit")
try:I.kit({**body,"a":modular.png_uri(Image.new("RGBA",(32,32)))})
except ValueError:ok(True,"transparent source rejected")
else:ok(False,"transparent source rejected")
node=shutil.which("node")
if node:
    html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
    js=html.split("/*ISO70-TERRAIN-START*/",1)[1].split("/*ISO70-TERRAIN-END*/",1)[0]+r"""
const assert=require('assert');
const labels=['b','a','b','a','a','a','b','a','b'];
assert.strictEqual(iso70TerrainMask(labels,3,3,1,1),85);
assert.strictEqual(iso70TerrainMask(labels,3,3,1,0),56);
const kit={lookup:Array.from({length:256},(_,i)=>i),tiles:Array.from({length:256},(_,i)=>({image:String(i)})),ground:'base',variants:['v0','v1']};
assert.strictEqual(iso70TerrainImage(kit,labels,3,3,4),'85');
labels[1]=null;assert.strictEqual(iso70TerrainImage(kit,labels,3,3,4),'84');
console.log('PASS');
"""
    p=tmpdir()/"terrain.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"neighbor-aware brush "+r.stderr)
else:
    ok(True,"Node unavailable; brush test skipped")
done("test_phase70d_terrain")
