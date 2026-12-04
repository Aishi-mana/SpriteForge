from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* PR73F-START */")[1].split("/* PR73F-END */")[0]
js=block+"""
const assert=require('assert');
const action=(...args)=>pr73fAction(...args)[0];
assert.equal(action('create','none',false,null,false,false),'prompt');
assert.equal(action('create','none',false,null,false,true),'separate');
assert.equal(action('auto','identity',false,'identity',true,false),'approve');
assert.equal(action('prepare','none',false,'anatomy',true,true),'prepare');
assert.equal(action('prepare','none',true,'anatomy',true,true),'bind');
assert.equal(action('auto','asset',true,'outfit',true,true),'approve');
assert.equal(action('auto','none',true,'outfit',true,true),'generate');
assert.equal(action('animate','none',true,'assembly',true,true),'animate');
assert.equal(action('export','none',true,'assembly',true,true),'export');
console.log('passed');
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"guided.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"context-sensitive actions: "+result.stderr)
ok("MG72B.busy=false;await pr73ePrepare()" in ui,"automatic production hands off to guided anatomy")
ok("Body ready. Continue with matching appearance assets." in ui,"binding returns to production")
ok("onclick=\"pr73fNext()\"" in ui,"primary action wired")
done("test_phase73f_guided_production")
