"""Deterministic CPU integration stress; disposable data, no real model or GPU."""
from _common import *
from engine import jobs as J,generate as G,video_jobs as V,projects as P,asset_library as L,library_backup as B,full_frame as F,full_frame_export as E,scenes as S
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from PIL import ImageDraw
import threading,time,zipfile

def wait(predicate,seconds=10):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if predicate():return True
        time.sleep(.02)
    return predicate()

root=tmpdir()
im=Image.new("RGBA",(32,32));ImageDraw.Draw(im).rectangle((8,4,23,28),fill=(30,100,200,180))
uri=data_url(im);calls=[]
def executor(kind,params,inputs,progress):
    # Same cancellation-aware GPU reservation used by native image jobs.
    G._job_context.cancelled=progress.cancelled
    try:
        with G._generation_slot():
            calls.append(params["seed"])
            progress(1,1)
            return [{"sprite":uri,"info":{"seed":params["seed"]}}]
    finally:G._job_context.cancelled=None
m=J.Manager(root,executor)
try:
    m.set_paused(True)
    def submit(seed):
        try:return m.add("generate",{"seed":seed})["id"]
        except J.JobError:return None
    with ThreadPoolExecutor(max_workers=8) as pool:
        ids=[v for v in pool.map(submit,range(60)) if v]
    ok(len(ids)==J.MAX_QUEUED and len(set(ids))==len(ids),"60 concurrent submissions respect 50-job capacity")
    ok(len(m.queue()["jobs"])==len(ids) and not calls,"paused queue remains inactive")
    # Simulate a cancellation write error: cancellation survives and Resume writes it.
    victim=ids[0];original=m._write
    def fail_cancel(row):
        if row["id"]==victim and row["status"]=="cancelled":raise OSError("disk full")
        return original(row)
    with patch.object(m,"_write",side_effect=fail_cancel):
        cancelled=m.cancel(victim)
        ok(cancelled["status"]=="cancelled" and cancelled["persistence_pending"],"waiting cancellation retained during disk error")
        ok(m.queue()["paused"] and m.queue()["worker_alive"],"storage error does not kill worker")
    m.set_paused(False)
    m.set_paused(True)
    # Cancel all other waiting entries before testing GPU contention with a fresh job.
    m.cancel_all()
    m.set_paused(False)
    ok(m.wait_idle(10),"queue settles after cancellation")
    ok(m.get(victim)["status"]=="cancelled" and not m.get(victim)["persistence_pending"],"cancel persisted on resume")
    before=len(calls)
    with V.operation("wan22-gguf") as v,G._lock:
        row=m.add("generate",{"seed":1000})
        ok(wait(lambda:m.queue()["running"]==row["id"]),"queued job waits behind video GPU reservation")
        m.cancel(row["id"])
        ok(wait(lambda:m.get(row["id"])["status"]=="cancelled"),"waiting GPU reservation cancelled without acquiring GPU")
        ok(len(calls)==before,"no cancelled inference")
        V.cancel(V.snapshot()["id"])
    ok(V.snapshot() is None and not G._lock.locked(),"video reservation and GPU lock released")
    last=m.add("generate",{"seed":1001})
    ok(m.wait_idle(10) and m.get(last["id"])["status"]=="done","next generation completes without restart")
    source=m.get(last["id"])["results"][0]["sprite"]
finally:
    m.shutdown()
    m.thread.join(5)
# Persistent history reopens without starting inference.
reopened=J.Manager(root,executor,start_worker=False)
ok(reopened.get(last["id"])["status"]=="done","completed history persists")
reopened.shutdown()
# Reuse generated artwork in a 32-frame animation and two-character scene.
frames=[source]*32
doc=F.validate({**F.default(),"name":"stress clip","width":32,"height":32,"pivot":[16,31],"frames":frames,"reference":source})
image=L.save(root,{"kind":"image","name":"source","image":source})
anim=L.save(root,{"kind":"animation","name":"clip","document":doc,"parent_id":image["id"],"relation":"generated_from"})
clip={k:doc[k] for k in ("name","fps","loop","pixel","pivot","frames")}
scene={"width":128,"height":96,"count":32,"fps":12,"actors":[
    {"id":"A","clip":clip,"x":32,"y":64,"end_x":48,"end_y":64},
    {"id":"B","clip":clip,"x":96,"y":64,"end_x":80,"end_y":64,"flip":True}]}
images,meta=S.render(scene)
ok(len(images)==32 and all(v.size==(128,96) for v in images),"two actors and 32 composited frames")
single,_=S.render(scene,17)
ok(single[0].tobytes()==images[17].tobytes(),"scene scrub matches render")
for i in range(3):
    P.save(root,"stress",{"settings":{"round":i},"images":{"ref":source},"full_frame":doc,"scene":scene})
    loaded=P.load(root,"stress")
    ok(loaded["settings"]["round"]==i and loaded["full_frame"]==doc,"repeated project roundtrip "+str(i))
P.recover_previous(root,"stress","stress recovered")
ok(P.load(root,"stress recovered")["settings"]["round"]==1,"latest previous save recovered independently")
for kind in ("png","atlas"):
    with zipfile.ZipFile(io.BytesIO(E.export(doc,kind))) as z:
        manifest=json.loads(z.read("animation.json"))
        records=manifest["directions"]["S"]["frames"]
        ok(len(records)==32 and manifest["fps"]==doc["fps"] and manifest["pivot"]==doc["pivot"],kind+" retains timing and frames")
        record=records[-1];x,y,w,h=record["rect"]
        with Image.open(io.BytesIO(z.read(record["file"]))) as out:
            ok(out.crop((x,y,x+w,y+h)).tobytes()==im.tobytes(),kind+" exact RGBA")
backup=io.BytesIO();ok(B.export(root,backup)==2,"library backup includes source and animation")
backup.seek(0);restored=B.restore(root,backup)
ok(restored["imported"]==2 and restored["remapped"]==2,"backup restores copies without overwrite")
ok(L.integrity(root)["verified"]==4,"original and restored immutable checksums verified")
target=L._entry(root,anim["id"])/"payload.json"
original=target.read_bytes();target.write_bytes(original+b" ")
try:B.export(root,io.BytesIO(),anim["id"]);ok(False,"modified sealed asset backup")
except ValueError:ok(True,"backup rejects stored checksum mismatch")
target.write_bytes(original)
ok(not L.integrity(root)["issues"],"original payload restored in fixture")
done("test_phase66j_stress")
