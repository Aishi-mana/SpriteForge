from _common import *
import numpy as np
from PIL import Image
from engine import anatomical_cutouts as A, modular
a=np.zeros((16,16,4),np.uint8)
a[4:12,4:8]=[100,80,60,255]
visible=Image.fromarray(a)
candidate=Image.new("RGBA",visible.size,(200,180,160,255))
mask=np.zeros((16,16),bool);mask[4:12,8:12]=True
out=A.blend_candidate(visible,candidate,mask)
b=np.asarray(out)
occupied=a[...,3]>0
ok(np.array_equal(b[occupied],a[occupied]),"visible exact")
ok(not b[...,3][~(occupied|mask)].any(),"background exact")
ok(100<b[6,8,0]<200 and b[6,11,0]==200,"seam blends only inferred RGB")
ok(np.asarray(A.blend_candidate(visible,candidate,mask,True))[6,8,0]==200,"pixel mode no blending")
rgba=np.zeros_like(a);rgba[mask]=[255,128,0,255]
m={"parts":[{"id":"head"}]}
rebuilt={}
A.apply_patches({"head":visible},rebuilt,{"head":Image.fromarray(rgba)},m,{"head":modular.png_uri(out)})
ok(m["parts"][0]["reviewed_patch"],"patch provenance")
try:
    A.apply_patches({"head":visible},{},{"head":Image.fromarray(rgba)},m,{"head":modular.png_uri(candidate)})
except ValueError:
    ok(True,"reject changed source")
else:
    ok(False,"reject changed source")
done("test_phase69f4_ai_overlap")
