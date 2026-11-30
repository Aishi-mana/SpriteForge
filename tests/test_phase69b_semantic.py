"""Phase 69B opt-in semantic mask import, confidence and manual correction."""
from _common import *
from engine import artwork_parts as P,modular as M
from PIL import Image
import numpy as np
im=Image.new("RGBA",(64,80))
im.paste((40,90,160,255),(18,3,46,76))
recipe={"width":64,"height":80,"pixel":False,"layers":[{"category":"body","image":M.png_uri(im)}]}
body,geom,key,joints,valid,pixel=P.split(recipe)
ids=np.zeros((80,64),dtype=np.uint8)
scores=np.zeros_like(ids);scores[3:24,18:46]=250
mask=P.encode_semantic_mask(ids,scores)
detected={"model":"test-segmenter","palette":["hair"],"mask":mask}
body,labels,*_=P.split(recipe,detected=detected,confidence=.65)
ok(labels[10,30]==P.PARTS.index("hair"),"AI-supplied class on alpha pixels")
ok(np.array_equal(labels[50:70],geom[50:70]),"low-confidence geometric fallback")
body,corrected,*_=P.split(recipe,[["head",30,10,3]],detected=detected)
ok(corrected[10,30]==P.PARTS.index("head"),"manual correction overrides semantic suggestion")
p=P.preview(recipe,[["head",30,10,3]],"head",detected=detected)
ok(p["parts"][P.PARTS.index("head")]["pixels"]>0 and p["visible"].startswith("data:image/png"),"review preview")
p=P.semantic_preview(recipe,detected,part="hair")
ok(p["source"]=="semantic" and p["accepted"]>0 and p["model"]=="test-segmenter","semantic provenance")
original=np.asarray(body);merged=np.zeros_like(original)
for part in P.PARTS:
    arr=np.asarray(P.part_image(body,corrected,part))
    selected=arr[...,3]>0;merged[selected]=arr[selected]
ok(np.array_equal(original,merged),"no modified or dropped artwork pixels")
for invalid in [
    {"model":"bad","palette":["hair"],"mask":P.encode_semantic_mask(np.ones((80,64),dtype=np.uint8))},
    {"model":"bad","palette":["hair"],"mask":P.encode_semantic_mask(np.zeros((20,20),dtype=np.uint8))},
    {"model":"","palette":["hair"],"mask":mask}
]:
    try:P.split(recipe,detected=invalid);ok(False,"bad semantic mask rejected")
    except ValueError:pass
done("test_phase69b_semantic")
