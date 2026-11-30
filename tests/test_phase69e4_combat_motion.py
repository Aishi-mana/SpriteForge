from _common import *
from engine import combat_motion as M, custom_skeleton as C, custom_timeline as T
p=C.preset("humanoid")
for move in M.MOVES:
    d=M.generate(p,[move],16)
    q=C.validate({**p,"timeline":d["timeline"]})
    ok(not q["timeline"]["loop"],"combat clip is one shot")
    ok(T.pose(q,0)["bones"]==T.pose(q,15)["bones"],"returns to ready pose")
    ok(T.pose(q,0)["bones"]!=T.pose(q,d["phases"][0]["impact"])["bones"],"impact differs")
d=M.generate(p,["slash","thrust","block"],24)
ok(len(d["phases"])==3 and d["phases"][2]["end"]==23,"ordered combo phases")
ok(sum(map(len,d["timeline"]["tracks"].values()))<=512,"key budget")
left=M.generate(p,["punch"],16,side="left")
ok("left_arm" in left["timeline"]["tracks"] and "right_arm" not in left["timeline"]["tracks"],"mirrored attack")
ok("timeline" not in p,"source unchanged")
for moves,count in ((["slash","kick"],8),(["unknown"],16)):
    try:M.generate(p,moves,count)
    except ValueError:pass
    else:raise AssertionError("invalid combat accepted")
done("test_phase69e4_combat_motion")
