from _common import *
import shutil, subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    js=html.split("/*ISO70-ELEVATION-START*/",1)[1].split("/*ISO70-ELEVATION-END*/",1)[0]+html.split("/*ISO70I-MOVE-START*/",1)[1].split("/*ISO70I-MOVE-END*/",1)[0]+r"""
const assert=require('assert');
const m={w:3,h:2,cells:['a','a','a','a','a',null],solid:[false,false,false,true,false,false],levels:[0,1,3,0,1,0],stairs:{0:'east'},props:[{x:1,y:1,fw:1,fh:1}]};
assert(iso70CanMove(m,0,0,1,0,true));
assert(iso70CanMove(m,1,0,0,0,true));
assert(!iso70CanMove(m,1,0,2,0,true));
assert(!iso70CanMove(m,0,0,0,1,true));
assert(!iso70CanMove(m,1,0,1,1,true));
assert(iso70CanMove(m,1,0,1,1,false));
assert(!iso70CanMove(m,1,1,2,1,false));
assert(!iso70CanMove(m,0,0,1,1,false));
assert(!iso70CanMove(m,0,0,-1,0,false));
assert.strictEqual(iso70Spawn(m,3,true),0);
assert.strictEqual(iso70Spawn(m,1,true),1);
m.stairs={};assert(!iso70CanMove(m,0,0,1,0,true));
m.solid.fill(true);assert.strictEqual(iso70Spawn(m,null,true),-1);
console.log('PASS');
"""
    p=tmpdir()/"playtest.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"movement and stair rules "+r.stderr)
else:ok(True,"Node unavailable; movement regression skipped")
done("test_phase70i_playtest")
