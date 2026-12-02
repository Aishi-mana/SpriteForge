import unittest
from engine.isometric_native import godot_scene

class NativeSceneTests(unittest.TestCase):
    def test_scene(self):
        scene=godot_scene({"tile_size":[64,32],"assets":[{"id":0,"png":"sprites/0000.png","size":[64,32]}],"map":{"width":2,"height":1,"origin":[32,0],"height_step":16,"cells":[0,0],"levels":[0,1],"props":[]}})
        self.assertIn('path="res://sprites/0000.png"',scene)
        self.assertIn("position = Vector2(32.0, 16.0)",scene)
        self.assertIn("position = Vector2(64.0, 16.0)",scene)
        self.assertEqual(scene.count('type="Sprite2D"'),2)

    def test_collision_stairs_and_footprint(self):
        from engine.isometric_native import native_layout
        manifest={"tile_size":[64,32],"assets":[{"id":0,"png":"sprites/0000.png","size":[64,32]}],"map":{"width":2,"height":2,"origin":[64,0],"height_step":16,"cells":[0,0,0,0],"levels":[0,0,1,1],"collision":[True,False,False,False],"stairs":{"0":"south"},"props":[{"asset":0,"x":0,"y":1,"fw":2,"fh":1,"sw":64,"sh":32,"anchor_px":[32,32],"level":1}]}}
        layout=native_layout(manifest)
        self.assertEqual(layout["props"][0]["position"],[48,24])
        self.assertEqual(layout["stairs"][0]["target"],2)
        scene=godot_scene(manifest)
        self.assertIn('type="CollisionPolygon2D"',scene)
        self.assertIn("metadata/target = 2",scene)
        self.assertIn("position = Vector2(48.0, 24.0)",scene)
