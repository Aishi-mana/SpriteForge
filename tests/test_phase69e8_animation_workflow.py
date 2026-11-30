from _common import *
from pathlib import Path
from PIL import Image
from engine import body_base as B, modular as M, modular_binding as MB, modular_motion as MM, combat_motion as CM, expression_motion as E, motion_quality as Q, custom_skeleton as C, custom_timeline as T
preset=B.preset()
body=B.render(**preset)
w,h=body.size
overlay=M.png_uri(Image.new("RGBA",(4,4),(10,20,30,255)))
recipe={"width":w,"height":h,"pixel":preset["pixel"],"layers":[{"name":"Body","category":"body","image":M.png_uri(body)},{"name":"Hair","category":"hair_front","image":overlay,"attachment":"head"}]}
p=MB.bind(recipe,preset)["profile"]
source=M.png_uri(M.render(p["modular_recipe"]))
motion=MM.locomotion(p,(w,h),"walk",8,12,1,.75)
p=C.validate({**p,**motion})
ok(len(p["ik"])==2,"equipped walk has two IK chains")
p=E.generate(p,"none",{},True)["profile"]
ok(p["modular_recipe"]["layers"][-1]["motion"]["mode"]=="spring","hair secondary motion")
frames,meta=T.render(source,p,8,True)
ok(len(frames)==8 and meta["fps"]==12,"equipped walk renders")
q=Q.refine(p,(w,h),.35)
ok(q["timeline"]["count"]==8,"refinement preserves timing")
ok(q["after"]["max_contact_error"]<=q["before"]["max_contact_error"]+.001,"contact safeguard")
combat=CM.generate(p,["slash","block"],10)
p=C.validate({**p,"timeline":combat["timeline"],"ik":[]})
frames,meta=T.render(source,p,8,True)
ok(len(frames)==10 and not meta["loop"],"equipped combo renders")
ok(M.render(p["modular_recipe"]).tobytes()==M.decode(source).tobytes(),"rest artwork unchanged")
ui=(Path(__file__).resolve().parents[1]/"ui/index.html").read_text(encoding="utf-8")
for id in ("me69Panel","mc69Panel","mf69Panel","mr69Panel","mq69Panel"):
    ok('id="'+id+'"' in ui and "mw69Open('"+id+"')" in ui,"guided panel "+id)
done("test_phase69e8_animation_workflow")
