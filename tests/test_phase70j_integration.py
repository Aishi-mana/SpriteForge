from _common import *
import io,json,zipfile
from PIL import Image,ImageDraw
from engine import isometric_production as P,isometric_terrain as T,isometric_map as M,isometric_export as E,modular,terrain
ground=modular.png_uri(Image.new("RGBA",(32,32),(70,140,80,255)))
path=modular.png_uri(Image.new("RGBA",(32,32),(160,130,90,255)))
tree=Image.new("RGBA",(32,48));ImageDraw.Draw(tree).rectangle((8,4,23,43),fill=(40,90,50,255))
tree=modular.png_uri(tree)
for tw,th,style in [(32,16,"pixel"),(128,64,"anime")]:
    kit=P.plan(dict(theme="Forest village",tasks=["ground","path","tree"],tw=tw,th=th,style=style))
    for t,img in zip(kit["tasks"],[ground,path,tree]):t.update(image=img,seed=42)
    kit=P.validate(kit)
    t=T.kit(dict(a=path,b=ground,size=32,pixel=style=="pixel",kind="blob47"))
    labels=["b","a","b","b","a","b"];w,h=3,2
    grid=[[labels[y*w+x]=="a" for x in range(w)] for y in range(h)]
    cells=[]
    for i,label in enumerate(labels):
        if label=="a":img=t["tiles"][t["lookup"][terrain.neighbor_mask(grid,i%w,i//w)]]["image"]
        else:
            v=(i*17+i//w*7)%5
            img=t["variants"][v] if v<2 else t["ground"]
        cells.append(img)
    sources=list(dict.fromkeys(cells))
    doc=dict(format="spriteforge-map",version=5,projection="isometric",width=w,height=h,tile_width=tw,tile_height=th,tiles=sources,cells=[sources.index(i) for i in cells],collision=[False,False,False,True,False,False],levels=[0,1,0,0,1,0],stairs={"0":"east"},terrain_labels=labels,terrain_kit=t,props=[dict(x=0,y=1,fw=1,fh=1,sw=32,sh=48,ax=50,ay=100,src=tree)])
    d=M.validate(doc)
    ok(M.validate(json.loads(json.dumps(d)))==d,"editable connected map roundtrip")
    with zipfile.ZipFile(io.BytesIO(E.bundle(dict(map=d,kit=kit,webp=True)))) as z:
        m=json.loads(z.read("manifest.json"));ok(z.testzip() is None,"package CRC")
        ok(m["map"]["origin"]==[h*tw/2,0] and m["map"]["levels"]==d["levels"],"logical geometry retained")
        ok(m["map"]["stairs"]==d["stairs"] and m["map"]["collision"]==d["collision"],"navigation metadata retained")
        ok("flat-map.tmx" not in z.namelist(),"no lossy flat export")
        ok(M.validate(json.loads(z.read("editable-map.json")))==d,"source map restored from archive")
        ok(P.validate(json.loads(z.read("environment-kit.json")))==kit,"source kit restored from archive")
        for a in m["assets"]:
            im=Image.open(io.BytesIO(z.read(a["png"]))).convert("RGBA")
            wp=Image.open(io.BytesIO(z.read(a["webp"]))).convert("RGBA")
            ok(im.tobytes()==wp.tobytes(),"lossless sprite")
            if a["kind"]=="ground":ok(im.size==(tw,th),"projected footprint")
done("test_phase70j_integration")
