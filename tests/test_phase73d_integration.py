from _common import *
from pathlib import Path
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
def block(name):
    start=ui.index("async function "+name+"(")
    return ui[start:ui.index("\n",start)]
for name in ("sp61Generate","pf61Generate","ca61Generate"):
    code=block(name)
    ok("revision=PR73C.revision,origin=mode" in code and code.index("pr73CanDisplay(")<code.index("box.replaceChildren()"),name+" guards stale and empty results before replacing candidates")
video=ui[ui.index("async function ffVideoGenerate("):ui.index("async function ffAlphaCheck(")]
ok("ffVideoDiscard()" not in video,"regeneration retains previous video until success")
ok(video.index("if(!blob.size)")<video.index("URL.revokeObjectURL(FF.videoUrl)"),"empty replacement cannot discard previous video")
ok("previous video retained" in video,"failed generation feedback")
recovery=ui[ui.index("async function pf8Recover("):ui.index("/* MG72F-START */")]
ok("identity!==PB69.identity" in recovery and "description!==$('pf69Prompt').value" in recovery and "groups!==JSON.stringify" in recovery,"recovery checks identity, prompt and groups before replacing recipe")
ok("Automatic joints only." in ui and "anatomical separation not reviewed" in ui,"guided animation distinguishes automatic rig from reviewed separation")
done("test_phase73d_integration")
