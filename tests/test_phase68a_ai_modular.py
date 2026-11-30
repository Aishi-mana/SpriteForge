"""AI-first Modular entry: run actual UI helper against fake queue/DOM."""
from _common import *
import subprocess
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* AI68A-START */")[1].split("/* AI68A-END */")[0]
js="""
const assert=require('assert'),nodes={},calls=[],imports=[];
function $(id){return nodes[id]||(nodes[id]={value:'',checked:false,disabled:false,children:[],append(...v){this.children.push(...v)},replaceChildren(){this.children=[]},style:{}})}
const document={createElement:tag=>$('element'+Math.random())};
const MD={recipe:{layers:[]}},MV67={busy:false},MK67={busy:false},LIB={busy:false};
let allow=true;
const confirm=()=>allow,slot67Busy=()=>false,mp67Focus=()=>{};
const mdAdd=async (...args)=>{imports.push(args);return true};
const genParams=()=>({checkpoint:'my-model',lora:'my-lora',art_style:'anime',prompt:'original',body_base:false,n:2,seed:3});
const collect=()=>({prompt:'original'}),checkModel=()=>true,J={method:'POST'};
const qPoll=()=>{},qRefresh=async()=>({jobs:[]}),qStatusText=()=> 'working';
let result={status:'done',results:[{sprite:'candidate',info:{pipeline:'hd',seed:3}}]};
const api=async(url,opt)=>{calls.push([url,opt]);return url==='/api/queue/add'?{id:'j'}:result};
"""+block+"""
(async()=>{
 $('prompt').value='Create prompt';$('genBodyBase').checked=true;ai68CopyPrompt();assert.equal($('ai68Prompt').value,'Create prompt');assert($('ai68Body').checked);
 $('ai68Prompt').value='';await ai68Generate();assert.equal(calls.length,0);
 $('ai68Prompt').value='my actual character';await ai68Generate();
 const payload=JSON.parse(calls[0][1].body);assert.equal(payload.kind,'generate');assert.equal(payload.params.prompt,'my actual character');assert.equal(payload.params.checkpoint,'my-model');assert.equal(payload.params.lora,'my-lora');assert.equal(payload.params.art_style,'anime');assert.equal(payload.params.n,2);assert(payload.params.body_base);
 assert.equal(imports.length,0);assert.equal($('ai68Candidates').children.length,1);assert(!AI68.busy);
 await $('ai68Candidates').children[0].children[1].onclick();assert.equal(imports[0][0],'candidate');assert.equal(imports[0][1],'body');assert.equal(imports[0][3],true);assert.equal(imports[0][4].pixel,false);
 MD.recipe.layers.push({category:'body'});allow=false;assert.equal(await ai68Use('another','Base'),false);assert.equal(imports.length,1);assert(!AI68.using);
 result={status:'error',error:'model unavailable'};await ai68Generate();assert($('ai68Status').textContent.includes('model unavailable'));assert(!AI68.busy&&!$('ai68Generate').disabled);
})().catch(e=>{console.error(e);process.exitCode=1});
"""
r=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(r.returncode==0,"AI candidate queue, shared settings, explicit import and failure recovery: "+r.stderr[-1000:])
primary=ui.split('<div class="sf62resultActions">')[1].split('</div>')[0]
ok('data-a="modular"' in primary,"Create primary result action")
ok('<details id="mp67BasePanel">' in ui,"optional mannequin collapsed")
ok('id="ai68Panel"' in ui and 'id="ai68Cancel"' in ui,"AI generation and cancellation visible")
done("test_phase68a_ai_modular")
