from _common import *
import subprocess
html=(ROOT/"ui/index.html").read_text(encoding="utf-8")
js=html.split("/*MG72B-START*/",1)[1].split("/*MG72B-END*/",1)[0]+"""
const assert=require('assert');
assert.equal(mg72Action('identity',false,false,false),'Generate character');
assert.equal(mg72Action('base',false,false,true),'Prepare selected body');
assert.equal(mg72Action('base',false,true,true),'Approve body & continue');
assert.equal(mg72Action('outfit',true,false,false),'Approve asset & continue');
assert.equal(mg72Action('joints',false,false,false),'Fit body joints');
console.log('PASS');
"""
p=tmpdir()/"production.js";p.write_text(js,encoding="utf-8")
r=subprocess.run(["node",str(p)],capture_output=True,text=True)
ok(r.returncode==0 and "PASS" in r.stdout,"primary production action "+r.stderr)
done("test_phase72b_production")
