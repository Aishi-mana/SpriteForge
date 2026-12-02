from _common import *
import tempfile
from PIL import Image
from engine import modular as M, modular_production as P, production_checkpoint_store as S
im=M.png_uri(Image.new("RGBA",(32,32),(180,120,90,255)))
recipe={"width":32,"height":32,"pixel":False,"layers":[{"category":"body","image":im}]}
c=P.checkpoint("Hero",["hair"],recipe,{"description":"Hero","image":im,"pixel":False},True)
with tempfile.TemporaryDirectory() as root:
    ok(S.load(root) is None,"empty recovery")
    ok(S.save(root,c)["saved"],"atomic checkpoint save")
    ok(S.load(root)["body_key"]==c["body_key"],"recover reviewed body")
    try:S.save(root,{**c,"body_key":"bad"})
    except ValueError:ok(True,"reject invalid replacement")
    else:ok(False,"reject invalid replacement")
    ok(S.load(root)["body_key"]==c["body_key"],"previous checkpoint survives invalid replacement")
done("test_phase69f8_autosave")
