from _common import *
from PIL import Image, ImageDraw
from engine import asset_quality as Q, modular

def inspect(im,kind="sprite",reference=None):
    return Q.inspect(modular.png_uri(im),kind,modular.png_uri(reference) if reference is not None else None)

def codes(report):
    return {i["code"] for i in report["issues"]}

blank=Image.new("RGBA",(64,64))
ok(inspect(blank)["score"]==0 and "empty" in codes(inspect(blank)),"empty image detected")
clean=blank.copy()
ImageDraw.Draw(clean).rectangle((16,12,48,52),fill=(255,255,255,255))
ok(inspect(clean)["score"]==100,"clean isolated sprite")
opaque=Image.new("RGBA",(64,64),(30,30,30,255))
ok({"edge_contact","no_clear_background"}<=codes(inspect(opaque)),"opaque background and edge warnings")
ok(inspect(opaque,"artwork")["score"]==100,"full canvas artwork not penalized for background")
detached=clean.copy()
ImageDraw.Draw(detached).rectangle((2,2,8,8),fill=(255,255,255,255))
ok("detached_regions" in codes(inspect(detached,"body")),"disconnected anatomy warning")
ok("detached_regions" not in codes(inspect(detached,"layer")),"layer does not assume single connected subject")
ref=blank.copy()
ImageDraw.Draw(ref).rectangle((16,12,48,52),fill=(0,0,0,255))
ok("reference_color_shift" in codes(inspect(clean,reference=ref)),"reference color comparison")
ok("reference_color_shift" not in codes(inspect(clean,reference=clean)),"identical reference color")
soft=Image.new("RGBA",(64,64),(0,0,0,100))
ImageDraw.Draw(soft).rectangle((16,12,48,52),fill=(255,255,255,255))
ok("soft_alpha" in codes(inspect(soft)),"partial alpha warning")
try:Q.inspect("invalid")
except ValueError:ok(True,"invalid input rejected")
else:ok(False,"invalid input accepted")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok("pr74aAttach(c,d.sprite,'sprite')" in ui,"Create result hook")
ok("pr74aAttach(wrap,src,kind===" in ui,"Modular review hook")
ok("pr74aCoverage(parts.length,MG72D.missing)" in ui,"anatomical coverage shown")
ok("if(!details.isConnected)return" in ui,"detached candidate response ignored")
done("test_phase74a_asset_quality")
