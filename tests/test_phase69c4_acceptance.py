from _common import *
import io,json,zipfile
from engine import modular as M, modular_rig as R, reconstructed_parts as P, face_generation as F
body,joints,_=synth_sprite()
w,h=body.size
patch=Image.new("RGBA",(w,h));patch.paste((231,101,88,255),(2,2,4,4))
recipe={"width":w,"height":h,"pixel":False,"layers":[{"category":"body","image":M.png_uri(body)},{"category":"other","image":M.png_uri(patch),"attachment":"head","occlusion":{"depth":"front"},"face":{"role":"clean_face"}},{"category":"hair_front","image":M.png_uri(patch)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"]}
ok(F.reference(recipe,"clean_face").tobytes()==body.tobytes(),"clean-face generation uses original")
ok(F.reference(recipe,"eyes").getpixel((2,2))==(231,101,88,255),"expression uses approved clean-face context")
with zipfile.ZipFile(io.BytesIO(P.bundle(recipe))) as z:
    manifest=json.loads(z.read("manifest.json"))
    ok(len(manifest["face"])==1 and len(manifest["equipment"])==1,"face and equipment sources included")
    ok("equipment/02.png" in z.namelist(),"equipment PNG exported")
    saved=json.loads(z.read("recipe.json"))
    ok(R.describe(saved)["saved_rig"],"round trip preserves fitted body")
frames,_=R.render(saved,"idle",3,softness=50)
ok(len(frames)==3,"exported recipe can animate")
done("test_phase69c4_acceptance")
