from _common import *
import shutil, subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    js=html.split("/*MAP70-GEOMETRY-START*/",1)[1].split("/*MAP70-GEOMETRY-END*/",1)[0]+r"""
const assert=require('assert');
for(const projection of ['orthogonal','isometric'])for(const [tw,th] of [[32,16],[64,32],[63,29],[128,64]]) {
 const g=map70Geometry(7,3,tw,th,projection);
 for(let y=0;y<3;y++)for(let x=0;x<7;x++){
  assert.deepStrictEqual(g.pick(...g.point(x+.5,y+.5)),[x,y]);
  for(const [a,b] of [[0,0],[1,0],[0,1],[1,1]]){
   const [px,py]=g.point(x+a,y+b);
   assert(px>=0&&px<=g.width&&py>=0&&py<=g.height);
  }
 }
 assert.strictEqual(g.pick(...g.point(-.1,.5)),null);
 assert.strictEqual(g.pick(...g.point(7.1,1)),null);
 if(g.iso){assert.strictEqual(g.width,5*tw);assert.strictEqual(g.height,5*th);}
}
assert.throws(()=>map70Geometry(0,3,64,32,'isometric'));
assert.throws(()=>map70Geometry(3,3,64,32,'bad'));
console.log('PASS');
"""
    p=tmpdir()/"grid.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"projection and inverse picking "+r.stderr)
else:
    ok(True,"Node unavailable; geometry test skipped")
done("test_phase70a_grid")
