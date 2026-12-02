from _common import *
from pathlib import Path
from PIL import Image
from engine import modular_production as P, modular as M
d=P.identity_prompts("Silver-haired elven mage in black and gold","Keep green eyes")
ok("Silver-haired elven mage" in d["identity"],"identity description retained")
ok("black and gold" not in d["base"],"outer outfit prompt not copied into base")
ok("Keep green eyes" in d["base"],"additional identity notes")
im=Image.new("RGBA",(64,64))
im.paste((123,98,87,255),(20,10,40,54))
source=M.png_uri(im)
r=P.prepare_candidate(source,{"crop":True,"padding":4})
ok(r["size"]==[28,52],"transparent crop and padding")
ok(M.decode(r["sprite"]).crop((4,4,24,48)).tobytes()==im.crop((20,10,40,54)).tobytes(),"foreground preserved")
ok(r["warnings"],"review warning present")
ui=(Path(__file__).resolve().parents[1]/"ui/index.html").read_text(encoding="utf-8")
ok("images:{ref:identity.image}" in ui,"reference generation uses approved identity")
ok("await ai68Use(p.data.sprite" in ui,"explicit prepared body acceptance")
done("test_phase69f2_identity_base")
