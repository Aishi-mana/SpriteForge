"""Reviewed joint-guided raster cutouts and bounded hidden-region reconstruction."""
import io,json,zipfile
import numpy as np
from PIL import Image,ImageDraw
from . import modular,modular_rig,rig,custom_cleanup

PARTS=tuple(rig.BONE_NAMES)+("hair","clothing","accessory")
COLORS=rig.BONE_RGB[:10]+[(120,70,200),(240,170,60),(60,200,140)]
def split(recipe,strokes=None,detected=None,confidence=0.65):
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    if detected is None:
        labels=assign(body,joints,strokes)
    else:
        labels,_,_,_=semantic_labels(body,joints,detected,confidence)
        labels=apply_strokes(body,labels,strokes)
    return body,labels,key,joints,valid,clean["pixel"]

def assign(body,joints,strokes=None):
    if body.width*body.height>1_048_576:raise ValueError("Canvas too large")
    labels=rig.assign_parts(body,joints,hd=True)
    return apply_strokes(body,labels,strokes)

def apply_strokes(body,labels,strokes=None):
    alpha=np.asarray(body)[...,3]>0
    labels=labels.copy()
    strokes=[] if strokes is None else strokes
    if not isinstance(strokes,list) or len(strokes)>256:raise ValueError("At most 256 correction strokes")
    for s in strokes:
        if not isinstance(s,list) or len(s)!=4 or s[0] not in PARTS:raise ValueError("Invalid part brush")
        x=modular.integer(s[1],0,body.width-1,"brush x");y=modular.integer(s[2],0,body.height-1,"brush y")
        r=modular.integer(s[3],1,128,"brush radius")
        x0,x1=max(0,x-r),min(body.width,x+r+1);y0,y1=max(0,y-r),min(body.height,y+r+1)
        yy,xx=np.ogrid[y0:y1,x0:x1]
        mask=((xx-x)**2+(yy-y)**2<=r*r)&alpha[y0:y1,x0:x1]
        labels[y0:y1,x0:x1][mask]=PARTS.index(s[0])
    return labels


def _decode_mask(mask_uri):
    """Read an RGBA PNG without the compositor's implicit RGBA conversion."""
    import base64,io
    if not isinstance(mask_uri,str) or not mask_uri.startswith("data:image/png;base64,") or len(mask_uri)>11_000_000:
        raise ValueError("Semantic mask must be a bounded lossless RGBA PNG")
    try:
        raw=base64.b64decode(mask_uri.split(",",1)[1],validate=True)
        with Image.open(io.BytesIO(raw)) as img:
            if img.format!="PNG" or img.mode!="RGBA" or max(img.size)>1024:
                raise ValueError("Semantic mask must be an RGBA PNG no larger than 1024 per side")
            img.load()
            return img.copy()
    except (OSError,ValueError,base64.binascii.Error) as exc:
        raise ValueError("Invalid semantic mask: "+str(exc)) from exc

def encode_semantic_mask(labels, confidence=None):
    """Encode model label IDs in red and per-pixel confidence in alpha.

    Green and blue must be zero. Zero alpha means "use joint-guided fallback".
    Does not perform inference.
    """
    ids=np.asarray(labels)
    if ids.ndim!=2 or ids.size>1_048_576 or not np.issubdtype(ids.dtype,np.integer):
        raise ValueError("Invalid semantic label raster")
    if np.any(ids<0) or np.any(ids>=len(PARTS)):
        raise ValueError("Unknown semantic part index")
    if confidence is None:confidence=np.full(ids.shape,255,dtype=np.uint8)
    conf=np.asarray(confidence)
    if conf.shape!=ids.shape or np.any(conf<0) or np.any(conf>255):
        raise ValueError("Invalid semantic confidence raster")
    rgba=np.zeros((*ids.shape,4),dtype=np.uint8)
    rgba[...,0]=ids
    rgba[...,3]=conf
    return modular.png_uri(Image.fromarray(rgba,"RGBA"))


def validate_semantic_binding(value):
    """Validate portable semantic input before storing it in a rig profile."""
    if not isinstance(value,dict):raise ValueError("Invalid semantic binding")
    detected=value.get("detected")
    confidence=value.get("confidence",0.65)
    if not isinstance(detected,dict):raise ValueError("Invalid semantic result")
    model=detected.get("model")
    palette=detected.get("palette")
    if not isinstance(model,str) or not model.strip() or len(model)>100:raise ValueError("Invalid semantic model")
    if not isinstance(palette,list) or not palette or len(palette)>len(PARTS) or any(not isinstance(p,str) or p not in PARTS for p in palette) or len(set(palette))!=len(palette):raise ValueError("Invalid semantic palette")
    if isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0<=confidence<=1:raise ValueError("Invalid semantic confidence")
    mask=detected.get("mask")
    raw=np.asarray(_decode_mask(mask))
    if np.any(raw[...,1:3]) or np.any((raw[...,0]>=len(palette)) & (raw[...,3]>0)):raise ValueError("Invalid semantic mask classes")
    return {"detected":{"model":model,"palette":list(palette),"mask":mask},"confidence":float(confidence)}

def bound_labels(body,joints,profile):
    binding=profile.get("semantic_binding")
    if binding is None:return assign(body,joints,profile.get("part_strokes",[]))
    labels,_,_,_=semantic_labels(body,joints,binding["detected"],binding["confidence"])
    return apply_strokes(body,labels,profile.get("part_strokes",[]))

def animation_labels(body,joints,profile):
    labels=bound_labels(body,joints,profile)
    # Clothing and accessories embedded in artwork remain coarse rigid groups.
    for part,bone in (("hair","head"),("clothing","torso"),("accessory","torso")):
        labels[labels==PARTS.index(part)]=rig.BONE_IDX[bone]
    return labels

def semantic_labels(body, joints, detected, confidence=0.65):
    """Combine externally inferred per-pixel semantic labels with joint-guided anatomy.

    No model is silently substituted: detected must be a user-selected model's
    explicit result. Human review remains required before binding.
    """
    if not isinstance(detected,dict):
        raise ValueError("Expected semantic result with model and labeled PNG mask")
    model=detected.get("model")
    if not isinstance(model,str) or not model.strip() or len(model)>100:
        raise ValueError("Name the segmentation model")
    if isinstance(confidence,bool) or not isinstance(confidence,(float,int)) or not 0 <= confidence <= 1:
        raise ValueError("Invalid semantic confidence")
    mask_uri=detected.get("mask")
    if not isinstance(mask_uri,str) or not mask_uri.startswith("data:image/png;base64,"):
        raise ValueError("Semantic mask must be a lossless RGBA PNG")
    raw=_decode_mask(mask_uri)
    if raw.size != body.size:
        raise ValueError("Semantic mask must match original canvas exactly")
    palette=detected.get("palette")
    if not isinstance(palette,list) or not palette or len(palette)>len(PARTS) or len(set(palette))!=len(palette) or any(p not in PARTS for p in palette):
        raise ValueError("Invalid semantic palette")
    rgba=np.asarray(raw)
    if np.any(rgba[...,1:3]):
        raise ValueError("Semantic mask G/B channels must be zero")
    ids=rgba[...,0].astype(np.int16)
    scores=rgba[...,3]
    if np.any((ids>=len(palette)) & (scores>0)):
        raise ValueError("Semantic mask contains an unknown class index")
    alpha=np.asarray(body)[...,3]>0
    if body.width*body.height>1_048_576:raise ValueError("Canvas too large")
    labels=rig.assign_parts(body,joints,hd=True)
    accepted=alpha & (scores>0) & (scores>=int(round(confidence*255)))
    lookup=np.array([PARTS.index(p) for p in palette],dtype=labels.dtype)
    labels[accepted]=lookup[ids[accepted]]
    return labels, int(accepted.sum()), int(alpha.sum()), model

def semantic_preview(recipe, detected, strokes=None, part="torso", confidence=0.65):
    """Preview model-assisted partition without persisting or changing original pixels."""
    body,_,key,joints,valid,pixel=split(recipe)
    labels,count,total,model=semantic_labels(body,joints,detected,confidence)
    labels=apply_strokes(body,labels,strokes)
    return _preview_images(body,labels,key,valid,part,source="semantic",model=model,accepted=count,total=total)

def part_image(body,labels,name):
    if name not in PARTS:raise ValueError("Unknown part")
    arr=np.asarray(body).copy()
    arr[labels!=PARTS.index(name)]=0
    return Image.fromarray(arr,"RGBA")

def preview(recipe,strokes=None,part="torso",detected=None,confidence=0.65):
    body,labels,key,joints,valid,pixel=split(recipe,strokes,detected,confidence)
    return _preview_images(body,labels,key,valid,part)

def _preview_images(body,labels,key,valid,part,**extra):
    if part not in PARTS:raise ValueError("Unknown part")
    overlay=np.zeros((*labels.shape,4),np.uint8)
    for i,color in enumerate(COLORS):overlay[labels==i]=(*color,180)
    return dict(body=modular.png_uri(body),overlay=modular.png_uri(Image.fromarray(overlay)),
        visible=modular.png_uri(part_image(body,labels,part)),body_key=key,saved_rig=valid,
        size=list(body.size),parts=[{"id":p,"pixels":int((labels==i).sum())} for i,p in enumerate(PARTS)],**extra)

def reconstruction_inputs(recipe,strokes,part,region,detected=None,confidence=0.65):
    body,labels,key,joints,valid,pixel=split(recipe,strokes,detected,confidence)
    visible=part_image(body,labels,part)
    occupied=np.asarray(visible)[...,3]>0
    if not occupied.any():raise ValueError("Selected part has no visible pixels")
    if not isinstance(region,list) or len(region)!=4:raise ValueError("Select a reconstruction rectangle")
    w,h=body.size
    x=modular.integer(region[0],0,w-1,"x");y=modular.integer(region[1],0,h-1,"y")
    rw=modular.integer(region[2],1,w-x,"width");rh=modular.integer(region[3],1,h-y,"height")
    mask=np.zeros((h,w),bool);mask[y:y+rh,x:x+rw]=True
    mask &= ~occupied
    # Rig bone reconstruction must match the acceptance silhouette and saved
    # animation label mapping, including embedded hair/clothing labels.
    if valid and part in rig.BONE_NAMES:
        clean,_,_,_,_,_=modular_rig.prepare(recipe)
        saved=animation_labels(body,joints,clean["rig"])
        reviewed=labels.copy()
        for name,bone in (("hair","head"),("clothing","torso"),("accessory","torso")):
            reviewed[reviewed==PARTS.index(name)]=rig.BONE_IDX[bone]
        if not np.array_equal(saved,reviewed):raise ValueError("Bind reviewed parts to saved joints before reconstructing")
        visible=part_image(body,saved,part)
        occupied=np.asarray(visible)[...,3]>0
        mask &= ~occupied & (np.asarray(body)[...,3]>0)
    if not mask.any() or mask.mean()>.25:raise ValueError("Choose missing pixels covering at most 25% of canvas")
    # Explicitly fill only the user-approved region; visible part pixels are never editable.
    return visible,mask,pixel,key

def reconstruct(visible,mask,pixel,inpaint_fn,*args,**kwargs):
    # Seed selected missing pixels with neighboring visible color so the existing
    # alpha-locked inpaint path can generate opaque overlap without changing source pixels.
    from scipy.ndimage import distance_transform_edt
    arr=np.asarray(visible).copy()
    occupied=arr[...,3]>0
    _,indices=distance_transform_edt(~occupied,return_indices=True)
    arr[mask,:3]=arr[indices[0][mask],indices[1][mask],:3]
    arr[mask,3]=255
    seeded=Image.fromarray(arr,"RGBA")
    out,info=custom_cleanup.cleanup(seeded,mask,{"alpha_lock":True,"palette_lock":False},inpaint_fn,*args,pixel=pixel,**kwargs)
    result=np.asarray(visible).copy();result[mask]=np.asarray(out)[mask]
    return Image.fromarray(result,"RGBA"),info

def bundle(recipe,strokes=None,detected=None,confidence=0.65):
    body,labels,key,joints,valid,pixel=split(recipe,strokes,detected,confidence)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        def png(path,im):
            b=io.BytesIO();im.save(b,"PNG");z.writestr(path,b.getvalue())
        png("original.png",body)
        rows=[]
        for i,name in enumerate(PARTS):
            path="visible/"+name+".png"
            png(path,part_image(body,labels,name))
            rows.append({"id":name,"file":path,"pixels":int((labels==i).sum())})
        z.writestr("manifest.json",json.dumps(dict(version=1,source="reviewed_semantic_partition" if detected is not None else "reviewed_joint_partition",body_key=key,size=list(body.size),joints=joints,pixel=pixel,parts=rows,strokes=strokes or []),indent=2))
    return buf.getvalue()
