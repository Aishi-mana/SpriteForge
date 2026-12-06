from _common import *
import numpy as np
from PIL import Image
from engine import anatomy_quality as Q
body=Image.new("RGBA",(32,32),(100,100,100,255))
ids=np.zeros((32,32),int)
scores=np.ones((32,32),float)
ids[2:6,2:6]=1
ids[10:14,10:14]=1
ids[20:24,20:24]=2
scores[20:24,20:24]=.2
names={0:"background",1:"left_hand",2:"mouth",3:"right arm"}
report=Q.inspect(body,ids,scores,names,"test")
warnings={w["part"]:w for w in report["warnings"]}
ok(warnings["left hand"]["kind"]=="fragmented","fragmented hand flagged")
ok(warnings["left hand"]["region"]==[2,2,12,12],"warning localized")
ok(warnings["mouth"]["kind"]=="not_detected","low confidence warning")
ok(warnings["mouth"]["region"]==[20,20,4,4],"low confidence location retained")
ok(warnings["right arm"]["region"] is None,"missing detection has no fabricated box")
ok("eyes" in report["unsupported"],"unsupported eye class not treated as missing")
try:Q.inspect(body,ids,scores,{0:"background"},"test")
except ValueError:ok(True,"unsupported parser rejected")
else:ok(False,"unsupported parser accepted")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok("ctx.strokeRect(...region)" in ui,"localized canvas overlay")
ok("ticket!==PR74B.ticket||stamp!==maStamp()" in ui,"stale review guarded")
done("test_phase74b_anatomy_quality")
