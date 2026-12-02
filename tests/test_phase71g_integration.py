from _common import *
import tempfile,io,json,zipfile
from PIL import Image
from engine import modular,isometric_checkpoint as C,isometric_production as P,isometric_layout as L,isometric_map as M,isometric_export as E
ground=modular.png_uri(Image.new("RGBA",(16,16),(70,140,80,255)))
path=modular.png_uri(Image.new("RGBA",(16,16),(160,130,90,255)))
kit=P.plan(dict(theme="Forest",tasks=["ground","path"],tw=64,th=32,style="anime"))
for t,img in zip(kit["tasks"],[ground,path]):t.update(image=img,seed=42)
with tempfile.TemporaryDirectory() as root:
    C.save(root,dict(version=1,kit=kit,params=dict(checkpoint="model",lora=""),candidate=None))
    restored=C.load(root)["kit"]
    doc=dict(format="spriteforge-map",version=5,projection="isometric",width=4,height=4,tile_width=64,tile_height=32,tiles=[],cells=[-1]*16,collision=[False]*16)
    d=L.propose(dict(map=doc,kit=restored,seed=3,density=0))["map"]
    d["levels"][0]=2;d["cliff_mode"]="custom";d["cliff_texture"]=path
    d=M.validate(d)
    with zipfile.ZipFile(io.BytesIO(E.bundle(dict(map=d,kit=restored,webp=True)))) as z:
        m=json.loads(z.read("manifest.json"));layout=json.loads(z.read("native-layout.json"))
        faces=m["map"]["cliff_faces"]
        ok(len(faces)==2 and layout["cliff_faces"]==faces,"native side geometry")
        ok("Cliff0_0" in z.read("spriteforge-map.tscn").decode(),"Godot face placement")
        ok("cliff_faces" in z.read("Editor/SpriteForgeImporter.cs").decode(),"Unity face placement")
        for face in faces:
            a=m["assets"][face["asset"]]
            im=Image.open(io.BytesIO(z.read(a["png"]))).convert("RGBA")
            ok(a["kind"]=="cliff_face" and im.getchannel("A").getextrema()==(0,255),"baked side sprite with transparency")
        ok(M.validate(json.loads(z.read("editable-map.json")))==d,"editable material roundtrip")
        ok(z.testzip() is None,"archive integrity")
done("test_phase71g_integration")
