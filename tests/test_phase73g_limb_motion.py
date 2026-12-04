from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* PR73G-START */")[1].split("/* PR73G-END */")[0]
js=block+"""
const assert=require('assert');
for(const part of ['waist','l_hand','r_hand','l_foot','r_foot'])assert(pr73gKeyable(part));
for(const part of ['head','torso','l_forearm','r_shin'])assert(pr73gKeyable(part));
assert(!pr73gKeyable(''));
assert.equal(pr73gKeys({walk:{l_hand:[[0,10],[0.5,-20]]}},'walk','l_hand'),'0%: 10° · 50%: -20°');
assert.equal(pr73gKeys({},'walk','l_hand'),'');
console.log('passed');
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"limbs.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0 and "passed" in result.stdout,"fine-part track eligibility and labels: "+result.stderr)
ok("binding.patches?.[part]" in ui,"bound artwork displayed")
ok("await an69TrackSave(tracks,b.seam||0)" in ui and "await an69TrackSave(b.tracks||{}" in ui,"existing validated track and deformation handlers reused")
ok("stamp!==maStamp()" in ui[ui.index("async function pr73gInspect"):ui.index("async function pr73gSkeleton")],"stale inspection guarded")
done("test_phase73g_limb_motion")
