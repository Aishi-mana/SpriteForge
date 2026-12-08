from PIL import Image, ImageDraw
from _common import *
install_fastapi_stubs()
from engine import jobs, main as M
root=tmpdir()
M.ROOT=root;M._JOBS=None;M._QUALITY_LEARNING=None
im=Image.new("RGBA",(16,16),(0,0,0,0));ImageDraw.Draw(im).rectangle([3,3,12,12],fill=(220,40,60,255))
def execute(kind,params,inputs,progress):
 return [{"sprite":data_url(im),"info":{"seed":params.get("seed",1)}}]
M._JOBS=jobs.Manager(root,execute)
parent=M._jobmgr().add("generate",{"prompt":"test","seed":1})
M._jobmgr().wait_idle(5)
ok(M.job_quality_feedback(parent["id"],{"outcome":"rejected","score":55,"issues":["stray_pixels"]})["outcome"]=="rejected","completed job accepts explicit quality feedback")
child=M.job_rerun(parent["id"],{"new_seed":True})
M._jobmgr().wait_idle(5)
M.job_quality_feedback(child["id"],{"outcome":"accepted","score":83,"issues":["stray_pixels"]})
comparison=M.job_quality_comparison(child["id"])
ok(comparison["score_delta"]==28 and comparison["improved"] is True,"regeneration comparison follows source job lineage")
summary=M.quality_learning_summary("generate")
ok(summary["samples"]==2 and summary["trends"][0]["acceptance_rate"]==0.5,"API exposes cross-session feedback trends")
try:M.job_quality_feedback("missing",{"outcome":"accepted"})
except Exception:ok(True,"unknown jobs cannot receive feedback")
else:ok(False,"unknown job feedback rejected")
M._jobmgr().shutdown();M._JOBS=None
done("test_phase74g_quality_feedback_api")
