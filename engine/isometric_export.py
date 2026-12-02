"""Portable isometric packages. Native adapters intentionally limited to flat maps."""
import io, json, math, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageColor
from . import world, isometric_map, isometric_production, isometric_native

def diamond(im, w, h, smooth=False):
    # inverse of canvas affine transform: logical u=(x-w/2)/w+y/h, v=y/h-(x-w/2)/w
    im=im.convert("RGBA");a,b=im.size
    return im.transform((w,h),Image.Transform.AFFINE,(a/w,a/h,-a/2,-b/w,b/h,b/2),
        resample=Image.Resampling.BICUBIC if smooth else Image.Resampling.NEAREST,fillcolor=(0,0,0,0))

def bundle(body):
    if not isinstance(body,dict):raise ValueError("Invalid export request")
    d=isometric_map.validate(body["map"]) if body.get("map") is not None else None
    k=isometric_production.validate(body["kit"]) if body.get("kit") is not None else None
    if d is None and k is None:raise ValueError("Choose map or environment kit")
    webp=world.boolean(body.get("webp",False),"WebP")
    w,h=(d["tile_width"],d["tile_height"]) if d else (k["common"]["tw"],k["common"]["th"])
    smooth=d["smooth"] if d else k["common"]["style"]!="pixel"
    if d and k and (w,h)!=(k["common"]["tw"],k["common"]["th"]):raise ValueError("Map and kit grid dimensions differ")
    buf=io.BytesIO();entries=[];cache={};grounds=[];pixel_budget=0
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        def write_json(path,obj):z.writestr(path,json.dumps(obj,ensure_ascii=False,indent=2))
        def save(path,im,fmt="PNG"):
            b=io.BytesIO();im.save(b,format=fmt,**({"lossless":True,"exact":True} if fmt=="WEBP" else {}));z.writestr(path,b.getvalue())
        def asset(uri,kind):
            nonlocal pixel_budget
            key=(uri,kind)
            if key in cache:return cache[key]
            im=world.image(uri)
            if kind=="ground":im=diamond(im,w,h,smooth)
            pixel_budget+=im.width*im.height
            if pixel_budget>32_000_000 or len(entries)>=512:raise ValueError("Package exceeds sprite budget")
            i=len(entries);path=f"sprites/{i:04d}.png";save(path,im)
            e=dict(id=i,kind=kind,png=path,size=list(im.size),anchor=[im.width/2,im.height/2 if kind=="ground" else im.height],footprint=[1,1],anchor_is_default=True)
            if webp:
                e["webp"]=path[:-4]+".webp";save(e["webp"],im,"WEBP")
            entries.append(e);cache[key]=i
            if kind=="ground":grounds.append((i,im))
            return i
        manifest=dict(format="spriteforge-isometric-package",version=1,tile_size=[w,h],assets=entries)
        if d:
            ids=[asset(s,"ground") for s in d["tiles"]]
            props=[]
            for p in d["props"]:
                props.append({**{key:v for key,v in p.items() if key!="src"},"asset":asset(p["src"],"upright"),"anchor_px":[p["sw"]*p["ax"]/100,p["sh"]*p["ay"]/100],"level":d["levels"][p["y"]*d["width"]+p["x"]]})
            manifest["map"]={key:d[key] for key in ("width","height","height_step","levels","stairs","collision","cliff_color","terrain_labels")}
            manifest["map"]["origin"]=[d["height"]*w/2,0]
            manifest["map"]["projection"]="isometric"
            manifest["map"]["cliff_mode"]=d["cliff_mode"]
            manifest["map"]["cliff_asset"]=asset(d["cliff_texture"],"cliff_material") if d["cliff_texture"] else None
            if d["cliff_mode"]=="auto":
                manifest["map"]["cliff_material_by_ground"]={str(i):asset(src,"cliff_material") for i,src in zip(ids,d["tiles"])}
            manifest["map"].update(cells=[-1 if i<0 else ids[i] for i in d["cells"]],props=props)
            if d["terrain_kit"]:
                t=d["terrain_kit"];manifest["terrain"]={"kind":t["kind"],"lookup":t["lookup"],"tiles":[asset(x["image"],"ground") for x in t["tiles"]],"base":asset(t["ground"],"ground"),"variants":[asset(x,"ground") for x in t["variants"]]}
            # Unknown unused brushes retain original image without guessing role.
            manifest["brushes"]=[{"name":t["name"],"asset":asset(t["image"],"source"),"solid":t["solid"]} for t in d["brushes"]]
            write_json("editable-map.json",d)
        if k:
            manifest["kit"]=[{"id":t["id"],"subject":t["subject"],"role":t["role"],"seed":t["seed"],"asset":asset(t["image"],"ground" if t["role"]=="ground" else "upright") if t["image"] else None} for t in k["tasks"]]
            write_json("environment-kit.json",k)
        if not entries:raise ValueError("No approved or placed artwork to export")
        if grounds:
            cols=min(8,len(grounds));rows=math.ceil(len(grounds)/cols)
            if cols*w*rows*h>32_000_000 or max(cols*w,rows*h)>16384:raise ValueError("Ground atlas exceeds pixel budget")
            atlas=Image.new("RGBA",(cols*w,rows*h));gids={}
            for j,(i,im) in enumerate(grounds):
                x=j%cols*w;y=j//cols*h;atlas.paste(im,(x,y));entries[i]["atlas_rect"]=[x,y,w,h];gids[i]=j+1
            save("terrain.png",atlas)
            ts=ET.Element("tileset",version="1.10",name="terrain",tilewidth=str(w),tileheight=str(h),tilecount=str(len(grounds)),columns=str(cols))
            ET.SubElement(ts,"image",source="terrain.png",width=str(atlas.width),height=str(atlas.height))
            z.writestr("terrain.tsx",ET.tostring(ts,encoding="utf-8",xml_declaration=True))
            if d and not any(d["levels"]) and not d["props"] and not d["stairs"]:
                m=ET.Element("map",version="1.10",orientation="isometric",renderorder="right-down",width=str(d["width"]),height=str(d["height"]),tilewidth=str(w),tileheight=str(h),infinite="0",nextlayerid="2",nextobjectid="1")
                ET.SubElement(m,"tileset",firstgid="1",source="terrain.tsx")
                l=ET.SubElement(m,"layer",id="1",name="Ground",width=str(d["width"]),height=str(d["height"]))
                ET.SubElement(l,"data",encoding="csv").text=",".join(str(gids.get(i,0)) for i in manifest["map"]["cells"])
                z.writestr("flat-map.tmx",ET.tostring(m,encoding="utf-8",xml_declaration=True))
        if d:
            # Bake reusable side strips in package space; adapters place them before the top.
            faces=[]; face_cache={}
            for n,i in enumerate(d["cells"]):
                if i<0 or not d["levels"][n]:continue
                x,y=n%d["width"],n//d["width"]; level=d["levels"][n]
                for side,dx,dy in (("right",1,0),("left",0,1)):
                    nx,ny=x+dx,y+dy
                    neighbor=d["levels"][ny*d["width"]+nx] if nx<d["width"] and ny<d["height"] else 0
                    drop=level-neighbor
                    if drop<=0:continue
                    uri=d["cliff_texture"] if d["cliff_mode"]=="custom" else d["tiles"][i] if d["cliff_mode"]=="auto" else None
                    key=(side,drop,uri)
                    if key not in face_cache:
                        fw=math.ceil(w/2); slope=h/2; fh=math.ceil(slope)+drop*d["height_step"]
                        step=d["height_step"]
                        base=Image.new("RGBA",(fw,drop*step),ImageColor.getrgb(d["cliff_color"])+(255,))
                        if uri:
                            tex=world.image(uri).resize((fw,step),Image.Resampling.BILINEAR if smooth else Image.Resampling.NEAREST)
                            for j in range(drop):base.alpha_composite(tex,(0,j*step))
                        if side=="left":base=Image.alpha_composite(base,Image.new("RGBA",base.size,(0,0,0,51)))
                        a=slope/fw if side=="right" else -slope/fw
                        im=base.transform((fw,fh),Image.Transform.AFFINE,(1,0,0,a,1,-slope if side=="right" else 0),resample=Image.Resampling.NEAREST,fillcolor=(0,0,0,0))
                        pixel_budget+=im.width*im.height
                        if pixel_budget>32_000_000 or len(entries)>=512:raise ValueError("Package exceeds cliff sprite budget")
                        aid=len(entries);path=f"sprites/{aid:04d}.png";save(path,im)
                        e=dict(id=aid,kind="cliff_face",png=path,size=list(im.size),anchor=[im.width/2,im.height/2],footprint=[1,1],anchor_is_default=True)
                        if webp:e["webp"]=path[:-4]+".webp";save(e["webp"],im,"WEBP")
                        entries.append(e);face_cache[key]=aid
                    aid=face_cache[key];fw,fh=entries[aid]["size"]
                    cx=d["height"]*w/2+(x-y)*w/2;cy=(x+y)*h/2-level*d["height_step"]
                    faces.append(dict(index=n,asset=aid,position=[cx+(fw/2 if side=="right" else -fw/2),cy+h/2+fh/2]))
            manifest["map"]["cliff_faces"]=faces
            z.writestr("spriteforge-map.tscn",isometric_native.godot_scene(manifest))
            write_json("native-layout.json",isometric_native.native_layout(manifest))
            z.writestr("Editor/SpriteForgeImporter.cs",Path(__file__).with_name("unity_isometric_importer.cs").read_text(encoding="utf-8"))
        write_json("manifest.json",manifest)
        z.writestr("README.txt","Individual PNG sprites and optional lossless WebP. Ground sprites are projected once; upright and source sprites retain original dimensions. Manifest anchors are defaults except explicit placed prop anchors. Terrain atlas and TSX contain projected tiles. Flat TMX is emitted only for maps without props, stairs or elevation; collision is in manifest only. Godot 4: extract package at project root and open spriteforge-map.tscn for visual placement. Godot includes static collision diamonds and stair markers. Unity: extract into a folder under Assets, select native-layout.json and use Assets/SpriteForge/Import isometric map. Elevation and stair links are metadata; custom traversal and engine acceptance remain pending. Cliff material mode and independent side textures are included in the manifest; native adapters include baked cliff face sprites. Editable JSON files retain source artwork.\n")
    return buf.getvalue()
