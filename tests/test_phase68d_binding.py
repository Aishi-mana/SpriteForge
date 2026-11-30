"""Saved artwork binding survives validation and drives standard renderer."""
from _common import *
from engine import modular as M, modular_rig as R, artwork_parts as P, rig
from unittest.mock import patch
body,joints,ovr=synth_sprite()
w,h=body.size
recipe={"width":w,"height":h,"pixel":True,"layers":[{"category":"body","image":M.png_uri(body)}]}
d=R.describe(recipe)
recipe["rig"]={"body_key":d["body_key"],"joints":d["joints"],"part_strokes":[["hair",w//2,h//2,128]]}
clean,_=M.validate(recipe)
ok(clean["rig"]["part_strokes"]==recipe["rig"]["part_strokes"],"binding persists")
with patch.object(rig,"render",return_value=([],{})) as render:
    R.render(recipe,"idle",1)
    labels=render.call_args.kwargs["body_labels"]
    ok(labels is not None and (labels==rig.BONE_IDX["head"]).any(),"reviewed hair follows head")
    recipe["layers"][0]["x"]=1
    R.render(recipe,"idle",1)
    ok(render.call_args.kwargs["body_labels"] is None,"stale binding ignored")
done("test_phase68d_binding")
