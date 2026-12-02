from _common import *
import numpy as np
from PIL import Image
from engine import anatomical_cutouts as A
body=Image.new("RGBA",(32,32),(180,120,90,255))
arr=np.zeros((32,32,4),np.uint8)
arr[10:20,5:16]=[100,80,60,255]
images={name:Image.new("RGBA",body.size) for name in A.PARTS}
images["head"]=Image.fromarray(arr)
m={"parts":[{"id":name} for name in A.PARTS],"joints":{j:[16,15] for joints in A.JOINTS.values() for j in joints}}
rebuilt,masks=A.reconstruct(body,images,m,4)
out=np.asarray(rebuilt["head"])
visible=arr[...,3]>0
added=np.asarray(masks["head"])[...,3]>0
ok(added.any(),"joint overlap inferred")
ok(np.array_equal(out[visible],arr[visible]),"source pixels preserved")
ok(np.array_equal(out[...,3]>0,visible|added),"mask matches additions")
ok(not rebuilt["waist"].getbbox(),"empty parts remain empty")
ok(not np.any(added & visible),"inference excludes visible part")
ok(m["reconstruction"]["radius"]==4,"radius provenance")
ok(A.reconstruct(body,images,m,0)[0] is images,"visible-only compatibility")
done("test_phase69f4_anatomy_reconstruction")
