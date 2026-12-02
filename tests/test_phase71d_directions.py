from _common import *
import shutil,subprocess
html=(ROOT/"ui"/"index.html").read_text(encoding="utf-8")
node=shutil.which("node")
if node:
    def section(a,b):return html.split(a,1)[1].split(b,1)[0]
    js=section("/*ISO70-ELEVATION-START*/","/*ISO70-ELEVATION-END*/")+section("/*ISO70I-MOVE-START*/","/*ISO70I-MOVE-END*/")+section("/*ISO71D-DIRECTION-START*/","/*ISO71D-DIRECTION-END*/")+r"""
const assert=require('assert');
const ISO70_KEYS={ArrowLeft:[0,1],ArrowRight:[0,-1],ArrowUp:[-1,0],ArrowDown:[1,0]};
assert.deepStrictEqual([[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]].map(d=>iso71Direction(...d)),['se','sw','nw','ne','s','n','e','w']);
const clips={'walk:se':{id:1},'walk:nw':{id:2},idle:{id:3},'action:n':{id:4}};
assert.strictEqual(iso71Resolve(clips,'walk','nw').clip.id,2);
assert.strictEqual(iso71Resolve(clips,'walk','nw').mirror,1);
assert.strictEqual(iso71Resolve(clips,'run','se').clip.id,1);
assert.strictEqual(iso71Resolve(clips,'idle','n').mirror,null);
assert.strictEqual(iso71Resolve(clips,'action','n').clip.id,4);
assert.strictEqual(iso71Resolve(clips,'action','n').exact,true);
assert.strictEqual(iso71Resolve({},'action','n'),null);
assert.deepStrictEqual(iso71Input(new Set(['ArrowDown','ArrowLeft','Shift']),true),[1,1]);
assert.deepStrictEqual(iso71Input(new Set(['Shift','ArrowDown','ArrowLeft']),false),[1,0]);
assert.strictEqual(iso71Input(new Set(['ArrowDown','ArrowUp']),true),null);
const m={w:2,h:2,cells:Array(4).fill('a'),solid:Array(4).fill(false),levels:Array(4).fill(0),stairs:{},props:[]};
assert(iso71CanMove(m,0,0,1,1,true));m.solid[1]=true;assert(!iso71CanMove(m,0,0,1,1,true));m.solid[1]=false;m.levels[3]=1;assert(!iso71CanMove(m,0,0,1,1,true));
console.log('PASS');
"""
    p=tmpdir()/"directions.js";p.write_text(js,encoding="utf-8")
    result=subprocess.run([node,str(p)],capture_output=True,text=True)
    ok(result.returncode==0 and "PASS" in result.stdout,"directional clips and movement "+result.stderr)
else:ok(True,"Node unavailable; directional regression skipped")
done("test_phase71d_directions")
