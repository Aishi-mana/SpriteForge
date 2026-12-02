from _common import *
import shutil,subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    js=html.split("/*ISO71C-OCCLUSION-START*/",1)[1].split("/*ISO71C-OCCLUSION-END*/",1)[0]+r"""
const assert=require('assert');
const p={x:1,y:0,fw:1,fh:1}, q={x:0,y:0,fw:2,fh:2};
let rows=iso71DepthRows(3,3,[0,2,0,0,0,0,0,0,0],[p],{x:0,y:1,z:0});
assert(rows.findIndex(r=>r.type===2)<rows.findIndex(r=>r.p===p));
assert(rows.findIndex(r=>r.i===1)<rows.findIndex(r=>r.p===p));
rows=iso71DepthRows(3,3,Array(9).fill(0),[q],{x:1.5,y:1,z:0});
assert(rows.findIndex(r=>r.p===q)<rows.findIndex(r=>r.type===2));
assert.strictEqual(iso71Opacity(true,[0,0,20,20],[10,10,20,20],true,.35),.35);
assert.strictEqual(iso71Opacity(false,[0,0,20,20],[10,10,20,20],true,.35),1);
assert.strictEqual(iso71Opacity(true,[0,0,20,20],[20,0,20,20],true,.35),1);
assert.strictEqual(iso71Opacity(true,[0,0,20,20],[10,10,20,20],false,.35),1);
assert.strictEqual(iso71Opacity(true,[0,0,20,20],[10,10,20,20],true,0),.1);
console.log('PASS');
"""
    p=tmpdir()/"occlusion.js";p.write_text(js,encoding="utf-8")
    result=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(result.returncode==0 and "PASS" in result.stdout,"depth and opacity "+result.stderr)
else:ok(True,"Node unavailable; occlusion regression skipped")
done("test_phase71c_occlusion")
