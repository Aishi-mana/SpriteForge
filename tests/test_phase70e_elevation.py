from _common import *
import shutil, subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    def section(a,b):
        return html.split(a,1)[1].split(b,1)[0]
    js=section("/*MAP70-GEOMETRY-START*/","/*MAP70-GEOMETRY-END*/")+section("/*MAP70B-ASSETS-START*/","/*MAP70B-ASSETS-END*/")+section("/*ISO70-ELEVATION-START*/","/*ISO70-ELEVATION-END*/")+r"""
const assert=require('assert');
const g=map70Geometry(3,3,64,32,'isometric');
const levels=[0,1,0,0,1,0,0,0,0],cells=Array(9).fill('ground');
assert(iso70ValidStair(levels,cells,3,3,0,'east'));
assert(!iso70ValidStair(levels,cells,3,3,0,'west'));
assert(!iso70ValidStair(levels,cells,3,3,1,'south'));
assert(!iso70ValidStair(levels,cells,3,3,2,'east'));
assert.strictEqual(iso70FootLevel(levels,3,3,{x:1,y:0,fw:1,fh:2}),1);
assert.strictEqual(iso70FootLevel(levels,3,3,{x:0,y:0,fw:2,fh:1}),null);
const [x,y]=g.point(1.5,.5);
assert.deepStrictEqual(iso70Pick(g,levels,3,3,16,x,y-16),[1,0]);
const p={x:1,y:0,fw:1,fh:1,sw:64,sh:96,ax:50,ay:100};
assert.strictEqual(map70PropRect(g,p,1,1,16)[1],map70PropRect(g,p)[1]-16);
const order=iso70Order(3,3,[p]);
assert(order.findIndex(r=>r.p===p)>order.findIndex(r=>r.i===1));
assert(order.findIndex(r=>r.p===p)<order.findIndex(r=>r.i===8));
assert.strictEqual(iso70Order(3,3,[]).length,9);
console.log('PASS');
"""
    p=tmpdir()/"elevation.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"elevation geometry "+r.stderr)
else:
    ok(True,"Node unavailable; elevation regression skipped")
done("test_phase70e_elevation")
