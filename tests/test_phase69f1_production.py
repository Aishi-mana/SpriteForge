from _common import *
from pathlib import Path
from engine import modular_production as P
p=P.plan("Silver-haired mage")
ids={t["id"] for t in p["tasks"]}
ok(set(P.BODY_PARTS)<=ids and len(P.BODY_PARTS)==15,"complete bilateral body manifest")
ok({"front_hair","back_hair","underwear","outfit","eyes_closed","equipment","package"}<=ids,"optional asset groups")
seen=set()
for t in p["tasks"]:
    ok(t["id"] not in seen and set(t["depends"])<=seen,"ordered dependencies")
    ok(t["status"]=="planned","no fictitious output")
    seen.add(t["id"])
ok("outfit" not in {t["id"] for t in P.plan("Mage",[])["tasks"]},"optional groups")
ui=(Path(__file__).resolve().parents[1]/"ui/index.html").read_text(encoding="utf-8")
ok("fresh?mdDefault():MD.recipe" in ui and "if(fresh)mdLoad(r)" in ui,"fresh import staged")
ok("mf69ResetTiming();CS.profile.timeline" in ui,"facial timing reset on successful generation")
ok("return ['Open intelligent animation','animate']" in ui,"guided handoff")
done("test_phase69f1_production")
