from _common import *
from engine import modular_motion as M, custom_skeleton as C
p=C.preset("humanoid")
r=M.interpret("Wave gently with the left hand")
ok(r["kind"]=="wave" and r["side"]=="left" and r["intensity"]==.35,"gentle left wave")
clip=M.generate(p,**{k:v for k,v in r.items() if k!="warnings"})
ok("left_forearm" in clip["tracks"] and "right_forearm" not in clip["tracks"],"left wave targets left arm")
ok(M.interpret("walk slowly and confidently")["fps"]==8,"slow walk timing")
ok(M.interpret("walk slowly and confidently")["warnings"],"unsupported modifier reported")
ok(M.interpret("run with exaggerated movements")["intensity"]==1.65,"strong motion")
ok(M.interpret("idle keep lower body still")["scope"]=="upper","upper scope")
for prompt in ("dance","walk then run","do not wave","walk with legs still","wave left and right"):
    try:M.interpret(prompt)
    except ValueError:pass
    else:raise AssertionError("unexpected acceptance: "+prompt)
done("test_phase69e2_motion_language")
