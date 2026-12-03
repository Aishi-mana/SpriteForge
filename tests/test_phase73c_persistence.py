from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
guard=ui.split("/* PR73C-START */")[1].split("/* PR73C-END */")[0]
queue=ui[ui.index("async function qFollow("):ui.index("async function queueAdd(")]
js=guard+queue+"""
const assert=require('assert');
let mode=1, result={status:'done',results:[{sprite:'new'}]},shown=['accepted'],calls=0;
const nodes={go:{},status:{},useskel:{}},PR73B={follow:null,following:false};
const $=id=>nodes[id];
async function qRefresh(){return {jobs:[]}}
async function api(){return result}
function render(items){shown=items;pr73Invalidate()}
function qPoll(){}
let release;
async function qEnqueue(){calls++;await new Promise(r=>release=r);return {id:'job'}}
async function pr73Track(id,hint,origin,revision){await qFollow(id,hint,origin,revision)}
(async()=>{
 const old=PR73C.revision;pr73Invalidate();
 await qFollow('job','',1,old);assert.deepEqual(shown,['accepted']);
 result.results=[];await qFollow('job','',1);assert.deepEqual(shown,['accepted']);
 result.results=[{sprite:'new'}];
 await qFollow('job','',2);assert.deepEqual(shown,['accepted']);
 const first=runQueued();await runQueued();assert.equal(calls,1);release();await first;
 assert.equal(shown[0].sprite,'new');assert(!PR73C.submitting);assert(!nodes.go.disabled);
 const second=runQueued();assert.equal(calls,2);pr73Invalidate();result.results=[{sprite:'stale'}];release();await second;
 assert.equal(shown[0].sprite,'new');assert(!PR73C.submitting);
 result={status:'error',error:'failed'};const third=runQueued();release();await third;
 assert.equal(shown[0].sprite,'new');assert(!PR73C.submitting);assert(!nodes.go.disabled);
 console.log('passed');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"persistence.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"generation revision and repeated submissions: "+result.stderr)
ok("Earlier checkpoint saved; newer changes not yet saved." in ui,"checkpoint stale completion feedback")
ok("if(manualAgain)await pf8AutoSave(true)" in ui,"queued manual save preserved")
done("test_phase73c_persistence")
