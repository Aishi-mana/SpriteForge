"""Build logical square terrain textures for a single later diamond projection."""
import numpy as np
from PIL import Image
from . import terrain, tiles, world, modular

def material(uri,size,pixel):
    im=world.image(uri)
    if im.getchannel("A").getextrema()!=(255,255):
        raise ValueError("Choose an opaque ground texture, not an upright sprite")
    im=im.resize((size,size),Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS)
    before=tiles.seam_score(im)
    im=tiles.seamless_pixels(im) if pixel else tiles.make_seamless(im)
    a=np.array(im.convert("RGBA"))
    # Canonical edge samples, including a single common corner.
    a[:,-1]=a[:,0];a[-1,:]=a[0,:]
    im=Image.fromarray(a)
    return im,{"before":before,"after":tiles.seam_score(im)}

def kit(body):
    if not isinstance(body,dict):raise ValueError("Invalid terrain kit")
    size=world.integer(body.get("size",64),8,128,"texture size")
    pixel=world.boolean(body.get("pixel",False),"pixel sampling")
    kind=body.get("kind","blob47")
    terrain.canon_for(kind)
    a,sa=material(body.get("a"),size,pixel)
    b,sb=material(body.get("b"),size,pixel)
    result=terrain.generate_set(a,b,kind=kind,rim="none")
    variants=[]
    # Interior phase variation retains the original outer border verbatim.
    src=np.array(b); yy,xx=np.indices((size,size))
    weight=np.minimum.reduce([xx,yy,size-1-xx,size-1-yy])
    for shift in (size//3,2*size//3):
        shifted=np.roll(src,(shift,shift),axis=(0,1))
        if pixel:
            out=np.where((weight>=max(1,size//8))[...,None],shifted,src)
        else:
            k=np.clip(weight/max(1,size//4),0,1)[...,None]
            out=np.rint(src*(1-k)+shifted*k).astype(np.uint8)
        variants.append(modular.png_uri(Image.fromarray(out)))
    return {"kind":kind,"size":size,"lookup":result["lookup"],
        "tiles":[{"mask":t["mask"],"image":modular.png_uri(t["image"])} for t in result["tiles"]],
        "ground":modular.png_uri(b),"variants":variants,"seams":{"a":sa,"b":sb}}
