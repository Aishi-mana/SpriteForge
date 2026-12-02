"""Single latest local checkpoint, atomic replacement and bounded reads."""
import json,os,tempfile,threading
from pathlib import Path
from . import modular_production as P
LOCK=threading.RLock()
LIMIT=100_000_000

def save(root,value):
    clean=P.restore_checkpoint(value)
    data=json.dumps(clean,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    if len(data)>LIMIT:raise ValueError("Production checkpoint exceeds 100 MB")
    path=Path(root)/"production_recovery"/"latest.json"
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
    path=Path(root)/"production_recovery"/"latest.json"
    with LOCK:
        if not path.exists():return None
        if path.stat().st_size>LIMIT:raise ValueError("Production checkpoint exceeds 100 MB")
        return P.restore_checkpoint(json.loads(path.read_text(encoding="utf-8")))
