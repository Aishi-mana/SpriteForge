from _common import *
from engine import motion_quality as Q, custom_skeleton as C
p=C.preset("humanoid")
p["timeline"]={"name":"jitter","count":5,"fps":12,"loop":False,"tracks":{"torso":[{"frame":i,"angle":a,"curve":"linear"} for i,a in enumerate([0,0,90,0,0])]}}
r=Q.refine(p,(128,128),.5,45)
ok(r["before"]["peak_rotation"]==90,"rotation jump detected")
ok(r["after"]["peak_rotation"]<90 and r["changed"]>0,"smoothing reduces jump")
ok(p["timeline"]["tracks"]["torso"][2]["angle"]==90,"source unchanged")
ok(r["timeline"]["tracks"]["torso"][0]["angle"]==0 and r["timeline"]["tracks"]["torso"][-1]["angle"]==0,"endpoints preserved")
p["timeline"]["tracks"]["torso"][1]["curve"]="step"
ok(Q.refine(p,(128,128),.5,45)["changed"]==0,"stepped tracks preserved")
p["timeline"]["loop"]=True
p["timeline"]["tracks"]["torso"][-1]["angle"]=100
ok(any(i["kind"]=="loop_jump" for i in Q.inspect(p,(128,128))["issues"]),"loop boundary checked")
done("test_phase69e7_motion_quality")
