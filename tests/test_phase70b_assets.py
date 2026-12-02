from _common import *
import shutil, subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    js=html.split("/*MAP70-GEOMETRY-START*/",1)[1].split("/*MAP70-GEOMETRY-END*/",1)[0]+html.split("/*MAP70B-ASSETS-START*/",1)[1].split("/*MAP70B-ASSETS-END*/",1)[0]+r"""
const assert=require('assert');
const g=map70Geometry(4,4,64,32,'isometric');
const p={x:0,y:0,...map70Asset({sw:128,sh:192,ax:50,ay:100,fw:2,fh:2})};
assert.deepStrictEqual(map70PropRect(g,p),[64,-160,128,192]);
assert.deepStrictEqual(map70Bounds(g,[p]),{left:0,top:-160,width:256,height:288});
assert(map70Overlaps(p,{x:1,y:1,fw:1,fh:1}));
assert(!map70Overlaps(p,{x:2,y:1,fw:1,fh:1}));
assert(map70Depth(p,{x:3,y:3,fw:1,fh:1})<0);
assert.throws(()=>map70Asset({...p,fw:9}));
assert.throws(()=>map70Asset({...p,ay:101}));
assert.throws(()=>map70Asset({...p,sw:0}));
console.log('PASS');
"""
    p=tmpdir()/"assets.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"asset placement geometry "+r.stderr)
else:
    ok(True,"Node unavailable; geometry test skipped")
done("test_phase70b_assets")
