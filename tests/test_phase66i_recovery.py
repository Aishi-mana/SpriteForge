from _common import *
from engine import generate as G,jobs as J,recovery as R
from unittest.mock import patch
from types import SimpleNamespace
import threading,time
ok(R.advice("CUDA out of memory")["code"]=="memory","OOM guidance")
ok(R.advice(PermissionError("locked"))["code"]=="storage","permissions guidance")
ok(R.advice("GPU busy")["code"]=="busy","busy guidance")
ok(R.advice("app was closed")["code"]=="interrupted","interrupted guidance")
fake=SimpleNamespace(cuda=SimpleNamespace(empty_cache=lambda:(_ for _ in ()).throw(RuntimeError("allocator failed"))))
G._cache.update(key=("fake",),pipe=object(),cn_name="fake")
try:
    with G._generation_slot(),G._recover_pipeline(fake,"test"):
        raise RuntimeError("original OOM")
except RuntimeError as e:ok(str(e)=="original OOM","cleanup cannot hide original exception")
ok(G._cache["pipe"] is None and not G._lock.locked(),"failed pipeline cleared and lock released")
ok("cleanup failed" in R.recent()[0]["cleanup"],"cleanup failure recorded")
root=tmpdir();uri=data_url(Image.new("RGBA",(8,8)));calls=[]
def executor(*args):
    calls.append(1)
    return [{"sprite":uri,"info":{"seed":7}}]
manager=J.Manager(root,executor)
manager.set_paused(True)
job=manager.add("generate",{"seed":7})
original=manager._write
def fail_finish(row):
    if row["status"]=="done":raise OSError("disk full")
    return original(row)
try:
    with patch.object(manager,"_write",side_effect=fail_finish):
        manager.set_paused(False)
        end=time.monotonic()+5
        while not manager.storage_error and time.monotonic()<end:time.sleep(.02)
        q=manager.queue()
        ok(q["paused"] and q["pending_writes"]==1 and q["worker_alive"],"metadata failure pauses live worker")
        ok(manager.get(job["id"])["persistence_pending"],"unsaved record explicitly flagged")
        try:manager.set_paused(False);ok(False,"resume with disk failure")
        except J.JobError:ok(True,"resume blocked until persistence succeeds")
    manager.set_paused(False)
    ok(manager.wait_idle(5) and len(calls)==1,"resume writes record without rerunning inference")
    ok(manager.get(job["id"])["status"]=="done" and not manager.get(job["id"])["persistence_pending"],"result and metadata recovered")
    next_job=manager.add("generate",{"seed":8})
    ok(manager.wait_idle(5) and manager.get(next_job["id"])["status"]=="done","worker processes next job")
finally:manager.shutdown()
done("test_phase66i_recovery")
