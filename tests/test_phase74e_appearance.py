from _common import *
from PIL import Image, ImageDraw
from engine import appearance_quality as A, modular
def image(color,offset=0,hole=False):
    im=Image.new("RGBA",(40,40))
    d=ImageDraw.Draw(im)
    d.rectangle((4+offset,4,23+offset,23),fill=color)
    if hole:d.rectangle((8+offset,8,19+offset,19),fill=(0,0,0,0))
    return modular.png_uri(im)
a=image((240,20,20,255))
same=A.compare(a,image((240,20,20,255),8))
ok(same["palette_similarity"]==100 and same["shape_similarity"]==100,"translation invariant")
different=A.compare(a,image((20,20,240,255)))
ok(different["palette_similarity"]==0 and bool(different["warnings"]),"palette mismatch")
shape=A.compare(a,image((240,20,20,255),hole=True),"hair")
ok(shape["shape_similarity"]<65 and shape["kind"]=="hair","silhouette mismatch")
try:A.compare(a,modular.png_uri(Image.new("RGBA",(8,8))))
except ValueError:ok(True,"empty reference rejected")
else:ok(False,"empty reference accepted")
import numpy as np
regions=A.compare_regions(a,a)
ok(set(regions)=={"hair","face","outfit"},"approximate region coverage")
ok(all(v["palette_similarity"]==100 for v in regions.values()),"identical region palettes")
before=np.asarray(modular.decode(a))
after=np.asarray(modular.decode(A.correct_palette(a,image((20,20,240,255)),1)))
ok(np.array_equal(before[...,3],after[...,3]),"correction preserves alpha")
ok(np.array_equal(before[before[...,3]==0],after[before[...,3]==0]),"transparent pixels preserved")
ok(np.max(np.abs(before.astype(int)-after.astype(int)))<=48,"bounded correction")
ok(np.array_equal(before,np.asarray(modular.decode(A.correct_palette(a,a,0)))),"zero strength unchanged")
im=Image.new("RGBA",(8,8),(100,100,100,255))
ref=Image.new("RGBA",(8,8),(140,120,80,255))
ids=np.zeros((8,8),int);ids[:2]=1;ids[2:4]=2;ids[4:]=3
confidence=np.ones((8,8));confidence[0,0]=.2
masks=A.semantic_masks(im,ids,confidence,{0:"background",1:"hair",2:"face",3:"upper-clothes"})
ok(set(masks)=={"hair","face","outfit"},"explicit semantic region aliases")
ok(not masks["hair"][0,0] and not masks["hair"][2,0],"confidence and region isolation")
out=np.asarray(modular.decode(A.masked_palette(im,ref,masks["hair"],masks["hair"],1)))
original=np.asarray(im)
ok(np.array_equal(out[~masks["hair"]],original[~masks["hair"]]),"outside semantic mask preserved exactly")
ok(np.array_equal(out[...,3],original[...,3]),"semantic correction preserves alpha")
ok(np.all(out[masks["hair"],:3]==[140,120,80]),"masked palette adjustment")
ok(not A.semantic_masks(im,ids,confidence,{1:"skin"}),"generic skin is not mislabeled as face")
from engine import semantic_parts
from unittest.mock import patch
with patch.object(semantic_parts,"predict_images",return_value=[(ids,confidence,{1:"hair",2:"face",3:"shirt"})]*2):
    report=A.semantic_compare(modular.png_uri(im),modular.png_uri(ref),"unused","mock",region="outfit")
    ok(set(report["regions"])=={"hair","face","outfit"} and "corrected" in report,"paired semantic report and correction")
    ok("eyes" in report["unavailable"],"unsupported regions explicitly reported")
done("test_phase74e_appearance")
