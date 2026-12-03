from _common import *
import re
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* GH72-START */")[1].split("/* GH72-END */")[0]
js=block+"""
const assert=require('assert');
assert.equal(gh72Config(1),null);
for(const n of [5,10,16,17,18,19,20]) {
 const c=gh72Config(n);
 assert(c.title&&c.hint&&c.steps.some(s=>s[3]));
}
console.log(JSON.stringify(Object.values(GH72_STUDIOS).flatMap(c=>c.steps.map(s=>s[1]))));
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"guide.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0,"guided configuration: "+result.stderr)
if result.returncode==0:
    import json
    for target in set(json.loads(result.stdout)):
        ok(ui.count('id="'+target+'"')==1,"unique guided target "+target)
ok('target.click()' in block and 'target.disabled' in block,"reuse guarded original actions")
done("test_phase72h_guided_studios")
