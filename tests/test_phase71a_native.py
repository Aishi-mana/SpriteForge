import unittest
from engine.isometric_native import godot_scene

class NativeSceneTests(unittest.TestCase):
    def test_scene(self):
        scene=godot_scene({"tile_size":[64,32],"assets":[{"id":0,"png":"sprites/0000.png","size":[64,32]}],"map":{"width":2,"height":1,"origin":[32,0],"height_step":16,"cells":[0,0],"levels":[0,1],"props":[]}})
        self.assertIn('path="res://sprites/0000.png"',scene)
        self.assertIn("position = Vector2(32.0, 16.0)",scene)
        self.assertIn("position = Vector2(64.0, 16.0)",scene)
        self.assertEqual(scene.count('type="Sprite2D"'),2)
