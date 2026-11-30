from _common import *
from engine import reference_motion as R, custom_skeleton as C
p=C.preset("humanoid")
ref={"version":1,"size":[200,100],"fps":15,"loop":False,"frames":[{"torso":[[.5,.7],[.5,.4]],"right_arm":[[.5,.4],[.7,.4]]},{"torso":[[.5,.7],[.65,.7]],"right_arm":[[.65,.7],[.65,.9]]}]}
d=R.transfer(p,ref)
ok(d["timeline"]["fps"]==15 and d["timeline"]["count"]==2,"reference timing preserved")
ok(d["mapped"]==2,"mapped bones")
ok(abs(d["timeline"]["tracks"]["torso"][1]["angle"]-90)<1e-5,"world rotation converted")
ok(abs(d["timeline"]["tracks"]["right_arm"][1]["angle"])<1e-5,"parent rotation removed")
ok("timeline" not in p,"source unchanged")
try:R.transfer(p,{**ref,"frames":[ref["frames"][0],{"torso":[[.5,.5],[.5,.5]]}]})
except ValueError:pass
else:raise AssertionError("invalid reference accepted")
done("test_phase69e6_reference_motion")
