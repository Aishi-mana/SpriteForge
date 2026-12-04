from _common import *
import numpy as np
from engine import rig
base={name:np.eye(3) for name in rig.BONE_NAMES}
pivots={"l_upper_arm":[10,10],"l_forearm":[10,20]}
p=np.array([10.,30.,1.])
out=rig.fine_hierarchy(base,pivots,{"l_upper_arm":90},0,1)
ok(np.allclose(out["l_arm_l"]@p,[-10,10,1]),"forearm inherits upper arm rotation")
ok(np.allclose(out["r_arm_l"],np.eye(3)),"opposite arm unchanged")
out=rig.fine_hierarchy(base,pivots,{"l_upper_arm":90,"l_forearm":-90},0,1)
ok(np.allclose(out["l_arm_l"]@p,[0,20,1]),"child local rotation composes with parent")
out=rig.fine_hierarchy(base,pivots,{},0,1)
ok(all(np.allclose(out[k],v) for k,v in base.items()),"zero keys preserve standard pose")
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
ok("also move their downstream joints" in ui,"hierarchy described in inspector")
done("test_phase73g_final_hierarchy")
