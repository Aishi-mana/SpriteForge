"""Non-destructive preparation of AI character artwork for modular production."""
from PIL import Image
from . import modular, alpha_cleanup

def prepare(image, options=None):
    if options is None:options={}
    if not isinstance(options,dict):raise ValueError("Invalid preparation settings")
    im=modular.decode(image)
    original_size=list(im.size)
    if not im.getchannel("A").getbbox():raise ValueError("Source has no visible artwork")
    cleanup=options.get("cleanup",False)
    crop=options.get("crop",True)
    pixel=options.get("pixel",False)
    if any(type(v) is not bool for v in (cleanup,crop,pixel)):raise ValueError("Invalid preparation flags")
    pad=modular.integer(options.get("padding",12),0,128,"padding")
    tolerance=modular.integer(options.get("tolerance",25),1,100,"background tolerance")
    info={}
    if cleanup:
        im,info=alpha_cleanup.clean(im,tolerance,mode="magic",soft=False)
    bounds=im.getchannel("A").getbbox()
    if not bounds:raise ValueError("Preparation removed all artwork")
    warnings=[]
    if info.get("note"):warnings.append(info["note"])
    if bounds==(0,0,im.width,im.height):warnings.append("Artwork touches all canvas edges; inspect background and full-body framing.")
    if crop:
        im=im.crop(bounds)
        if im.width+2*pad>1024 or im.height+2*pad>1024:raise ValueError("Prepared canvas exceeds 1024 px; reduce padding or turn off crop")
        w,h=max(16,im.width+2*pad),max(16,im.height+2*pad)
        offset=((w-im.width)//2,(h-im.height)//2)
        out=Image.new("RGBA",(w,h));out.paste(im,offset);im=out
    else:
        if min(im.size)<16:raise ValueError("Canvas must be at least 16 px per side")
        offset=(0,0)
    return {"sprite":modular.png_uri(im),"size":list(im.size),"source_size":original_size,
            "source_bounds":list(bounds),"offset":list(offset),"pixel":pixel,"removed":info.get("removed",0),
            "warnings":warnings}
