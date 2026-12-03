from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* PR73B-START */")[1].split("/* PR73B-END */")[0]
js=ui.split("/* PR73C-START */")[1].split("/* PR73C-END */")[0]+block+"""
const assert=require('assert');
const nodes={},calls=[];let mode=9,fail=true,terminal=false;
function $(id){return nodes[id]||(nodes[id]={})}
const J={};
async function api(url,opt){calls.push([url,JSON.parse(opt.body)]);return {}}
function qPoll(){}
async function qRefresh(){}
async function hLoad(){}
async function qFollow(id){if(fail){const e=Error('offline');e.jobTerminal=terminal;throw e}}
(async()=>{
 assert(pr73Retryable('interrupted'));assert(!pr73Retryable('done'));
 assert(pr73RetryHint({error:'CUDA out of memory'}).includes('GPU memory'));
 assert(pr73RetryHint({persistence_pending:true}).includes('storage'));
 await pr73RetryJob({id:'job1'},false);
 await pr73RetryJob({id:'job1'},true);
 await pr73RetryJob({id:'job2',persistence_pending:true},false);
 assert.deepEqual(calls,[['/api/jobs/job1/rerun',{new_seed:false}],['/api/jobs/job1/rerun',{new_seed:true}]]);
 await assert.rejects(pr73Track('job3','hint',1));assert.equal(PR73B.follow.id,'job3');
 assert(!$('pr73Follow').hidden);fail=false;await pr73ResumeFollow();assert.equal(PR73B.follow,null);assert.equal(calls.length,2);
 fail=true;terminal=true;await assert.rejects(pr73Track('job4','hint',1));assert.equal(PR73B.follow,null);
 console.log('passed');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"recovery.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"retry and reconnect handlers: "+result.stderr)
ok("await pr73Track(j.id" in ui,"direct generation tracking")
ok("Accepted assets retained. Generate / continue" in ui,"production failure resume feedback")
done("test_phase73b_recovery")
