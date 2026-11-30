"""Phase 68B: preparation preserves source pixels; reference workflow contracts."""
from _common import *
from engine import modular as M, modular_prepare as P
from PIL import Image
im=Image.new("RGBA",(40,50))
im.paste((200,40,80,255),(10,12,30,42))
uri=M.png_uri(im)
d=P.prepare(uri,{"crop":True,"padding":3,"pixel":True})
out=M.decode(d["sprite"])
ok(out.size==(26,36) and d["source_bounds"]==[10,12,30,42],"crop and transparent padding without scaling")
ok(out.crop((3,3,23,33)).tobytes()==im.crop((10,12,30,42)).tobytes(),"exact source foreground preserved")
ok(out.getpixel((0,0))[3]==0 and d["pixel"],"transparent padding and sampling metadata")
ok(M.decode(P.prepare(uri,{"crop":False})["sprite"]).tobytes()==im.tobytes(),"no crop leaves source pixels unchanged")
flat=Image.new("RGBA",(40,50),"white");flat.paste((20,40,150,255),(10,12,30,42))
clean=P.prepare(M.png_uri(flat),{"cleanup":True,"crop":True,"padding":3})
ok(clean["removed"]==1400 and M.decode(clean["sprite"]).size==(26,36),"optional connected background cleanup")
for options in [{"padding":129},{"crop":"yes"},{"tolerance":0}]:
    try:P.prepare(uri,options);ok(False,"invalid settings")
    except ValueError:ok(True,"invalid settings rejected")
try:P.prepare(M.png_uri(Image.new("RGBA",(32,32))),{});ok(False,"empty source")
except ValueError:ok(True,"empty source rejected")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok('data-a="modularprep"' in ui and 'id="ab68Panel"' in ui,"visible preparation entry")
ok("kind:'reference',params,ui,images:{ref}" in ui,"existing reference queue without procedural skeleton")
ok("if(ticket!==AB68.ticket)return" in ui and "AB68.prepared=null" in ui,"stale preparation guard")
ok("modularReference:'image'" in ui,"shared library reference picker")
done("test_phase68b_prepare")
