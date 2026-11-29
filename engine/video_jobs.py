"""One transient video request, with identity-bound cancellation and no retained media."""
import threading
import time
import uuid
from contextlib import contextmanager

_LOCK=threading.Lock()
_ACTIVE=None

class Cancelled(RuntimeError):
    pass

@contextmanager
def operation(model):
    global _ACTIVE
    backend="wan" if model in ("wan22-gguf","wan22-fun5b") else "animatediff" if isinstance(model,str) and model.startswith("animatediff/") else "ltx"
    with _LOCK:
        if _ACTIVE is not None:
            raise RuntimeError("A video job is already active; finish or cancel it first")
        job={"id":uuid.uuid4().hex,"backend":backend,"started":time.monotonic(),"cancel":threading.Event(),"committed":False}
        _ACTIVE=job
    try:
        yield job
    finally:
        with _LOCK:
            if _ACTIVE is job:_ACTIVE=None

def snapshot():
    with _LOCK:
        if _ACTIVE is None:return None
        j=_ACTIVE
        return {"id":j["id"],"backend":j["backend"],"seconds":round(time.monotonic()-j["started"],1),
                "cancel_requested":j["cancel"].is_set(),"can_cancel":not j["committed"],
                "cancel_mode":"stop_owned_worker" if j["backend"]=="wan" else "discard_after_finish"}

def cancel(job_id):
    with _LOCK:
        if _ACTIVE is None or _ACTIVE["id"]!=job_id or _ACTIVE["committed"]:
            raise ValueError("This video job is no longer cancellable")
        _ACTIVE["cancel"].set()

def commit(job):
    """Linearize result delivery against cancellation."""
    with _LOCK:
        if job["cancel"].is_set():raise Cancelled("Video generation cancelled; result discarded")
        job["committed"]=True
