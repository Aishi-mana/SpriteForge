"""Actionable error categories; no automatic inference retry or settings changes."""
import errno
import time
from collections import deque
from threading import Lock

_LOCK=Lock()
_EVENTS=deque(maxlen=20)

def advice(error):
    message=str(error).lower()
    if "cancelled" in message or "canceled" in message:
        return {"code":"cancelled","hint":"Wait for cleanup to finish, then retry if needed."}
    if "out of memory" in message or "cuda_error_out_of_memory" in message or "outofmemoryerror" in message:
        return {"code":"memory","hint":"Wait until the GPU is idle, release unused cache or unload the cached model, close other GPU apps and retry. Lower resolution or variations only if you choose."}
    if "device-side assert" in message or "illegal memory access" in message or "cuda error" in message:
        return {"code":"cuda","hint":"Check the GPU and driver in Diagnostics. A damaged CUDA context may require restarting SpriteForge; do not repeatedly retry."}
    if getattr(error,"errno",None)==errno.ENOSPC or "disk full" in message or "no space left" in message or "not enough space" in message:
        return {"code":"storage","hint":"Free disk space, keep your saved assets, then resume the queue or retry the save."}
    if isinstance(error,PermissionError) or "permission denied" in message or "access is denied" in message or "sharing violation" in message:
        return {"code":"storage","hint":"Check folder write permissions and close programs locking the files, then retry."}
    if "gpu busy" in message or "gpu is busy" in message or "already active" in message:
        return {"code":"busy","hint":"Wait for the active job or request cancellation from the shared job toolbar."}
    if "timed out" in message or "timeout" in message or "time limit" in message or "minute limit" in message:
        return {"code":"timeout","hint":"Check the backend log and resource usage. Retry only once the worker has stopped."}
    if "missing" in message or "not found" in message or "not ready" in message or "modulenotfounderror" in message or "no module named" in message:
        return {"code":"setup","hint":"Check the selected model, local runtime and required files in Model setup or Diagnostics."}
    if "interrupted" in message or "app was closed" in message:
        return {"code":"interrupted","hint":"Use Re-run in history after reviewing the saved inputs; interrupted jobs are not automatically restarted."}
    return {"code":"unknown","hint":"Review the original error and Diagnostics. Retry only after resolving the cause."}

def record(operation,error,cleanup=None):
    item={"operation":operation,"time":time.time(),**advice(error),"cleanup":cleanup}
    with _LOCK:_EVENTS.append(item)

def recent():
    with _LOCK:return [dict(item) for item in reversed(_EVENTS)]
