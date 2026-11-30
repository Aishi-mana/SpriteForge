"""68C: visible pixel partition, correction, bounded reconstruction, portable ZIP."""
from _common import *
from engine import artwork_parts as P, modular as M
import numpy as np
import io,json,zipfile
from PIL import Image
im=Image.new("RGBA",(64,80))
im.paste((140,90,50,255),(20,5,44,73))
im.putpixel((20,5),(140,90,50,80))
recipe={"width":64,"height":80,"pixel":False,"layers":[{"category":"body","image":M.png_uri(im)}]}
body,labels,key,joints,valid,pixel=P.split(recipe)
original=np.asarray(body)
recombined=np.zeros_like(original)
for part in P.PARTS:
    arr=np.asarray(P.part_image(body,labels,part))
    selected=arr[...,3]>0
    recombined[selected]=arr[selected]
ok(np.array_equal(recombined,original),"every visible pixel assigned exactly once including partial alpha")
body,labels,*_=P.split(recipe,[["hair",30,10,4]])
ok(labels[10,30]==P.PARTS.index("hair"),"manual correction")
ok(P.preview(recipe,[["hair",30,10,4]],"hair")["parts"][-3]["pixels"]>0,"preview counts")
visible,mask,pixel,key=P.reconstruction_inputs(recipe,[["hair",30,10,4]],"hair",[25,5,14,14])
ok(not np.any(mask & (np.asarray(visible)[...,3]>0)),"visible pixels protected")
def fake(*args,**kwargs):
    return Image.new("RGB",args[6].size,(20,30,40))
# inpaint receives image as sixth positional argument (index 6 after prompt/negative).
out,info=P.reconstruct(visible,mask,pixel,fake,"ckpt","",1,"loras","prompt","negative",.55,20,5,0,512,art_style="custom")
a,b=np.asarray(visible),np.asarray(out)
ok(np.array_equal(a[~mask],b[~mask]),"reconstruction changes only approved mask")
ok(np.all(b[mask,3]==255),"inferred region explicitly opaque")
with zipfile.ZipFile(io.BytesIO(P.bundle(recipe))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok(len(manifest["parts"])==len(P.PARTS) and "original.png" in z.namelist(),"portable visible parts")
try:P.reconstruction_inputs(recipe,[],"torso",[0,0,64,80]);ok(False,"oversized mask")
except ValueError:ok(True,"oversized mask rejected")
done("test_phase68c_artwork_parts")
