from _common import *
from engine import modular_motion as M, custom_skeleton as C, custom_timeline as T
p=C.preset("humanoid")
for kind in M.TEMPLATES:
    clip=M.generate(p,kind,32,12,2)
    ok(clip["loop"] and clip["count"]==32,"loop settings")
    ok(sum(map(len,clip["tracks"].values()))<=512,"bounded tracks")
    ok(clip==M.generate(p,kind,32,12,2),"deterministic")
    q=C.validate({**p,"timeline":clip})
    ok(T.pose(q,0)["bones"]!=T.pose(q,8)["bones"],"motion changes pose")
ok("timeline" not in p,"source unchanged")
try:
    M.generate(C.preset("chain"),"walk")
except ValueError:
    pass
else:
    raise AssertionError("incompatible rig accepted")
done("test_phase69e1_motion")
