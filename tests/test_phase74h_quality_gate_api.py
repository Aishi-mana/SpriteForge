from _common import *
install_fastapi_stubs()
from engine import main as M
from fastapi import HTTPException
rows=[{"index":0,"score":91,"eligible":True,"issues":[]},{"index":1,"score":68,"eligible":True,"issues":[{"code":"stray_pixels"}]},{"index":2,"score":20,"eligible":False,"issues":[{"code":"empty"}]}]
r=M.asset_quality_gate({"ranked":rows})
ok([x["status"] for x in r["decisions"]]==["pass","review","retry"],"API returns pass, review and retry decisions")
ok(r["approval_required"] is True and r["recommended"]==0,"API keeps approval explicit and recommends passing candidate")
ok(r["counts"]=={"pass":1,"review":1,"retry":1},"API returns aggregate decision counts")
ok(all(x["reasons"] and x["approval_required"] for x in r["decisions"]),"API returns explanation and approval guard per candidate")
r2=M.asset_quality_gate({"ranked":rows,"policy":{"min_score":65,"max_issues":1,"review_margin":5}})
ok(r2["decisions"][1]["status"]=="pass","API honors custom thresholds")
for body in ({"ranked":[]},{"ranked":[{"score":101,"eligible":True,"issues":[]}]},{"ranked":rows,"policy":{"min_score":101}}):
 try: M.asset_quality_gate(body); ok(False,"invalid API request rejected")
 except HTTPException as e: ok(e.status_code==400,"invalid API request returns HTTP 400")
done("test_phase74h_quality_gate_api")
