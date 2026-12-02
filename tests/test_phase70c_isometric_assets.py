from _common import *
from PIL import Image, ImageDraw
from engine import isometric_assets as A, world
base=dict(theme="Forest village",subject="Oak",role="tree",style="anime",light="upper right",tw=64,th=32,profile={"notes":"muted watercolor","palette":["#557744"],"accents":True})
p=A.prompt(base)
ok(all(s in p for s in ("Forest village","Oak","upper right","64:32","muted watercolor","#557744","orthographic isometric")),"shared art direction and projection")
ground={**base,"role":"ground","subject":"Grass"}
ok("no perspective" in A.prompt(ground) and "seamless square" in A.prompt(ground),"flat source avoids double projection")
im=Image.new("RGBA",(32,32));ImageDraw.Draw(im).rectangle((8,4,23,27),fill=(40,100,30,255))
out=world.image(A.normalize(im,base,(255,255,255),40))
ok(out.size==(18,26) and out.getchannel("A").getextrema()==(0,255),"transparent prop cropped with rim")
out=world.image(A.normalize(im,ground,(255,255,255),40))
ok(out.size==(32,32) and out.getchannel("A").getextrema()==(255,255),"ground remains opaque")
for patch in ({"role":"invalid"},{"tw":0},{"light":"invalid"},{"subject":""}):
    try:A.settings({**base,**patch})
    except ValueError:ok(True,"invalid settings rejected")
    else:ok(False,"invalid settings rejected")
done("test_phase70c_isometric_assets")
