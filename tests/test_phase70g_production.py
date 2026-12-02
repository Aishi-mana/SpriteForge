from _common import *
from PIL import Image
from engine import isometric_production as P, modular
import shutil, subprocess, json
d=P.plan({"theme":"Forest village","tasks":["tree","ground","path"],"style":"anime","tw":64,"th":32})
ok([t["id"] for t in d["tasks"]]==["ground","path","tree"],"stable task order")
ok(P.validate(d)==d,"empty checkpoint roundtrip")
d["tasks"][0].update(image=modular.png_uri(Image.new("RGBA",(16,16),(20,80,30,255))),seed=42)
ok(P.validate(json.loads(json.dumps(d)))==d,"approved asset checkpoint roundtrip")
for bad in ({"theme":"Forest","tasks":["tree","tree"]},{"theme":"Forest","tasks":["invalid"]}):
    try:P.plan(bad)
    except ValueError:ok(True,"invalid plan rejected")
    else:ok(False,"invalid plan rejected")
bad=json.loads(json.dumps(d));bad["tasks"][2].update(image=d["tasks"][0]["image"],seed=2)
try:P.validate(bad)
except ValueError:ok(True,"opaque prop rejected")
else:ok(False,"opaque prop rejected")
node=shutil.which("node")
if node:
    html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
    js=html.split("/*ISO70G-QUEUE-START*/",1)[1].split("/*ISO70G-QUEUE-END*/",1)[0]+r"""
const assert=require('assert');
const d={tasks:[{id:'ground',role:'ground'},{id:'tree',role:'tree'}]};
assert.strictEqual(iso70ProdPending(d).id,'ground');
assert.throws(()=>iso70ProdCommit(d,{id:'tree',role:'tree',image:'b',seed:2}));
iso70ProdCommit(d,{id:'ground',role:'ground',image:'a',seed:1});
assert.strictEqual(iso70ProdPending(d).id,'tree');
iso70ProdCommit(d,{id:'tree',role:'tree',image:'b',seed:2});
assert.strictEqual(iso70ProdPending(d),null);
assert.deepStrictEqual(iso70ProdMissing(d,[{image:'a'}]).map(t=>t.id),['tree']);
console.log('PASS');
"""
    p=tmpdir()/"production.js";p.write_text(js,encoding="utf-8")
    r=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(r.returncode==0 and "PASS" in r.stdout,"review queue "+r.stderr)
else:ok(True,"Node unavailable; queue skipped")
done("test_phase70g_production")
