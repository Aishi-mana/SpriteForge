from _common import *
from engine import video_jobs as V, jobs as J, generate as G
from unittest.mock import patch
import threading
with V.operation("wan22-gguf") as first:
    s=V.snapshot()
    ok(s["cancel_mode"]=="stop_owned_worker" and s["can_cancel"],"Wan cancellation capability")
    try:
        with V.operation("LTX"):pass
        ok(False,"duplicate video operation")
    except RuntimeError:ok(True,"duplicate video rejected")
    V.cancel(s["id"])
    try:V.commit(first);ok(False,"cancelled result")
    except V.Cancelled:ok(True,"cancel before commit discards result")
ok(V.snapshot() is None,"video released after failure")
with V.operation("LTX") as second:
    try:V.cancel(s["id"]);ok(False,"stale cancel")
    except ValueError:ok(True,"stale identity cannot cancel next video")
    ok(V.snapshot()["cancel_mode"]=="discard_after_finish","LTX safe discard capability")
    V.commit(second)
    try:V.cancel(V.snapshot()["id"]);ok(False,"already committed")
    except ValueError:ok(True,"cancel after commit rejected")
G._job_context.cancelled=lambda:True
try:
    with G._generation_slot():ok(False,"cancelled slot")
except RuntimeError:ok(True,"cancelled job never acquires GPU")
finally:G._job_context.cancelled=None
ok(not G._lock.locked(),"GPU lock not leaked")
uri=data_url(Image.new("RGBA",(8,8)))
manager=J.Manager(tmpdir(),lambda *a:[{"sprite":uri,"info":{"seed":77}}],start_worker=False)
job=manager.add("generate",{"seed":-1})
row=manager._read(job["id"]);row["status"]="running";manager._write(row)
original=J._png_bytes
def cancel_during_save(value):
    manager.cancel(job["id"])
    return original(value)
with patch.object(J,"_png_bytes",side_effect=cancel_during_save):
    manager._run_one(row)
ok(manager.get(job["id"])["status"]=="cancelled" and not manager.get(job["id"])["results"],"late cancellation discards staged result")
ok(not list(manager._jdir(job["id"]).glob("r*.png")),"cancelled output cleaned")
job=manager.add("generate",{"seed":-1})
row=manager._read(job["id"]);row["status"]="running";manager._write(row);manager._run_one(row)
retry=manager.rerun(job["id"])
ok(manager.get(retry["id"])["params"]["seed"]==77,"random-seed rerun uses recorded seed")
manager.shutdown()
done("test_phase66g_jobs")
