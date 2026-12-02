"""Phase 68G guided production readiness and navigation."""
from _common import *
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* MP67-WORKFLOW-START */")[1].split("/* MP67-WORKFLOW-END */")[0]
js=block+"""
const assert=require('assert');
const ready={bodyReady:true,bodies:1,rig:'verified',candidate:false,gear:1};
assert.equal(ag68Step({...ready,bodyReady:false,bodies:0},false)[1],'create');
assert.equal(ag68Step({...ready,bodyReady:false,bodies:2},false)[1],'layers');
assert.equal(ag68Step({...ready,rig:'stored'},false)[1],'rig');
assert.equal(ag68Step({...ready,candidate:true},false)[1],'review');
assert.equal(ag68Step(ready,false)[1],'parts');
assert.equal(ag68Step({...ready,gear:0},true)[1],'dress');
assert.equal(ag68Step(ready,true)[1],'animate');
"""
import tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"workflow.cjs"
    script.write_text(js,encoding="utf-8")
    res=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(res.returncode==0,"guided next action: "+res.stderr[-500:])
ok(ui.index('id="mp67Steps"')<ui.index('id="ai68Panel"'),"workflow before generator")
for id in ("ag68Next","ag68Parts","ag68Hair","ag68Outfit","ag68Game"):
    ok(ui.count('id="'+id+'"')==1,"unique action "+id)
ok('<details id="mv67Panel"' in ui and '<details id="mn67Panel"' in ui,"advanced tools progressive disclosure")
done("test_phase68g_workflow")
