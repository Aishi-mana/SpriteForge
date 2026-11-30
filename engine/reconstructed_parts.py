"""Approved hidden-region pixels, never replacements of visible source pixels."""
import numpy as np
from PIL import Image
from . import modular, rig

def validate(value):
    if not isinstance(value,dict) or any(k not in rig.BONE_NAMES for k in value):raise ValueError("Invalid reconstructed bone parts")
    if any(not isinstance(v,str) for v in value.values()) or sum(map(len,value.values()))>12_000_000:raise ValueError("Reconstruction exceeds 12 MB budget")
    return {k:modular.png_uri(modular.decode(v)) for k,v in value.items()}

def patches(body,labels,profile):
    result={}
    for bone,uri in profile.get("reconstructed_parts",{}).items():
        im=modular.decode(uri)
        if im.size!=body.size:raise ValueError("Reconstructed part canvas mismatch")
        a=np.asarray(im).copy()
        # Only hidden pixels within the original silhouette; preserve rest-pose silhouette.
        allowed=(np.asarray(body)[...,3]>0)&(labels!=rig.BONE_IDX[bone])
        if np.any((a[...,3]>0)&~allowed):raise ValueError("Reconstructed patch overlaps its own visible pixels or extends outside original silhouette")
        if np.count_nonzero(a[...,3])>body.width*body.height*.25:raise ValueError("Reconstructed patch exceeds region budget")
        result[bone]=im
    return result

def accept(recipe,part,candidate,feather_width=0):
    from . import modular_rig,artwork_parts
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    if not valid or part not in rig.BONE_NAMES:raise ValueError("Save fitted joints and select a bone part")
    labels=artwork_parts.animation_labels(body,joints,clean["rig"])
    original=artwork_parts.part_image(body,labels,part)
    im=modular.decode(candidate)
    if im.size!=body.size:raise ValueError("Candidate canvas mismatch")
    a=np.asarray(im).copy();old=np.asarray(original)
    visible=old[...,3]>0
    if not np.array_equal(a[visible],old[visible]):raise ValueError("Candidate visible pixels differ from reviewed binding; save matching masks first")
    a[visible]=0
    a[np.asarray(body)[...,3]==0]=0
    if not np.any(a[...,3]):raise ValueError("No hidden pixels inside original silhouette")
    profile=clean["rig"]
    patch=feather(body,labels,part,Image.fromarray(a,"RGBA"),feather_width)
    previous=profile.get("reconstructed_parts",{}).get(part)
    if previous is not None:patch=Image.alpha_composite(modular.decode(previous),patch)
    profile["reconstructed_parts"]=validate({**profile.get("reconstructed_parts",{}),part:modular.png_uri(patch)})
    patches(body,labels,profile)
    return profile

def complete(body,labels,profile):
    from . import artwork_parts
    extra=patches(body,labels,profile)
    return {bone:Image.alpha_composite(extra.get(bone,Image.new("RGBA",body.size)),artwork_parts.part_image(body,labels,bone)) for bone in rig.BONE_NAMES}

def suggest(recipe,part):
    """Rank bounded overlap hints from fitted joint geometry, not hidden-pixel inference."""
    from scipy.ndimage import distance_transform_edt
    from . import modular_rig,artwork_parts
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    if not valid or part not in rig.BONE_NAMES:raise ValueError("Save fitted joints and select a bone part")
    labels=artwork_parts.animation_labels(body,joints,clean["rig"])
    own=labels==rig.BONE_IDX[part]
    if not own.any():raise ValueError("Selected bone has no visible pixels")
    opaque=np.asarray(body)[...,3]>0
    dist=distance_transform_edt(~own)
    w,h=body.size
    bone=rig.BONES[rig.BONE_IDX[part]]
    radius=max(2,min(32,round(max(w,h)*.035)))
    yy,xx=np.ogrid[:h,:w]
    existing=patches(body,labels,clean["rig"]).get(part)
    available=opaque & ~own & (dist<=radius)
    if existing is not None:available &= np.asarray(existing)[...,3]==0
    rows=[]
    for joint in bone[1:3]:
        x,y=joints[joint]
        mask=available & ((xx-x)**2+(yy-y)**2<=radius**2)
        ys,xs=np.where(mask)
        if not len(xs):continue
        region=[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)]
        rows.append({"joint":joint,"region":region,"pixels":int(mask.sum())})
    return {"body_key":key,"part":part,"suggestions":sorted(rows,key=lambda r:-r["pixels"]),"source":"joint overlap estimate"}

def feather(body,labels,part,patch,width=2):
    """Optional inward alpha taper, confined to approved inferred pixels."""
    from scipy.ndimage import distance_transform_edt
    width=modular.integer(width,0,8,"feather width")
    if not width:return patch.copy()
    arr=np.asarray(patch).copy()
    mask=arr[...,3]>0
    if not mask.any():return patch.copy()
    distance=distance_transform_edt(mask)
    arr[...,3]=np.rint(arr[...,3]*np.minimum(1.,distance/(width+1))).astype(np.uint8)
    arr[~mask]=0
    return Image.fromarray(arr,"RGBA")

def bundle(recipe):
    """Portable saved-binding cutouts with provenance and editable recipe."""
    import io,json,zipfile
    from . import modular_rig,artwork_parts
    clean,body,key,joints,valid,_=modular_rig.prepare(recipe)
    if not valid:raise ValueError("Save fitted joints before exporting complete cutouts")
    labels=artwork_parts.animation_labels(body,joints,clean["rig"])
    extra=patches(body,labels,clean["rig"])
    completed=complete(body,labels,clean["rig"])
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        def png(path,im):
            data=io.BytesIO();im.save(data,"PNG");z.writestr(path,data.getvalue())
        png("original.png",body)
        rows=[]
        for bone in rig.BONE_NAMES:
            visible="visible/"+bone+".png";full="complete/"+bone+".png"
            png(visible,artwork_parts.part_image(body,labels,bone));png(full,completed[bone])
            row={"id":bone,"visible":visible,"complete":full,"inferred":None}
            if bone in extra:
                row["inferred"]="inferred/"+bone+".png";png(row["inferred"],extra[bone])
            rows.append(row)
        faces=[]
        for i,l in enumerate(clean["layers"]):
            if not l.get("face"):continue
            path=f"face/{i:02d}.png"
            png(path,modular.decode(l["image"]))
            faces.append({**{k:v for k,v in l.items() if k!="image"},"file":path})
        equipment=[]
        for i,l in enumerate(clean["layers"]):
            if l["category"]=="body" or l.get("face"):continue
            path=f"equipment/{i:02d}.png"
            png(path,modular.decode(l["image"]))
            equipment.append({**{k:v for k,v in l.items() if k!="image"},"file":path})
        z.writestr("recipe.json",json.dumps(clean,indent=2))
        z.writestr("manifest.json",json.dumps({"version":1,"body_key":key,"size":list(body.size),"joints":joints,"parts":rows,"face":faces,"equipment":equipment,"expression_presets":clean.get("expression_presets",[]),"note":"Complete cutouts may overlap; use fitted skeleton and depth ordering. Inferred regions are approved estimates."},indent=2))
    return buf.getvalue()
