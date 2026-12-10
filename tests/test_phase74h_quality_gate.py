from _common import *
from engine.quality_gate import evaluate
rows=[{"index":0,"score":92,"eligible":True,"issues":[]},{"index":1,"score":72,"eligible":True,"issues":[{"code":"stray_pixels"}]},{"index":2,"score":31,"eligible":False,"issues":[{"code":"empty"}]}]
r=evaluate(rows)
ok([x["status"] for x in r["decisions"]]==["pass","review","retry"],"pass/review/retry decisions are deterministic")
ok(r["counts"]=={"pass":1,"review":1,"retry":1},"gate aggregates outcomes")
ok(r["recommended"]==0 and r["approval_required"] is True,"pass recommendation never auto-approves")
ok(evaluate(rows,{"min_score":70,"max_issues":1,"review_margin":10})["decisions"][1]["status"]=="pass","custom policy applies")
for p in ({"min_score":101},{"max_issues":-1},{"review_margin":31},{"other":1},{"critical_issues":["unknown"]}):
 try: evaluate(rows,p); ok(False,"invalid policy rejected")
 except ValueError: ok(True,"invalid policy rejected")
for bad in ([{"score":101,"eligible":True,"issues":[]}],[{"score":50,"eligible":True,"issues":[{"code":"fake"}]}],[]):
 try: evaluate(bad); ok(False,"invalid candidate data rejected")
 except ValueError: ok(True,"invalid candidate data rejected")
done("test_phase74h_quality_gate")