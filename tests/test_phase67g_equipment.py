from _common import *
from engine import modular as M,modular_assets as A,body_base as B,modular_rig as R,equipment_layout as E
from PIL import Image
import subprocess
p=B.preset(size=128,pose="t_pose");body=B.render(**p)
recipe={"width":128,"height":128,"pixel":True,"layers":[{"name":"body","category":"body","image":M.png_uri(body)}]}
rig=R.describe(recipe);recipe["rig"]={"body_key":rig["body_key"],"joints":B.describe(p)["joints"]}
clean,_=M.validate(recipe)
for profile,kind in E.TARGETS.items():
    category=A.PROFILES[profile][0]
    for side in ("left","right"):
        spec=A.asset_profile(category,profile,side)
        rect,mask,meta=E.guide(clean,body,profile,side)
        t=meta["equipment_target"]
        ok(spec["attachment"] in M.ATTACHMENTS and mask.size==body.size and mask.getbbox()==rect,"registered equipment "+profile+" "+side)
        ok(t["joint_source"]=="saved_rig" and t["kind"]==kind,"verified equipment target")
left=E.guide(clean,body,"weapon","left")[2]["equipment_target"]["point"]
right=E.guide(clean,body,"weapon","right")[2]["equipment_target"]["point"]
ok(left==B.describe(p)["joints"]["l_wrist"] and right==B.describe(p)["joints"]["r_wrist"] and left[0]<right[0],"selected canvas wrist")
ok(A.asset_profile("outfit","pauldron","left")["attachment"]=="l_arm_u","shoulder attachment")
ok(A.asset_profile("accessory","shield","right")["attachment"]=="r_arm_l","shield attachment")
stale={**clean,"rig":{**clean["rig"],"body_key":"0"*64}}
ok(E.guide(stale,body,"weapon","right")[2]["equipment_target"]["joint_source"]=="estimated_joints","stale rig fallback")
try:E.guide(clean,body,"unknown");ok(False,"reject invalid profile")
except ValueError:ok(True,"reject invalid profile")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
block=ui.split("/* EQUIPMENT67-START */")[1].split("/* EQUIPMENT67-END */")[0]
js="""
const assert=require('assert');const $=()=>({});
"""+block+"""
assert.deepStrictEqual(eq67Offset([80,90],[100,100],[20,30],100,false),[60,60]);
assert.deepStrictEqual(eq67Offset([80,90],[100,100],[20,30],50,true),[40,75]);
assert.throws(()=>eq67Offset([80,90],[100,100],[101,30],100,false));
"""
res=subprocess.run(["node","-e",js],capture_output=True,text=True)
ok(res.returncode==0,"anchor transform math "+res.stderr[-500:])
done("test_phase67g_equipment")
