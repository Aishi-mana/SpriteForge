"""Unified Modular workspace readiness and navigation regression, without GPU/browser."""
from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* MP67-WORKFLOW-START */")[1].split("/* MP67-WORKFLOW-END */")[0]
js=block+"""
const assert=require('assert');
const body={category:'body',visible:true,opacity:100},hair={category:'hair_front',visible:true,opacity:100};
const mk=(layers,rig)=>({layers,rig,width:256,height:256});
assert(!mp67State(mk([]),-1,true,false,false,false).bodyReady);
assert(mp67State(mk([]),-1,true,false,false,false).draft);
assert(mp67State(mk([body,hair]),1,false,false,true,false).gear===1);
assert(!mp67State(mk([body,body]),0,false,false,true,false).bodyReady);
assert(!mp67State(mk([{...body,opacity:0}]),0,false,false,false,false).bodyReady);
assert(mp67State(mk([body,{...hair,visible:false}],{}),0,false,false,false,false).rig==='stored');
assert(mp67State(mk([body],{}),0,false,true,true,false).rig==='verified');
assert(!mp67State(mk(Array(24).fill(hair)),0,false,false,false,false).capacity);
assert(mp67State(mk([body],{}),0,false,true,false,true).next.includes('Review'));
const nodes={};const get=id=>nodes[id]||(nodes[id]={disabled:false,value:'',tagName:'DIV',parentElement:null,scrollIntoView(){this.scrolled=true},focus(){this.focused=true}});
globalThis.$=get;globalThis.WS58={focus:false};globalThis.MD={recipe:mk([body]),selected:0,revision:1,previewRevision:0,preview:null};
globalThis.H67={busy:false};globalThis.G67={busy:false};globalThis.MA={busy:false,candidate:null};globalThis.MR={busy:false,stamp:null};globalThis.BB61={busy:false,image:null};
globalThis.document={querySelectorAll(){return []}};
// The guided reveal hook uses DOM closest when available; this isolated harness has no DOM.

globalThis.pr73fRefresh=()=>{};globalThis.mi67ModularControls=()=>{};globalThis.maProfiles=()=>{};globalThis.libPickFor=t=>{globalThis.picked=t};
mp67Refresh();assert(!get('mp67RigAction').disabled&&get('mp67UseDraft').disabled);H67.busy=true;mp67Refresh();assert(get('maGo').disabled);H67.busy=false;
mp67Asset('hair_front');assert(get('maCategory').value==='hair_front'&&get('maDescription').focused);
mp67Library('body');assert(picked==='modular'&&get('mdcategory').value==='body');
MA.candidate={};mp67Asset('outfit');assert(get('maCategory').value==='hair_front'&&get('maCard').scrolled);
MD.recipe.layers.push(body);mp67Refresh();assert(get('mp67MotionAction').disabled&&get('maGo').disabled);
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"workspace.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0,"derived readiness and guided actions: "+result.stderr)
for id in ("mp67Steps","mp67BasePanel","mp67ImportPanel","mp67AssetPanel","mp67AssetAdvanced","mp67Layers","mp67LayerExportPanel"):
    ok(ui.count('id="'+id+'"')==1,"unique workflow target "+id)
ok(ui.index('id="mp67Steps"')<ui.index('id="mdlayers"'),"guide precedes layer editor")
ok('onclick="mrLayerExport()"' in ui and 'onclick="maAccept()"' in ui and 'onclick="mdExport()"' in ui,"original generation and export actions remain")
done("test_phase67a_workspace")
