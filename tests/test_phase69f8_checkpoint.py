from _common import *
from PIL import Image
from engine import modular as M, modular_production as P
im=M.png_uri(Image.new("RGBA",(32,32),(180,120,90,255)))
recipe={"width":32,"height":32,"pixel":False,"layers":[{"category":"body","image":im}]}
identity={"description":"Hero","image":im,"pixel":False}
c=P.checkpoint("Hero",["hair"],recipe,identity,True)
ok(bool(c["body_key"]),"reviewed body fingerprint")
ok(P.restore_checkpoint(c)["body_key"]==c["body_key"],"checkpoint round trip")
try:P.restore_checkpoint({**c,"body_key":"bad"})
except ValueError:ok(True,"invalid body fingerprint rejected")
else:ok(False,"invalid body fingerprint rejected")
done("test_phase69f8_checkpoint")
