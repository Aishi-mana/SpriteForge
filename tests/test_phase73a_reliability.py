from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* PR73A-START */")[1].split("/* PR73A-END */")[0]
js=block+"""
const assert=require('assert');
assert.equal(pr73QueueState({jobs:[]}), '');
assert(pr73QueueState({connectionLost:true,gpuBusy:true}).includes('connection lost'));
assert(pr73QueueState({storageError:'disk'}).includes('storage error'));
assert(pr73QueueState({workerAlive:false}).includes('worker unavailable'));
assert(pr73QueueState({paused:true,jobs:[{status:'queued'}]}).includes('1 waiting'));
assert(pr73QueueState({video:{cancel_requested:true}}).includes('cancellation'));
assert(pr73QueueState({jobs:[{status:'running'},{status:'queued'}]}).includes('1 active · 1 waiting'));
assert(pr73QueueState({gpuBusy:true}).includes('GPU busy'));
assert(pr73SaveDecision(true,false,false,true));
assert(!pr73SaveDecision(false,false,false,true));
assert(!pr73SaveDecision(true,true,true,true));
assert(!pr73SaveDecision(true,true,false,false));
console.log('passed');
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"reliability.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"queue and save state: "+result.stderr)
ok("QS.connectionLost=false" in ui and "QS.connectionLost=true" in ui,"connection recovery wiring")
ok("Character changed during save" in ui,"manual save stale state feedback")
done("test_phase73a_reliability")
