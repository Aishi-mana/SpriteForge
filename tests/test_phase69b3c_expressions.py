from _common import *
from engine import face_layers as F
face=F.validate({"role":"mouth","keys":{"custom":[[2,True],[0,False]]}})
ok(not F.active(face,"custom",0) and F.active(face,"custom",2),"custom stepped track")
layers=[{"id":"a"*32,"face":face}]
p=F.validate_presets([{"name":" Happy ","layers":["a"*32]}],layers)
ok(p[0]["name"]=="Happy","named expression preserved")
try:F.validate_presets([{"name":"bad","layers":["b"*32]}],layers);ok(False,"missing reference rejected")
except ValueError:pass
done("test_phase69b3c_expressions")
