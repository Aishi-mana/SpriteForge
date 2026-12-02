from _common import *
import shutil,subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
for id in ("mg72Guide","mg72Nav","mg72Continue","mg72Toggle","ai68Generate","pf8Next","pf8AcceptNext","pf8Recover","mrpanel","maCard","mdpreview","mn67Export"):
    ok(html.count('id="'+id+'"')==1,"unique retained control "+id)
ok("mg72Reveal(target)" in html,"existing focus routes reveal guided panels")
ok("mg72Select(MG72.stage);mdRefresh(false)" in html,"guided entry on Modular tab")
node=shutil.which("node")
if node:
    js=html.split("/*MG72-GUIDED-START*/",1)[1].split("/*MG72-GUIDED-END*/",1)[0]+r"""
const assert=require('assert');
assert.strictEqual(Object.keys(MG72_STAGES).length,6);
assert(mg72PanelVisible('create','create'));
assert(!mg72PanelVisible('create','dress'));
assert(mg72PanelVisible('prepare animate','animate'));
assert(mg72PanelVisible('all','export'));
assert(!mg72PanelVisible('advanced','create'));
console.log('PASS');
"""
    p=tmpdir()/"guided.js";p.write_text(js,encoding="utf-8")
    result=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(result.returncode==0 and "PASS" in result.stdout,"guided routing "+result.stderr)
else:ok(True,"Node unavailable; routing regression skipped")
done("test_phase72a_modular_guided")
