from _common import *
import re, shutil, subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    fn=html.split("async function pf9Export(batch){",1)[1].split("\nconst PF8=",1)[0]
    js=r"""
const assert=require('assert');
let sent;
const els={pf9Clips:{value:'idle'},pf9Independent:{checked:true},pf9Name:{value:'Hero'},pf69Prompt:{value:'Hero'},pf69Groups:{querySelectorAll:()=>[]},pf9Status:{},pf9Files:{files:[{size:1,name:'hero.json',text:async()=>'{}'}]}};
const $=id=>els[id],PF8={busy:false},PB69={identity:null},FACE69AI={},AN69={},MD={recipe:{},epoch:1},J={};
const slot67Busy=()=>false,maStamp=()=>1,mrBodyStamp=()=>1,mrParams=()=>({recipe:{}});
const api=async()=>({});
const fetch=async(url,opt)=>{sent=JSON.parse(opt.body);return {ok:true,blob:async()=>({})}};
const URL={createObjectURL:()=>'',revokeObjectURL:()=>{}},document={createElement:()=>({click(){}})},setTimeout=()=>{};
"""+"\nasync function pf9Export(batch){"+fn+r"""
(async()=>{for(const batch of [false,true])for(const independent of [true,false]){
els.pf9Independent.checked=independent;sent=null;await pf9Export(batch);
assert(sent);assert.strictEqual(sent.entries[0].independent,independent);assert.strictEqual(PF8.busy,false);
}console.log('PASS')})().catch(e=>{console.error(e);process.exitCode=1});
"""
    path=tmpdir()/"export.js";path.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(path)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"current and batch independent export forwarding "+r.stderr)
else:
    ok(True,"Node unavailable; JS execution skipped")
done("test_phase69f10_export_ui")
