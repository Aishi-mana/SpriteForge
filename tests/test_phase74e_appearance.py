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
done("test_phase74e_appearance")
