from _common import *
import subprocess
import tempfile
from pathlib import Path

ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
blocks=[ui.split("/* "+name+"-START */")[1].split("/* "+name+"-END */")[0] for name in ("GH72","UI72I","MG72F")]
save=ui.split("async function pf8AutoSave(manual=false){")[1].split("async function pf8Recover(){")[0]
js="\n".join(blocks)+"\nasync function pf8AutoSave(manual=false){"+save+"""
const assert=require('assert');
const nodes=new Map(),routes=[],calls=[];
let mode=16;
function tab(n){mode=n;routes.push(n)}
function $(id){if(!nodes.has(id))nodes.set(id,{textContent:'',value:'',checked:false,disabled:false,hidden:false,scrollIntoView(){},focus(){},click(){calls.push(id)},closest(){return this.hidden?this:null},querySelectorAll(){return []}});return nodes.get(id)}
const PB69={identity:{description:'hero'}},PF8={saving:false,restoring:false},MR={busy:false};
const MD={recipe:{layers:[{}]},revision:2,previewRevision:1,preview:'png'};
const MG72B={active:true,next:'old'},MG72C={stage:'body',steps:[1],paused:false};
const J={};let busy=false;
function mg72ProductionBusy(){return busy}
function maStamp(){return 'stamp'}
function mrBodyStamp(){return 'body'}
function pf8ScheduleSave(){}
const requests=[];
async function api(url){requests.push(url);return {checkpoint:true}}
(async()=>{
 gh72Action('ca61Go',5,true);assert.deepEqual(routes,[5]);assert.deepEqual(calls,['ca61Go']);
 $('ca61Go').disabled=true;gh72Action('ca61Go',5,true);assert.equal(calls.length,1);
 $('ca61Go').disabled=false;$('ca61Go').hidden=true;gh72Action('ca61Go',5,true);assert.equal(calls.length,1);
 gh72Action('ca61Results',5,false);assert.equal(calls.length,1);
 assert(ui72QueueBusy(20,{video:{}}));assert(ui72QueueBusy(1,{jobs:[{status:'running'}]}));
 assert(!ui72QueueBusy(1,{jobs:[{status:'queued'}]}));assert(!ui72QueueBusy(12,{gpuBusy:true}));
 $('pf69Prompt').value='hero';mg72SaveButtons();assert(!$('mg72SaveNow').disabled);assert($('mg72ExportPng').disabled);
 MD.previewRevision=2;mg72SaveButtons();assert(!$('mg72ExportPng').disabled);
 busy=true;mg72SaveButtons();assert($('mg72SaveNow').disabled);busy=false;
 await pf8AutoSave();assert.equal(requests.length,0);
 await pf8AutoSave(true);assert.deepEqual(requests,['/api/modular/production/checkpoint','/api/modular/production/autosave']);
 PF8.restoring=true;await pf8AutoSave(true);assert.equal(requests.length,2);
 mg72ResetRecoveredReview();assert(!MG72B.active&&MG72C.paused&&MG72C.stage===null&&MG72B.next===null);
 assert.deepEqual(MG72C.steps,[]);
 console.log('acceptance handlers passed');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"acceptance.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "acceptance handlers passed" in result.stdout,"cross-studio handler integration: "+result.stderr)
for target in ("ui72ReferenceFile","ca61Results","iso70ProdImage","vsPreview","mg72ExportPng"):
    ok(ui.count('id="'+target+'"')==1,"unique acceptance target "+target)
ok("await pf8AutoSave(true)" in ui,"manual save explicitly bypasses autosave preference")
ok("PF8.restoring=true" in ui and "PF8.restoring=false" in ui,"restore guard lifecycle")
done("test_phase72j_acceptance")
