"""Local environment recovery; separate from modular character checkpoints."""
import json, os, tempfile, threading, math
from pathlib import Path
from . import isometric_production as P, world

LOCK=threading.RLock()
LIMIT=100_000_000
PARAMS={"art_style","hd_size","gen_size","prompt","negative","checkpoint","lora","lora_weight","steps","cfg","seed","bg","mode","size","colors","palette","remove_bg","bg_tol","remove_shadow","crisp","clean","outline","sampler","kind","seamless"}

def validate(value):
    if not isinstance(value,dict) or value.get("version")!=1:raise ValueError("Invalid environment recovery version")
    doc=P.validate(value["kit"])
    params=value.get("params")
    if params is not None:
        if not isinstance(params,dict):raise ValueError("Invalid generation settings")
        params={k:v for k,v in params.items() if k in PARAMS}
        for v in params.values():
            if type(v) not in (str,int,float,bool) or (isinstance(v,str) and len(v)>8000) or (type(v) is float and not math.isfinite(v)):raise ValueError("Invalid generation setting")
        if not isinstance(params.get("checkpoint"),str) or not isinstance(params.get("lora"),str):raise ValueError("Missing model settings")
        params.update(body_base=False,n=1)
    candidate=value.get("candidate")
    if candidate is not None:
        pending=next((t for t in doc["tasks"] if not t["image"]),None)
        if not isinstance(candidate,dict) or not pending or candidate.get("id")!=pending["id"] or candidate.get("role")!=pending["role"]:raise ValueError("Candidate does not match pending task")
        im=candidate.get("image")
        if not isinstance(im,str) or len(im)>48_000_000:raise ValueError("Invalid candidate image")
        world.image(im)
        candidate=dict(id=pending["id"],role=pending["role"],image=im,seed=world.integer(candidate.get("seed"),0,4294967295,"seed"))
    return dict(version=1,kit=doc,params=params,candidate=candidate)

def save(root,value):
    clean=validate(value)
    data=json.dumps(clean,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
    if len(data)>LIMIT:raise ValueError("Environment recovery exceeds 100 MB")
    path=Path(root)/"environment_recovery"/"latest.json"
    with LOCK:
        path.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir=path.parent,suffix=".tmp")
        try:
            with os.fdopen(fd,"wb") as f:
                f.write(data);f.flush();os.fsync(f.fileno())
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    return {"saved":True}

def load(root):
    path=Path(root)/"environment_recovery"/"latest.json"
    with LOCK:
        if not path.exists():return None
        if path.stat().st_size>LIMIT:raise ValueError("Environment recovery exceeds 100 MB")
        return validate(json.loads(path.read_text(encoding="utf-8")))
