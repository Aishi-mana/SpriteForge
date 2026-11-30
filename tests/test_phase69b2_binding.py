from _common import *
from engine import artwork_parts as P,modular as M,modular_rig as R,rig
im=Image.new("RGBA",(64,80));im.paste((40,90,160,255),(18,3,46,76))
recipe={"width":64,"height":80,"pixel":False,"layers":[{"category":"body","image":M.png_uri(im)}]}
body,_,key,joints,_,_=P.split(recipe)
ids=np.zeros((80,64),np.uint8);conf=np.zeros_like(ids);conf[8:20,20:40]=255
recipe["rig"]={"body_key":key,"joints":joints,"part_strokes":[["torso",30,12,2]],"semantic_binding":{"detected":{"model":"fixture","palette":["hair"],"mask":P.encode_semantic_mask(ids,conf)},"confidence":.65}}
clean,body,_,joints,valid,_=R.prepare(recipe)
ok(valid and "semantic_binding" in clean["rig"],"binding survives recipe validation")
labels=P.animation_labels(body,joints,clean["rig"])
ok(labels[9,22]==rig.BONE_IDX["head"],"semantic hair follows head")
ok(labels[12,30]==rig.BONE_IDX["torso"],"manual correction takes precedence")
ok(P.bound_labels(body,joints,clean["rig"])[9,22]==P.PARTS.index("hair"),"review retains semantic class")
done("test_phase69b2_binding")
