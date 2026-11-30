from _common import *
from pathlib import Path
from engine import custom_skeleton as C, rig_quality as Q
p=C.preset("chain")
p["bones"][1]["angle"]=150
r=Q.inspect(p,(96,96))
ok(r["binding"]=="rigid" and r["mesh"] is None,"rigid report has no mesh metrics")
ok(any(j["bone"]==p["bones"][1]["id"] for j in r["joints"]),"flag identifies editable bone")
ok(r["attachments"]==[],"free rig has no attachments")
root=Path(__file__).resolve().parents[1]
ui=(root/"ui/index.html").read_text(encoding="utf-8")
api=(root/"engine/main.py").read_text(encoding="utf-8")
ok('/api/custom_skeleton/quality' in ui and '/api/custom_skeleton/quality' in api,"inspection route wired")
ok('cq69Flag(id)' in ui and 'CS.quality=null' in ui,"warning overlay and invalidation wired")
done("test_phase69d7_rig_usability")
