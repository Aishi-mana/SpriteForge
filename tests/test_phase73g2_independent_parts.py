from _common import *
from PIL import Image, ImageDraw
import numpy as np
from engine import anatomical_cutouts as A, rig, modular
tracks=A.validate_tracks({"walk":{part:[[0,0],[.5,30]] for part in A.PARTS}})
ok(len(tracks["walk"])==15,"all 15 local tracks accepted")
im=Image.new("RGBA",(96,128))
ImageDraw.Draw(im).rectangle((20,10,76,118),fill=(180,120,90,255))
j=rig.autoplace(im)
part=Image.new("RGBA",im.size)
x,y=map(int,j["l_shoulder"])
ImageDraw.Draw(part).rectangle((x,y,x+8,y+18),fill=(200,140,90,255))
surfaces=[("l_upper_arm","l_arm_u",j["l_shoulder"],part,0)]
a,_=rig.render(im,j,[],"idle",4,pad=20,ss=1,force_hd=True,fine_surfaces=surfaces)
b,_=rig.render(im,j,[],"idle",4,pad=20,ss=1,force_hd=True,fine_surfaces=surfaces,fine_tracks={"l_upper_arm":[[0,0],[.5,45]]})
ok(not np.array_equal(np.asarray(a[2]),np.asarray(b[2])),"upper-arm key changes rendered artwork")
replacement=Image.new("RGBA",im.size,(10,20,30,255))
rebuilt={"l_upper_arm":part}
manifest={"parts":[{"id":"l_upper_arm"}]}
A.apply_replacements(rebuilt,manifest,{"l_upper_arm":modular.png_uri(replacement)})
ok(np.array_equal(np.asarray(rebuilt["l_upper_arm"]),np.asarray(replacement)) and manifest["parts"][0]["replacement"],"replacement applied and marked")
ok(part.getpixel((0,0))[3]==0,"original source preserved")
for bad in [Image.new("RGBA",(2,2),(1,2,3,255)),Image.new("RGBA",im.size)]:
    try:A.apply_replacements(rebuilt,manifest,{"l_upper_arm":modular.png_uri(bad)})
    except ValueError:ok(True,"invalid replacement rejected")
    else:ok(False,"invalid replacement accepted")
done("test_phase73g2_independent_parts")
