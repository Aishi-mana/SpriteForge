"""Godot 4 scene export using independent PNG textures."""
import json

def godot_scene(manifest):
    m=manifest["map"]; w,h=manifest["tile_size"]; origin=m["origin"]
    assets={a["id"]:a for a in manifest["assets"]}
    used=set(i for i in m["cells"] if i>=0)|{p["asset"] for p in m["props"]}
    lines=['[gd_scene load_steps=%d format=3]'%(len(used)+1)]
    for i in sorted(used):
        lines.append('[ext_resource type="Texture2D" path="res://%s" id="%s"]'%(assets[i]["png"],i+1))
    lines+=['','[node name="SpriteForgeMap" type="Node2D"]','[node name="Ground" type="Node2D" parent="."]']
    def sprite(name,parent,i,x,y,offset=None,scale=None):
        lines.extend(['','[node name="%s" type="Sprite2D" parent="%s"]'%(name,parent),
            'position = Vector2(%s, %s)'%(x,y),'texture = ExtResource("%s")'%(i+1)])
        if offset is not None:lines.append('offset = Vector2(%s, %s)'%tuple(offset))
        if scale is not None:lines.append('scale = Vector2(%s, %s)'%tuple(scale))
    def pos(x,y,level):
        return origin[0]+(x-y)*w/2,origin[1]+(x+y+1)*h/2-level*m["height_step"]
    for n,i in sorted(enumerate(m["cells"]),key=lambda t:(t[0]%m["width"]+t[0]//m["width"],t[0])):
        if i>=0:sprite("Tile%d"%n,"Ground",i,*pos(n%m["width"],n//m["width"],m["levels"][n]))
    lines+=['','[node name="Props" type="Node2D" parent="."]','y_sort_enabled = true']
    for n,p in enumerate(m["props"]):
        a=assets[p["asset"]]; sx=p["sw"]/a["size"][0]; sy=p["sh"]/a["size"][1]
        ax,ay=p["anchor_px"]
        sprite("Prop%d"%n,"Props",p["asset"],*pos(p["x"],p["y"],p["level"]),
            offset=(a["size"][0]/2-ax/sx,a["size"][1]/2-ay/sy),scale=(sx,sy))
    return "\n".join(lines)+"\n"
