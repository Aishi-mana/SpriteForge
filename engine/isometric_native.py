"""Godot 4 scene export using independent PNG textures."""
import json

def native_layout(manifest):
    """Shared pixel coordinates, collision diamonds and explicit stair links."""
    m=manifest["map"]; w,h=manifest["tile_size"]; ox,oy=m["origin"]
    def pos(x,y,z):
        return [ox+(x-y)*w/2,oy+(x+y)*h/2-z*m["height_step"]]
    cells=[]
    for n,i in enumerate(m["cells"]):
        x,y=n%m["width"],n//m["width"]
        cells.append(dict(index=n,asset=i,level=m["levels"][n],position=pos(x+.5,y+.5,m["levels"][n]),blocked=m.get("collision",[False]*len(m["cells"]))[n]))
    props=[dict(p,position=pos(p["x"]+p["fw"]/2,p["y"]+p["fh"]/2,p["level"])) for p in m["props"]]
    dirs={"east":1,"west":-1,"north":-m["width"],"south":m["width"]}
    stairs=[dict(source=int(i),target=int(i)+dirs[d],direction=d) for i,d in m.get("stairs",{}).items()]
    return dict(tile_size=[w,h],height_step=m["height_step"],width=m["width"],height=m["height"],cells=cells,props=props,stairs=stairs,cliff_faces=m.get("cliff_faces",[]))

def godot_scene(manifest):
    m=manifest["map"]; w,h=manifest["tile_size"]; origin=m["origin"]
    assets={a["id"]:a for a in manifest["assets"]}
    used=set(i for i in m["cells"] if i>=0)|{p["asset"] for p in m["props"]}|{f["asset"] for f in m.get("cliff_faces",[])}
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
    by_cell={}
    for face in m.get("cliff_faces",[]):by_cell.setdefault(face["index"],[]).append(face)
    for n,i in sorted(enumerate(m["cells"]),key=lambda t:(t[0]%m["width"]+t[0]//m["width"],t[0])):
        for j,face in enumerate(by_cell.get(n,[])):sprite("Cliff%d_%d"%(n,j),"Ground",face["asset"],*face["position"])
        if i>=0:sprite("Tile%d"%n,"Ground",i,*pos(n%m["width"],n//m["width"],m["levels"][n]))
    lines+=['','[node name="Props" type="Node2D" parent="."]','y_sort_enabled = true']
    for n,p in enumerate(m["props"]):
        a=assets[p["asset"]]; sx=p["sw"]/a["size"][0]; sy=p["sh"]/a["size"][1]
        ax,ay=p["anchor_px"]
        sprite("Prop%d"%n,"Props",p["asset"],*pos(p["x"]+(p["fw"]-1)/2,p["y"]+(p["fh"]-1)/2,p["level"]),
            offset=(a["size"][0]/2-ax/sx,a["size"][1]/2-ay/sy),scale=(sx,sy))
    layout=native_layout(manifest)
    lines+=['','[node name="Collision" type="Node2D" parent="."]']
    for c in layout["cells"]:
        if not c["blocked"]:continue
        n=c["index"]; x,y=c["position"]
        lines+=['','[node name="Blocked%d" type="StaticBody2D" parent="Collision"]'%n,
            'position = Vector2(%s, %s)'%(x,y),'metadata/level = %d'%c["level"],
            '[node name="Shape" type="CollisionPolygon2D" parent="Collision/Blocked%d"]'%n,
            'polygon = PackedVector2Array(0, %s, %s, 0, 0, %s, %s, 0)'%(-h/2,w/2,h/2,-w/2)]
    lines+=['','[node name="Stairs" type="Node2D" parent="."]']
    for s in layout["stairs"]:
        x,y=layout["cells"][s["source"]]["position"]
        lines+=['','[node name="Stair%d" type="Marker2D" parent="Stairs"]'%s["source"],
            'position = Vector2(%s, %s)'%(x,y),'metadata/source = %d'%s["source"],
            'metadata/target = %d'%s["target"],'metadata/direction = '+json.dumps(s["direction"])]
    return "\\n".join(lines)+"\\n"
