from _common import *
import subprocess
import tempfile
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* GS72-START */")[1].split("/* GS72-END */")[0]
js=block+"""
const assert=require('assert');
const info=n=>({supported:n==='model',family:'sdxl'});
const status=n=>n==='bad'?'incompatible':'match';
const p={ckpt:'model',lora:'',steps:'25',cfg:'7',lw:'1',seed:'-1',sampler:'euler'};
const check=v=>gs72Validate(v,['model'],['','good','bad'],['euler'],info,status);
assert.equal(check(p),'');
assert(check({...p,ckpt:'missing'}));
assert(check({...p,lora:'bad'}));
assert(check({...p,lora:'missing'}));
assert(check({...p,steps:'0'}));
assert(check({...p,seed:'1.5'}));
assert(check({...p,cfg:''}));
assert(check({...p,sampler:'missing'}));
"""
with tempfile.TemporaryDirectory() as tmp:
    script=Path(tmp)/"settings.cjs"
    script.write_text(js,encoding="utf-8")
    result=subprocess.run(["node",str(script)],capture_output=True,text=True,encoding="utf-8")
ok(result.returncode==0,"preset validation: "+result.stderr[-500:])
for name in ("gs72Panel","gs72Model","gs72Lora","gs72Presets","gs72Status"):
    ok(ui.count('id="'+name+'"')==1,"unique "+name)
done("test_phase72g_settings")
