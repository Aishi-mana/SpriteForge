"""69A regression: stale part preview and selection guards."""
from _common import *
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("const AC68=")[1].split("/* AI68C-END */")[0]
js="const AC68="+block+"""
const assert=require('assert');
MD.recipe={layers:[],rig:{body_key:'a'}};
AC68.recipe=JSON.parse(JSON.stringify(MD.recipe));AC68.stamp=JSON.stringify(MD.recipe);
$('ac68Part').value='head';AC68.preview={part:'head'};
assert(ac68Ready());ac68Busy(true);assert(!ac68Ready());assert($('ac68Part').disabled);
ac68Busy(false);assert(!$('ac68Part').disabled);
$('ac68Part').value='torso';assert(!ac68Ready());
$('ac68Part').value='head';MD.recipe.rig.body_key='b';assert(!ac68Ready());
const ticket=AC68.ticket;ac68Reset();assert(AC68.ticket>ticket&&!AC68.preview&&!AC68.recipe);
"""
prefix="""
const nodes={};globalThis.$=id=>nodes[id]||(nodes[id]={style:{},removeAttribute(){},disabled:false});
globalThis.MD={recipe:{}};
"""
res=subprocess.run(["node","-e",prefix+js],capture_output=True,text=True)
ok(res.returncode==0,"stale mask guard: "+res.stderr[-500:])
ok("if(AC68.recipe&&!ac68Fresh())ac68Reset();slot67Ids()" in ui,"recipe edits clear stale masks")
done("test_phase69a_workflow")
