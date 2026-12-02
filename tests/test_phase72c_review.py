from _common import *
import subprocess
html=(ROOT/"ui/index.html").read_text(encoding="utf-8")
for id in ("mg72Review","mg72Progress","mg72ReviewApprove","mg72ReviewRetry","mg72ReviewEdit","mg72ReviewImages"):
    ok(html.count('id="'+id+'"')==1,"unique review control "+id)
js=html.split("/*MG72C-START*/",1)[1].split("/*MG72C-END*/",1)[0]+"""
const assert=require('assert');
assert.equal(mg72ReviewKind({review:true,prepared:true,candidates:2,stage:'identity'}),'asset');
assert.equal(mg72ReviewKind({prepared:true,candidates:2,stage:'base'}),'prepared');
assert.equal(mg72ReviewKind({candidates:2,stage:'identity'}),'identity');
assert.equal(mg72ReviewKind({candidates:2,stage:'base'}),'body');
assert.equal(mg72ReviewKind({candidates:0}),'none');
assert.deepStrictEqual(mg72ProgressCount([{status:'done'},{status:'pending'},{status:'ready'}]),[2,3]);
console.log('PASS');
"""
p=tmpdir()/"review.js";p.write_text(js,encoding="utf-8")
r=subprocess.run(["node",str(p)],capture_output=True,text=True)
ok(r.returncode==0 and "PASS" in r.stdout,"review routing "+r.stderr)
done("test_phase72c_review")
