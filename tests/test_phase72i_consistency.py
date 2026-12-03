from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* UI72I-START */")[1].split("/* UI72I-END */")[0]
js=block+"""
const assert=require('assert');
assert.equal(Object.keys(UI72_NAMES).length,20);
let routed=[];globalThis.tab=n=>routed.push(n);
ui72Navigate('11');ui72Navigate('20');ui72Navigate('21');ui72Navigate('2.5');
assert.deepEqual(routed,[11,20]);
globalThis.$=id=>({textContent:id==='vsStatus'?'Rendering…':''});
assert.equal(ui72Activity(17),'Rendering…');
assert.equal(ui72Activity(12),'Ready — choose an action to begin.');
console.log(JSON.stringify([...new Set([...UI72_PRIMARY,...Object.values(UI72_STATUS).flat()])]));
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"consistency.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0,"workspace routing and activity: "+result.stderr)
if result.returncode==0:
    import json
    for target in json.loads(result.stdout):
        ok(ui.count('id="'+target+'"')==1,"unique activity/action target "+target)
for target in ("ui72Jump","ui72Status","ui72Progress"):
    ok(ui.count('id="'+target+'"')==1,"unique shared control "+target)
done("test_phase72i_consistency")
