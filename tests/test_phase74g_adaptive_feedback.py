from _common import *
from engine import candidate_ranking as R
params={"gen_size":768,"steps":25,"cfg":7.0}
row={"issues":[{"code":"edge_contact"},{"code":"stray_pixels"},{"code":"reference_color_shift"}]}
d=R.recommendations(row,params)
ok(d["parameters"]["gen_size"]==832,"size recommendation bounded increment")
ok(d["parameters"]["steps"]==30,"combined steps deltas are deterministic")
ok(d["parameters"]["cfg"]==6.2,"combined cfg deltas are deterministic")
ok(len(d["prompt_additions"])==3,"targeted prompt guidance")
ok(params=={"gen_size":768,"steps":25,"cfg":7.0},"input params immutable")
plan=R.retry_plan(row,params,2)
ok(plan["attempt"]==2 and not plan["automatic_changes"],"retry plan is advisory")
ok(plan["strategy"]=="targeted-adjustment","targeted retry strategy")
empty=R.retry_plan({"issues":[]},params)
ok(empty["strategy"]=="fresh-seed-review","fallback retry strategy")
try:R.retry_plan(row,params,4)
except ValueError:ok(True,"retry budget enforced")
else:ok(False,"retry budget exceeded")
done("test_phase74g_adaptive_feedback")
