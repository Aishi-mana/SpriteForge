from _common import *
from PIL import Image, ImageDraw
import numpy as np
from engine import animation_quality as A, modular

def frame(color=(100,100,100,255),x=4):
    im=Image.new("RGBA",(24,24))
    ImageDraw.Draw(im).rectangle((x,4,x+11,15),fill=color)
    return modular.png_uri(im)

normal=frame()
flash=frame((240,20,20,255))
d=A.inspect([normal,normal,flash,normal,normal],True,True)
ok(d["frames"][2]["flicker"]>.045,"transient flicker detected")
ok(d["loop_score"]==100,"identical loop boundary")
ok(A.inspect([normal,frame(x=10),normal],False,True)["frames"][1]["drift_pixels"]==6,"centroid movement measured")
ok(A.inspect([normal,normal,normal,flash],True)["warnings"]!=[],"abrupt loop boundary warned")
ok(A.inspect([normal,normal],False)["loop_score"] is None,"nonloop has no seam score")
out=A.refine([normal,flash,normal],1,[5,5,4,4],1)
a=np.asarray(modular.decode(flash));b=np.asarray(modular.decode(out["image"]))
mask=np.zeros((24,24),bool);mask[5:9,5:9]=True
ok(out["changed_pixels"]==16,"localized color correction")
ok(np.array_equal(a[~mask],b[~mask]),"outside rectangle exactly preserved")
ok(np.array_equal(a[...,3],b[...,3]),"alpha exactly preserved")
ok(np.max(np.abs(a.astype(int)-b.astype(int)))<=48,"bounded correction")
ok(A.refine([normal,flash,normal],1,[5,5,4,4],0)["changed_pixels"]==0,"zero strength unchanged")
try:A.refine([normal,flash,normal],0,[5,5,4,4])
except ValueError:ok(True,"nonloop endpoint rejected")
else:ok(False,"nonloop endpoint accepted")
done("test_phase74f_animation_quality")
