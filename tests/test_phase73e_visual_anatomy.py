from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* PR73E-START */")[1].split("/* PR73E-END */")[0]
js=block+"""
const assert=require('assert');
assert.equal(pr73ePartName('l_shin'),'Left lower leg');
assert.equal(pr73ePartName('r_forearm'),'Right forearm');
assert(pr73eReady(Array(15).fill('part'),[],true));
assert(!pr73eReady(Array(14).fill('part'),[],true));
assert(!pr73eReady(Array(15).fill('part'),['head'],true));
assert(!pr73eReady(Array(15).fill('part'),[],false));
console.log('passed');
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"anatomy.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"part labels and approval readiness: "+result.stderr)
ok("await mrOpen(false)" in ui and "await mg72PartsLoad()" in ui,"guided joint fitting and extraction")
ok("await an69Bind()" in ui and "15 body surfaces bound" in ui,"guided fine binding")
ok("saved?.patches?.[part]" in ui,"saved overlap artwork reused")
done("test_phase73e_visual_anatomy")
