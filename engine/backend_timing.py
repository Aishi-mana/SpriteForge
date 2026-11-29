"""Bounded, process-local backend wall-clock timing; no prompts, paths or image data."""
import threading
import time
from contextlib import contextmanager

_LOCK = threading.Lock()
_LAST = {}
_NAMES = frozenset(("image", "qwen", "neta", "wan", "wan-control"))

class Trace:
    def __init__(self, backend):
        self.backend = backend
        self.started = self.previous = time.monotonic()
        self.stages = {}
        self.cache_hit = None

    def mark(self, stage):
        now = time.monotonic()
        self.stages[stage] = round(self.stages.get(stage, 0) + max(0, now-self.previous), 3)
        self.previous = now

    def finish(self, success):
        if self.backend not in _NAMES:
            return
        now = time.monotonic()
        row = {"backend": self.backend, "success": bool(success),
               "seconds": round(max(0, now-self.started), 3),
               "stages": dict(self.stages), "cache_hit": self.cache_hit}
        with _LOCK:
            _LAST[self.backend] = row

@contextmanager
def measure(backend):
    trace = Trace(backend)
    success = False
    try:
        yield trace
        success = True
    finally:
        trace.finish(success)

def snapshot():
    with _LOCK:
        return {k: {**v, "stages": dict(v["stages"])} for k,v in _LAST.items()}
