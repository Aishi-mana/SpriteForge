from _common import *
from engine.quality_learning import QualityLearning, QualityLearningError
from engine import candidate_ranking as R
root=tmpdir();store=QualityLearning(root)
store.record("job-a","generate","rejected",42,["stray_pixels"],"edges need work")
store.record("job-b","generate","accepted",88,["stray_pixels"])
store.record("job-c","generate","accepted",91,["stray_pixels"])
summary=store.summary("generate");trend=summary["trends"][0]
ok(summary["samples"]==3 and trend["samples"]==3 and trend["accepted"]==2,"persistent issue outcome aggregation")
ok(trend["evidence"]=="developing" and trend["acceptance_rate"]==round(2/3,3),"sample-aware confidence and acceptance rate")
guided=R.recommendations({"issues":[{"code":"stray_pixels"}]},{"steps":25,"cfg":7},summary)
ok(len(guided["learned"])==1 and guided["learned"][0]["samples"]==3,"historical learning augments advisory recommendations")
cmp=store.compare("job-c","job-a")
ok(cmp["score_delta"]==49 and cmp["improved"] is True,"source and regenerated result comparison")
reloaded=QualityLearning(root)
ok(reloaded.history()["total"]==3,"feedback survives a new app session")
for args in [("x","generate","unknown",50,[],""),("x","generate","accepted",101,[],""),("x","generate","accepted",50,["not-real"],"")]:
 try:reloaded.record(*args);ok(False,"invalid feedback rejected")
 except QualityLearningError:ok(True,"invalid feedback rejected")
for i in range(1005):reloaded.record("bounded-%s"%i,"reference","needs_work",None,[],"")
ok(reloaded.history(limit=250)["total"]==1000,"feedback history is bounded")
done("test_phase74g_persistent_quality_learning")
