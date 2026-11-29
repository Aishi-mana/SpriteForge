from _common import *
import subprocess,shutil
from engine import full_frame as F, full_frame_export as E, world
from unittest.mock import patch
import io,zipfile
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    script=ui.split("/* PERF66F-START */",1)[1].split("/* PERF66F-END */",1)[0]
    script+="\n"+next(l for l in ui.splitlines() if l.startswith("function pair63Tracks("))
    script+="""
const assert=require('node:assert/strict');
assert.deepEqual(perf66Frame(0,750,4,4,false),{index:3,done:false});
assert.deepEqual(perf66Frame(0,1000,4,4,false),{index:3,done:true});
assert.deepEqual(perf66Frame(2,1250,4,4,true),{index:3,done:false});
let clears=0,resizes=0,w=32,h=32;const canvas={get width(){return w},set width(v){w=v;resizes++},get height(){return h},set height(v){h=v;resizes++},getContext(){return {clearRect(){clears++}}}};
perf66Canvas(canvas,32,32);assert.equal(resizes,0);perf66Canvas(canvas,64,32);assert.equal(resizes,1);assert.equal(clears,2);
function el(){return {children:[],style:{},replaceChildren(){this.children=[]},append(...x){this.children.push(...x)},appendChild(x){this.children.push(x)},setAttribute(k,v){this[k]=v}}}
const nodes={},$=id=>nodes[id]??=el(),document={createElement:el},PAIR63={};
const scene={count:4,fps:4,actors:[{id:'actor_A',clip:{name:'A',frames:['a','b'],fps:4},start:0,end:3,offset:0,speed:100,behavior:'loop'}]};
const pair63Scene=()=>scene,pair63Index=(a,j)=>j%a.clip.frames.length,pair63SelectFrame=()=>{};
pair63Tracks(0);const old=PAIR63.trackCache.rows[0][0].button;
pair63Tracks(1);assert.equal(PAIR63.trackCache.rows[0][0].button,old);assert.equal(old['aria-pressed'],'false');assert.equal(PAIR63.trackCache.rows[0][1].button['aria-pressed'],'true');
scene.actors[0].speed=50;pair63Tracks(2);assert.notEqual(PAIR63.trackCache.rows[0][0].button,old);
"""
    r=subprocess.run([node,"-e",script],capture_output=True,text=True)
    ok(r.returncode==0,"playback clock, canvas reuse and timeline DOM reuse: "+r.stderr)
ok("im.loading='lazy';im.decoding='async'" in ui,"lazy timeline thumbnails")
im=Image.new("RGBA",(32,32),(20,50,90,128));uri=data_url(im)
doc={**F.default(),"width":32,"height":32,"pivot":[16,31],"frames":[uri,uri]}
for kind in ("png","atlas"):
    with patch.object(F,"validate",wraps=F.validate) as validate:
        raw=E.export(doc,kind)
        ok(validate.call_count==1,"single document validation for "+kind)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest=json.loads(z.read("animation.json"))
        records=next(iter(manifest["directions"].values()))["frames"]
        for frame in records:
            with Image.open(io.BytesIO(z.read(frame["file"]))) as result:
                x,y,w,h=frame["rect"]
                ok(result.crop((x,y,x+w,y+h)).tobytes()==im.tobytes(),"exact transparent pixels "+kind)
done("test_phase66f_rendering")
