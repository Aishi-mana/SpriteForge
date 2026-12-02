from _common import *
import tempfile
from engine import production_batch as B
data={"version":1,"characters":[{"description":"Knight","groups":[]},{"description":"Mage","groups":["hair"]}]}
with tempfile.TemporaryDirectory() as root:
    ok(B.load(root) is None,"empty batch store")
    saved=B.save(root,data)
    ok(len(saved["characters"])==2 and all(r["next"]=="identity" for r in saved["characters"]),"new entries independently pending")
    ok(B.load(root)==saved,"batch round trip")
    try:B.save(root,{"version":1,"characters":[]})
    except ValueError:ok(True,"invalid batch rejected")
    else:ok(False,"invalid batch rejected")
    ok(B.load(root)==saved,"valid batch preserved")
done("test_phase69f9_batch_tracking")
