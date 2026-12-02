"""Local review-gated character batch, one active character at a time."""
import json,os,tempfile,threading
from pathlib import Path
from . import modular_production as P
LOCK=threading.RLock()
LIMIT=100_000_000

def validate(value):
    if not isinstance(value,dict) or value.get("version")!=1:raise ValueError("Invalid batch")
    rows=value.get("characters")
    if not isinstance(rows,list) or not 1<=len(rows)<=4:raise ValueError("Select one to four characters")
    out=[]
    for row in rows:
        if not isinstance(row,dict):raise ValueError("Invalid batch character")
        p=P.plan(row.get("description"),row.get("groups"))
        c=row.get("checkpoint")
        if c is not None:
            c=P.restore_checkpoint(c)
            if c["description"]!=p["description"] or c["groups"]!=p["groups"]:raise ValueError("Checkpoint belongs to different production settings")
            status=P.production_status(c["description"],c["groups"],c["recipe"],True,bool(c["body_key"]))
            stage=status["next"]
        else:stage="identity"
        out.append({"description":p["description"],"groups":p["groups"],"checkpoint":c,"next":stage})
    return {"version":1,"characters":out}

def save(root,value):
    data=validate(value)
    raw=json.dumps(data,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    if len(raw)>LIMIT:raise ValueError("Batch exceeds 100 MB")
    path=Path(root)/"production_recovery"/"batch.json"
    with LOCK:
        path.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(dir=path.parent,suffix=".tmp")
        try:
            with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    return data

def load(root):
    path=Path(root)/"production_recovery"/"batch.json"
    with LOCK:
        if not path.exists():return None
        if path.stat().st_size>LIMIT:raise ValueError("Batch exceeds 100 MB")
        return validate(json.loads(path.read_text(encoding="utf-8")))
