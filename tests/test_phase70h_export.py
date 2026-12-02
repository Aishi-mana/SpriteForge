from _common import *
import io,json,zipfile
from PIL import Image
from xml.etree import ElementTree as ET
from engine import isometric_export as E, modular
im=Image.new("RGBA",(16,16),(50,120,70,255))
uri=modular.png_uri(im)
d=dict(format="spriteforge-map",version=4,projection="isometric",width=2,height=2,tile_width=64,tile_height=32,tiles=[uri],cells=[0,-1,0,0],collision=[False]*4)
with zipfile.ZipFile(io.BytesIO(E.bundle({"map":d,"webp":True}))) as z:
    m=json.loads(z.read("manifest.json"))
    a=m["assets"][0]
    pic=Image.open(io.BytesIO(z.read(a["png"]))).convert("RGBA")
    ok(pic.size==(64,32) and pic.getpixel((0,0))[3]==0 and pic.getpixel((32,16))[3]==255,"projected diamond alpha and dimensions")
    web=Image.open(io.BytesIO(z.read(a["webp"]))).convert("RGBA")
    ok(web.tobytes()==pic.tobytes(),"lossless WebP matches PNG")
    ok(z.testzip() is None,"archive CRC")
    tm=ET.fromstring(z.read("flat-map.tmx"))
    ok(tm.get("orientation")=="isometric" and tm.find("layer/data").text=="1,0,1,1","Tiled GIDs")
    ok(ET.fromstring(z.read("terrain.tsx")).find("image").get("source")=="terrain.png","atlas path")
    ok(json.loads(z.read("editable-map.json"))["version"]==5,"editable source retained")
with zipfile.ZipFile(io.BytesIO(E.bundle({"map":{**d,"levels":[1,0,0,0]}}))) as z:
    ok("flat-map.tmx" not in z.namelist(),"elevated map not falsely exported as flat native map")
    ok(json.loads(z.read("manifest.json"))["map"]["levels"]==[1,0,0,0],"height retained")
done("test_phase70h_export")
