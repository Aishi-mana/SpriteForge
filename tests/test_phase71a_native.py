from _common import *
from engine.isometric_native import godot_scene,native_layout
scene=godot_scene({"tile_size":[64,32],"assets":[{"id":0,"png":"sprites/0000.png","size":[64,32]}],"map":{"width":2,"height":1,"origin":[32,0],"height_step":16,"cells":[0,0],"levels":[0,1],"props":[]}})
ok('path="res://sprites/0000.png"' in scene,"texture path")
ok("position = Vector2(32.0, 16.0)" in scene and "position = Vector2(64.0, 16.0)" in scene,"elevated projection")
ok(scene.count('type="Sprite2D"')==2,"sprite count")
manifest={"tile_size":[64,32],"assets":[{"id":0,"png":"sprites/0000.png","size":[64,32]}],"map":{"width":2,"height":2,"origin":[64,0],"height_step":16,"cells":[0,0,0,0],"levels":[0,0,1,1],"collision":[True,False,False,False],"stairs":{"0":"south"},"props":[{"asset":0,"x":0,"y":1,"fw":2,"fh":1,"sw":64,"sh":32,"anchor_px":[32,32],"level":1}]}}
layout=native_layout(manifest)
ok(layout["props"][0]["position"]==[48,24],"multi-cell anchor")
ok(layout["stairs"][0]["target"]==2,"stair link")
scene=godot_scene(manifest)
ok('type="CollisionPolygon2D"' in scene and "metadata/target = 2" in scene,"collision and stair nodes")
ok("position = Vector2(48.0, 24.0)" in scene,"prop scene position")
done("test_phase71a_native")
