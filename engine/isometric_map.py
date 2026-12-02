"""Bounded editable isometric map validation; no filesystem paths supplied by clients."""
import re
from . import world, world_style, terrain

def validate(d):
    if not isinstance(d,dict) or d.get("format")!="spriteforge-map" or type(d.get("version")) is not int or d["version"] not in (4,5):
        raise ValueError("Choose a version 4 or 5 isometric map JSON")
    w=world.integer(d.get("width"),1,64,"columns");h=world.integer(d.get("height"),1,64,"rows");n=w*h
    tw=world.integer(d.get("tile_width"),8,256,"tile width");th=world.integer(d.get("tile_height"),8,256,"tile height")
    step=world.integer(d.get("height_step",16),1,128,"height step")
    if d.get("projection")!="isometric":raise ValueError("Expected isometric map")
    seen=set();budget=0;pixels=0
    def image(s):
        nonlocal budget,pixels
        if not isinstance(s,str):raise ValueError("Invalid image")
        if s not in seen:
            budget+=len(s)
            if budget>48_000_000:raise ValueError("Map image budget exceeded")
            im=world.image(s);pixels+=im.width*im.height
            if pixels>32_000_000:raise ValueError("Map decoded image budget exceeded")
            seen.add(s)
        return s
    def array(key,default=None):
        a=d.get(key,default)
        if not isinstance(a,list) or len(a)!=n:raise ValueError("Invalid "+key)
        return a
    sources=d.get("tiles")
    if not isinstance(sources,list) or len(sources)>4096:raise ValueError("Invalid tiles")
    sources=[image(s) for s in sources]
    cells=[world.integer(v,-1,len(sources)-1,"tile index") for v in array("cells")]
    collision=[world.boolean(v,"collision") for v in array("collision")]
    levels=[world.integer(v,0,8,"level") for v in array("levels",[0]*n)]
    if any(z and cells[i]<0 for i,z in enumerate(levels)):raise ValueError("Raised cell needs ground")
    labels=array("terrain_labels",[None]*n)
    if any(v not in (None,"a","b") for v in labels):raise ValueError("Invalid terrain labels")
    k=d.get("terrain_kit")
    if k is not None:
        if not isinstance(k,dict) or k.get("kind") not in terrain.KINDS:raise ValueError("Invalid terrain kit")
        masks=terrain.canonical_masks(k["kind"]);ts=k.get("tiles");vs=k.get("variants")
        if not isinstance(ts,list) or len(ts)!=len(masks) or not isinstance(vs,list) or len(vs)!=2:raise ValueError("Invalid terrain kit assets")
        if any(not isinstance(t,dict) or t.get("mask")!=m for t,m in zip(ts,masks)):raise ValueError("Invalid terrain mask")
        k=dict(kind=k["kind"],size=world.integer(k.get("size"),8,128,"texture size"),lookup=terrain.lookup_table(k["kind"]),tiles=[dict(mask=m,image=image(t["image"])) for t,m in zip(ts,masks)],ground=image(k.get("ground")),variants=[image(s) for s in vs])
    if any(labels) and not k:raise ValueError("Connected terrain needs a kit")
    if k:
        grid=[[labels[y*w+x]=="a" for x in range(w)] for y in range(h)]
        for i,label in enumerate(labels):
            if not label:continue
            if label=="a":
                expected=k["tiles"][k["lookup"][terrain.neighbor_mask(grid,i%w,i//w)]]["image"]
            else:
                v=(i*17+(i//w)*7)%5
                expected=k["variants"][v] if v<2 else k["ground"]
            if cells[i]<0 or sources[cells[i]]!=expected:raise ValueError("Connected terrain image mismatch")
    props=d.get("props",[])
    if not isinstance(props,list) or len(props)>256:raise ValueError("Invalid props")
    occupied=set();out=[];left=0;top=-max(levels)*step;right=(w+h)*tw/2;bottom=(w+h)*th/2
    for p in props:
        if not isinstance(p,dict):raise ValueError("Invalid prop")
        q={key:world.integer(p.get(key),lo,hi,key) for key,lo,hi in (("x",0,w-1),("y",0,h-1),("fw",1,8),("fh",1,8),("sw",1,2048),("sh",1,2048))}
        for key in ("ax","ay"):
            v=p.get(key)
            if type(v) not in (int,float) or not 0<=v<=100:raise ValueError("Invalid anchor")
            q[key]=v
        q["src"]=image(p.get("src"))
        x,y,fw,fh=(q[t] for t in ("x","y","fw","fh"))
        if x+fw>w or y+fh>h:raise ValueError("Prop outside map")
        foot={yy*w+xx for yy in range(y,y+fh) for xx in range(x,x+fw)}
        if occupied&foot or len({levels[i] for i in foot})!=1:raise ValueError("Invalid prop footprint")
        occupied.update(foot);out.append(q)
        px=h*tw/2+(x+fw/2-y-fh/2)*tw/2-q["sw"]*q["ax"]/100
        py=(x+fw/2+y+fh/2)*th/2-levels[y*w+x]*step-q["sh"]*q["ay"]/100
        left=min(left,px);top=min(top,py);right=max(right,px+q["sw"]);bottom=max(bottom,py+q["sh"])
    import math
    if (math.ceil(right)-math.floor(left))*(math.ceil(bottom)-math.floor(top))>16_000_000:raise ValueError("Map canvas exceeds pixel budget")
    stairs=d.get("stairs",{})
    dirs={"east":(1,0),"south":(0,1),"west":(-1,0),"north":(0,-1)}
    if not isinstance(stairs,dict) or len(stairs)>n:raise ValueError("Invalid stairs")
    for i,direction in stairs.items():
        if not isinstance(i,str) or not re.fullmatch(r"0|[1-9][0-9]{0,3}",i) or direction not in dirs:raise ValueError("Invalid stair")
        j=int(i);dx,dy=dirs[direction];x=j%w+dx;y=j//w+dy
        if j>=n or not (0<=x<w and 0<=y<h) or cells[j]<0 or cells[y*w+x]<0 or levels[y*w+x]!=levels[j]+1:raise ValueError("Invalid stair connection")
    color=d.get("cliff_color","#8b765c")
    if not isinstance(color,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",color):raise ValueError("Invalid cliff color")
    side_mode=d.get("cliff_mode","color")
    if side_mode not in ("color","auto","custom"):raise ValueError("Invalid cliff material mode")
    side=d.get("cliff_texture")
    if side is not None:side=image(side)
    if side_mode=="custom" and side is None:raise ValueError("Custom cliff material needs artwork")
    profile=world_style.validate(d.get("style_profile"))
    library=d.get("brushes",[])
    if not isinstance(library,list) or len(library)>256:raise ValueError("Invalid brush library")
    brushes=[]
    for t in library:
        if not isinstance(t,dict):raise ValueError("Invalid brush")
        brushes.append(dict(name=world.label(t.get("name"),"brush name",80),image=image(t.get("image")),solid=world.boolean(t.get("solid",False),"solid")))
    return dict(format="spriteforge-map",version=5,projection="isometric",width=w,height=h,tile_width=tw,tile_height=th,height_step=step,tiles=sources,cells=cells,collision=collision,levels=levels,stairs=stairs,props=out,terrain_labels=labels,terrain_kit=k,cliff_color=color,cliff_mode=side_mode,cliff_texture=side,smooth=world.boolean(d.get("smooth",False),"smooth"),style_profile=profile,theme=world.label(d.get("theme",""),"theme",600,True),brushes=brushes)
