from _common import *
from engine import semantic_parts as S,artwork_parts as P
ids=np.array([[0,1,2,3]])
scores=np.array([[.9,.8,.99,.5]])
labels,conf=S.map_predictions(ids,scores,{0:"Hair",1:"Face",2:"background",3:"l_arm_u"})
ok(labels[0,0]==P.PARTS.index("hair") and labels[0,1]==P.PARTS.index("head"),"semantic mapping")
ok(conf[0,2]==0 and conf[0,3]==128,"unknown class fallback and confidence")
root=tmpdir()
ok(S.readiness(root)["models"]==[],"missing model")
folder=root/S.FOLDER/"parser";folder.mkdir(parents=True)
for file in ("config.json","preprocessor_config.json","model.safetensors"):(folder/file).touch()
ok(S.readiness(root)["models"]==["parser"],"local checkpoint discovery")
done("test_phase69b_automatic")
