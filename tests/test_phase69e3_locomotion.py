from _common import *
from engine import modular_motion as M, custom_skeleton as C, custom_timeline as T, custom_ik as I
p=C.preset("humanoid")
size=(128,128)
for kind in ("walk","run"):
    d=M.locomotion(p,size,kind,12,12,1,1)
    q=C.validate({**p,**d})
    ok(len(q["ik"])==2,"two leg chains")
    for c in q["ik"]:
        ok(len(c["keys"])==12 and c["locks"],"editable keys and contact intervals")
        ok(c["end"] not in q["timeline"]["tracks"],"no competing shin track")
        for lock in c["locks"]:
            for frame in range(lock["start"],lock["end"]+1):
                goal,locked=I.at_frame(c,frame)
                ok(locked and goal==lock["target"],"stance target constant")
    for frame in range(12):
        _,_,reports=I.solve(T.pose(q,frame),size,frame)
        ok(all(np.isfinite(r["error"]) for r in reports),"finite IK solve")
        ok(all(r["error"]<1e-3 for r in reports if r["locked"]),"reachable stance target")
    short=M.locomotion(p,size,kind,12,12,1,.25)
    ok(short["ik"]!=d["ik"],"stride affects trajectories")
ok("ik" not in p and "timeline" not in p,"source unchanged")
try:M.locomotion(p,size,"walk",4)
except ValueError:pass
else:raise AssertionError("short gait accepted")
done("test_phase69e3_locomotion")
