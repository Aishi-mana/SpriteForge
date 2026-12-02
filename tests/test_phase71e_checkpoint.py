from _common import *
import tempfile
from PIL import Image
from engine import isometric_checkpoint as C,isometric_production as P,modular
im=modular.png_uri(Image.new("RGBA",(32,32),(70,140,80,255)))
kit=P.plan(dict(theme="Forest",tasks=["ground","path"],tw=64,th=32,style="anime"))
candidate=dict(id="ground",role="ground",image=im,seed=42)
value=dict(version=1,kit=kit,params=dict(checkpoint="model",lora="",seed=42),candidate=candidate)
with tempfile.TemporaryDirectory() as root:
    ok(C.load(root) is None,"empty recovery")
    ok(C.save(root,value)["saved"],"atomic save")
    c=C.load(root)
    ok(c["candidate"]==candidate and c["params"]["seed"]==42,"pending candidate and settings recovered")
    try:C.save(root,{**value,"candidate":{**candidate,"id":"path"}})
    except ValueError:ok(True,"reject mismatched candidate")
    else:ok(False,"reject mismatched candidate")
    ok(C.load(root)==c,"previous checkpoint retained")
    kit["tasks"][0].update(image=im,seed=42)
    C.save(root,{**value,"candidate":None})
    restored=C.load(root)
    ok(restored["kit"]["tasks"][0]["image"]==im and restored["kit"]["tasks"][1]["image"] is None,"approved asset and remaining work recovered")
    ok(restored["candidate"] is None,"approved candidate cleared")
done("test_phase71e_checkpoint")
