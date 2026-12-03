from _common import *
import subprocess
html=(ROOT/"ui/index.html").read_text(encoding="utf-8")
for id in ("mg72MotionPanel","mg72MotionPresets","mg72Animate","mg72MotionImage","mg72MotionSeek","mg72MotionPlay","mrFrame","mrpanel"):
    ok(html.count('id="'+id+'"')==1,"unique control "+id)
js=html.split("/*MG72E-START*/",1)[1].split("/*MG72E-END*/",1)[0]+"""
const assert=require('assert');
assert.equal(Object.keys(MG72_MOTIONS).length,11);
assert.equal(MG72_MOTIONS.walk[3],true);
assert.equal(MG72_MOTIONS.attack[3],false);
assert.equal(mg72MotionIndex(7,1,8,true),0);
assert.equal(mg72MotionIndex(0,-1,8,true),7);
assert.equal(mg72MotionIndex(7,1,8,false),7);
assert.equal(mg72MotionIndex(0,-1,8,false),0);
const body={category:'body',visible:true,opacity:100};
assert.equal(mg72MotionRigMode({layers:[]}),'missing');
assert.equal(mg72MotionRigMode({layers:[body,body]}),'missing');
assert.equal(mg72MotionRigMode({layers:[body]}),'automatic');
assert.equal(mg72MotionRigMode({layers:[body],rig:{body_key:'saved'}}),'saved');
console.log('PASS');
"""
p=tmpdir()/"motion.js";p.write_text(js,encoding="utf-8")
r=subprocess.run(["node",str(p)],capture_output=True,text=True)
ok(r.returncode==0 and "PASS" in r.stdout,"motion presets and preview boundaries "+r.stderr)
done("test_phase72e_animation")
