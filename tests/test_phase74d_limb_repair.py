from _common import *
from PIL import Image
import numpy as np
from engine import limb_repair as R, modular
source=Image.new("RGBA",(16,16),(100,120,140,180))
candidate=Image.new("RGBA",(16,16),(200,50,20,255))
mask=np.zeros((16,16),bool)
mask[4:8,5:9]=True
out=R.preserve(source,candidate,mask)
a=np.asarray(source);b=np.asarray(out)
ok(np.array_equal(a[~mask],b[~mask]),"outside repair mask exactly preserved")
ok(np.array_equal(a[...,3],b[...,3]),"alpha exactly preserved")
ok(np.all(b[mask,:3]==[200,50,20]),"masked colors updated")
ok(source.getpixel((5,4))==(100,120,140,180),"source unchanged")
d=R.report(source,mask,out)
ok(d["masked_pixels"]==16 and d["changed_pixels"]==16,"repair metrics accurate")
ok(modular.decode(d["sprite"]).size==source.size,"registered dimensions preserved")
try:R.preserve(source,Image.new("RGBA",(2,2)),mask)
except ValueError:ok(True,"wrong candidate canvas rejected")
else:ok(False,"wrong candidate canvas accepted")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok("Repair selected part with AI" in ui,"repair entry point")
ok("t!==ticket||stamp!==maStamp()" in ui,"stale repair result guard")
ok("part,image:candidate" in ui,"explicit replacement integration")
done("test_phase74d_limb_repair")
