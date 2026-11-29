from _common import *
from engine import body_base as B,body_parts as S,modular as M,main
from PIL import Image,ImageChops
from fastapi import HTTPException
import io,json,zipfile
for view,pose,pixel in (("front","a_pose",True),("side","neutral",False),("back","t_pose",False),("three_quarter","a_pose",True)):
    p=B.preset(size=128,aspect="portrait",view=view,pose=pose,pixel=pixel)
    src=B.render(**p);uri=M.png_uri(src)
    original,parts,manifest=S.separate(p,uri)
    ok(len(parts)==14 and original.tobytes()==src.tobytes(),"14 registered parts and unchanged original")
    assembled=Image.new("RGBA",src.size)
    for name in S.PARTS:
        item=parts[name]
        ok(all(im.size==src.size for im in item.values()),"registered "+name)
        ok(item["reconstructed"].getchannel("A").getbbox() is not None,"full geometry "+name)
        assembled.alpha_composite(item["visible"])
    ok(assembled.getchannel("A").tobytes()==src.getchannel("A").tobytes(),"exact rest alpha")
    mask=src.getchannel("A").point(lambda v:255 if v else 0)
    ok(ImageChops.multiply(ImageChops.difference(assembled.convert("RGB"),src.convert("RGB")),Image.merge("RGB",(mask,mask,mask))).getbbox() is None,"exact visible color")
    ok(sum(x["inferred_pixels"] for x in manifest["parts"])>0,"inferred joint coverage distinguished")
    ok(all(0<=x["pivot"][0]<src.width and 0<=x["pivot"][1]<src.height for x in manifest["parts"]),"pivot registration")
p=B.preset(size=64);im=B.render(**p);uri=M.png_uri(im)
d=main.character_body_parts({"preset":p,"image":uri,"part":"l_hand"})
ok(set(d)=={"visible","reconstructed","hidden","manifest"},"preview endpoint")
with zipfile.ZipFile(io.BytesIO(S.bundle(p,uri))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok(len(z.namelist())==44 and all(row[k] in z.namelist() for row in manifest["parts"] for k in ("visible","reconstructed","hidden")),"complete portable bundle")
im.putpixel((0,0),(255,0,0,255))
for body in ({"preset":p,"image":M.png_uri(im)},{"preset":p,"image":uri,"part":"bogus"},{"image":uri}):
    try:main.character_body_parts(body);ok(False,"reject invalid provenance or part")
    except HTTPException as e:ok(e.status_code==400,"reject invalid provenance or part")
done("test_phase67c_body_parts")
