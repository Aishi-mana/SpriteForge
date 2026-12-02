"""Non-destructive, validated environment composition."""
import random
from . import world, isometric_map, isometric_production, terrain

def propose(body):
    d=isometric_map.validate(body["map"])
    k=isometric_production.validate(body["kit"])
    if (d["tile_width"],d["tile_height"])!=(k["common"]["tw"],k["common"]["th"]):raise ValueError("Kit grid must match map")
    seed=world.integer(body.get("seed",0),0,4294967295,"seed")
    density=world.integer(body.get("density",15),0,60,"object density")
    mode=body.get("composition","trail")
    if mode not in ("trail","crossroads","village"):raise ValueError("Invalid composition")
    rng=random.Random(seed);w,h=d["width"],d["height"];n=w*h
    tasks={t["id"]:t["image"] for t in k["tasks"] if t["image"]}
    if not tasks.get("ground") or not tasks.get("path"):raise ValueError("Approve ground and path assets first")
    path=set();y=h//2
    for x in range(w):
        path.add(y*w+x)
        if mode=="trail" and x<w-1 and 0<x<w-1:
            y2=max(0,min(h-1,y+rng.choice([-1,0,0,1])))
            path.add(y2*w+x);y=y2
    if mode!="trail":path.update(y*w+w//2 for y in range(h))
    if mode=="village":
        path.update(y*w+x for y in range(max(0,h//2-1),min(h,h//2+2)) for x in range(max(0,w//2-1),min(w,w//2+2)))
    sources=[]
    def tile(s):
        if s not in sources:sources.append(s)
        return sources.index(s)
    tk=d["terrain_kit"]
    if tk:
        grid=[[y*w+x in path for x in range(w)] for y in range(h)]
        cells=[]
        for i in range(n):
            if i in path:s=tk["tiles"][tk["lookup"][terrain.neighbor_mask(grid,i%w,i//w)]]["image"]
            else:
                v=(i*17+(i//w)*7)%5;s=tk["variants"][v] if v<2 else tk["ground"]
            cells.append(tile(s))
        labels=["a" if i in path else "b" for i in range(n)]
    else:
        cells=[tile(tasks["path"] if i in path else tasks["ground"]) for i in range(n)];labels=[None]*n
    props=[];collision=[False]*n
    candidates=[i for i in range(n) if i not in path];rng.shuffle(candidates)
    roles=[r for r in ("tree","rock","building","decoration") if r in tasks]
    dimensions={r:world.image(tasks[r]).size for r in roles} if density else {}
    for i in candidates[:min(256,len(candidates)*density//100)]:
        if not roles:break
        role=rng.choice(roles);iw,ih=dimensions[role]
        sw=max(1,d["tile_width"]*(2 if role in ("tree","building") else 1))
        sh=max(1,min(2048,round(sw*ih/iw)))
        props.append(dict(x=i%w,y=i//w,fw=1,fh=1,sw=sw,sh=sh,ax=50,ay=100,src=tasks[role]))
        collision[i]=role!="decoration"
    d.update(tiles=sources,cells=cells,terrain_labels=labels,props=props,collision=collision,levels=[0]*n,stairs={})
    return {"map":isometric_map.validate(d),"path":sorted(path),"seed":seed,"composition":mode,"objects":len(props)}
