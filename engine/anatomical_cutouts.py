"""Export-only fine anatomical partition of reviewed artwork, not learned inference."""
import io,json,zipfile,base64
import numpy as np
from PIL import Image
from . import modular,modular_rig,artwork_parts,rig,modular_production

PARTS=modular_production.BODY_PARTS
LEGACY={"head":"head","torso":"torso","waist":"torso"}
for s in ("l","r"):
    LEGACY.update({s+"_upper_arm":s+"_arm_u",s+"_forearm":s+"_arm_l",s+"_hand":s+"_arm_l",s+"_thigh":s+"_leg_u",s+"_shin":s+"_leg_l",s+"_foot":s+"_leg_l"})

def extract(recipe,strokes=None):
    clean,body,key,j,valid,_=modular_rig.prepare(recipe)
    if not valid:raise ValueError("Fit and save joints for this body first")
    legacy=artwork_parts.animation_labels(body,j,clean["rig"])
    arr=np.asarray(body);opaque=arr[...,3]>0
    labels=np.full(opaque.shape,-1,np.int16)
    yy,xx=np.ogrid[:body.height,:body.width]
    def projection(a,b):
        a=np.asarray(j[a]);d=np.asarray(j[b])-a
        norm=float(d@d)
        if norm<1e-6:raise ValueError("Coincident fitted joints; refit before extraction")
        return ((xx+.5-a[0])*d[0]+(yy+.5-a[1])*d[1])/norm
    def put(name,mask):labels[mask&opaque]=PARTS.index(name)
    for name,old in LEGACY.items():
        if name not in ("waist","l_hand","r_hand","l_foot","r_foot"):put(name,legacy==rig.BONE_IDX[old])
    put("waist",(legacy==rig.BONE_IDX["torso"])&(projection("pelvis","neck")<=.24))
    for s in ("l","r"):
        put(s+"_hand",(legacy==rig.BONE_IDX[s+"_arm_l"])&(projection(s+"_elbow",s+"_wrist")>=1))
        put(s+"_foot",(legacy==rig.BONE_IDX[s+"_leg_l"])&(projection(s+"_knee",s+"_ankle")>=1))
    strokes=[] if strokes is None else strokes
    if not isinstance(strokes,list) or len(strokes)>256:raise ValueError("At most 256 anatomical corrections")
    for row in strokes:
        if not isinstance(row,list) or len(row)!=4 or row[0] not in PARTS:raise ValueError("Invalid anatomical correction")
        name,x,y,r=row
        x=modular.integer(x,0,body.width-1,"x");y=modular.integer(y,0,body.height-1,"y");r=modular.integer(r,1,128,"radius")
        put(name,((xx-x)**2+(yy-y)**2)<=r*r)
    if np.any(labels[opaque]<0):raise ValueError("Unassigned visible pixels")
    pivots={"head":"neck","torso":"pelvis","waist":"pelvis"}
    for s in ("l","r"):
        pivots.update({s+"_upper_arm":s+"_shoulder",s+"_forearm":s+"_elbow",s+"_hand":s+"_wrist",s+"_thigh":s+"_hip",s+"_shin":s+"_knee",s+"_foot":s+"_ankle"})
    rows=[];images={}
    for i,name in enumerate(PARTS):
        mask=labels==i
        pixels=np.zeros_like(arr);pixels[mask]=arr[mask]
        im=Image.fromarray(pixels,"RGBA");images[name]=im
        bbox=im.getbbox()
        rows.append({"id":name,"file":"parts/"+name+".png","pixels":int(mask.sum()),"bounds":list(bbox) if bbox else None,"offset":[0,0],"pivot":j[pivots[name]],"pivot_joint":pivots[name],"legacy_bone":LEGACY[name]})
    manifest={"version":1,"body_key":key,"canvas":list(body.size),"pixel":clean["pixel"],"joints":j,"parts":rows,"strokes":strokes,"missing":[r["id"] for r in rows if not r["pixels"]],"method":"reviewed legacy labels plus fitted-joint subdivision","note":"Visible source pixels only. Hidden anatomy and fine-part rig integration are not inferred. Embedded garments/hair are not removed."}
    return body,images,manifest

def preview(recipe,strokes=None,part="waist",radius=0):
    if part not in PARTS:raise ValueError("Unknown anatomical part")
    body,images,m=extract(recipe,strokes)
    rebuilt,masks=reconstruct(body,images,m,radius)
    return {"manifest":m,"body":modular.png_uri(body),"part":modular.png_uri(images[part]),"reconstructed":modular.png_uri(rebuilt[part]),"inferred":modular.png_uri(masks[part]) if masks else None}

def bundle(recipe,strokes=None,radius=0,patches=None):
    body,images,m=extract(recipe,strokes)
    rebuilt,masks=reconstruct(body,images,m,radius)
    apply_patches(images,rebuilt,masks,m,patches)
    binding=(recipe.get("rig") or {}).get("fine_binding")
    if binding and binding.get("replacements"):
        if binding["signature"]!=binding_signature(recipe["rig"]) or (strokes or [])!=binding["strokes"] or radius!=binding["radius"]:
            raise ValueError("Export saved binding to include replacements")
        apply_replacements(rebuilt,m,binding["replacements"])
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for path,im in [("original.png",body)]+[("parts/"+k+".png",v) for k,v in rebuilt.items()]+([("visible/"+k+".png",v) for k,v in images.items()]+[("inferred/"+k+".png",v) for k,v in masks.items()] if masks else []):
            b=io.BytesIO();im.save(b,"PNG");z.writestr(path,b.getvalue())
        z.writestr("manifest.json",json.dumps(m,indent=2))
    return out.getvalue()

# Local, bounded overlap extrapolation: never invent an entirely missing part.
JOINTS={"head":["neck"],"torso":["neck","pelvis","l_shoulder","r_shoulder"],"waist":["pelvis","l_hip","r_hip"]}
for s in ("l","r"):
    for part,a,b in (("upper_arm","shoulder","elbow"),("forearm","elbow","wrist"),("thigh","hip","knee"),("shin","knee","ankle")):
        JOINTS[s+"_"+part]=[s+"_"+a,s+"_"+b]
    JOINTS[s+"_hand"]=[s+"_wrist"]
    JOINTS[s+"_foot"]=[s+"_ankle"]

def reconstruct(body,images,m,radius):
    radius=modular.integer(radius,0,32,"overlap radius")
    if not radius:return images,{}
    source=np.asarray(body)
    rebuilt={};masks={}
    for row in m["parts"]:
        name=row["id"];arr=np.array(images[name]);visible=arr[...,3]>0
        added=np.zeros(visible.shape,bool)
        for joint in JOINTS[name]:
            cx,cy=m["joints"][joint]
            x0=max(0,int(cx)-2*radius);x1=min(body.width,int(cx)+2*radius+1)
            y0=max(0,int(cy)-2*radius);y1=min(body.height,int(cy)+2*radius+1)
            if x0>=x1 or y0>=y1:continue
            yy,xx=np.mgrid[y0:y1,x0:x1]
            local=visible[y0:y1,x0:x1]
            disk=(xx+.5-cx)**2+(yy+.5-cy)**2<=radius**2
            # Only extend beneath other visible anatomy, not into background.
            target=disk & ~local & (source[y0:y1,x0:x1,3]>0) & ~added[y0:y1,x0:x1]
            sy,sx=np.nonzero(local)
            if not len(sy):continue
            for y,x in zip(*np.nonzero(target)):
                dist=(sy-y)**2+(sx-x)**2
                k=int(dist.argmin())
                if dist[k]>radius**2:continue
                arr[y+y0,x+x0]=arr[sy[k]+y0,sx[k]+x0]
                added[y+y0,x+x0]=True
        rebuilt[name]=Image.fromarray(arr,"RGBA")
        mask=np.zeros_like(arr);mask[added]=[255,128,0,255]
        masks[name]=Image.fromarray(mask,"RGBA")
        row["inferred_pixels"]=int(added.sum())
        row["reconstructed_bounds"]=list(rebuilt[name].getbbox()) if rebuilt[name].getbbox() else None
        row["inferred_mask"]="inferred/"+name+".png"
    m["version"]=2
    m["reconstruction"]={"method":"bounded nearest visible part color at fitted joints","radius":radius,"review_required":True}
    m["note"]="Original visible pixels preserved. Overlap candidates are geometric estimates, not learned anatomy or AI inpainting. Empty parts remain missing."
    return rebuilt,masks

def blend_candidate(visible, candidate, mask, pixel=False):
    """Feather RGB toward nearest source color, exclusively within inferred pixels."""
    from scipy.ndimage import distance_transform_edt
    a=np.array(visible);b=np.asarray(candidate)
    if b.shape!=a.shape or mask.shape!=a.shape[:2]:raise ValueError("Candidate size mismatch")
    occupied=a[...,3]>0
    mask=mask & ~occupied
    if not occupied.any() or not mask.any():raise ValueError("No reconstructable overlap")
    dist,idx=distance_transform_edt(~occupied,return_indices=True)
    rgb=b[mask,:3].astype(float)
    if not pixel:
        weight=np.clip(dist[mask]/4,0,1)[:,None]
        rgb=rgb*weight+a[idx[0][mask],idx[1][mask],:3]*(1-weight)
    a[mask,:3]=np.rint(rgb).astype(np.uint8)
    a[mask,3]=255
    return Image.fromarray(a,"RGBA")

def ai_inputs(recipe,strokes,part,radius):
    if part not in PARTS:raise ValueError("Unknown anatomical part")
    body,images,m=extract(recipe,strokes)
    _,masks=reconstruct(body,images,m,radius)
    if not masks:raise ValueError("Set a positive overlap radius")
    mask=np.asarray(masks[part])[...,3]>0
    if not mask.any():raise ValueError("No inferred overlap for selected part")
    return images[part],mask,m

def apply_patches(images,rebuilt,masks,m,patches):
    if patches is None:return
    if not isinstance(patches,dict) or len(patches)>15:raise ValueError("Invalid anatomical patches")
    for name,data in patches.items():
        if name not in masks or not isinstance(data,str) or not data.startswith("data:image/png;base64,") or len(data)>24000000:
            raise ValueError("Invalid anatomical patch")
        try:
            im=Image.open(io.BytesIO(base64.b64decode(data.split(",",1)[1],validate=True)))
            if im.size!=images[name].size:raise ValueError("Patch size mismatch")
            im=im.convert("RGBA")
        except (OSError,ValueError) as e:raise ValueError("Invalid patch PNG") from e
        original=np.asarray(images[name]);candidate=np.asarray(im);mask=np.asarray(masks[name])[...,3]>0
        occupied=original[...,3]>0
        if not mask.any() or not np.array_equal(candidate[occupied],original[occupied]) or np.any(candidate[...,3][~(occupied|mask)]) or not np.all(candidate[...,3][mask]==255):
            raise ValueError("Patch no longer matches reviewed cutout and overlap")
        rebuilt[name]=im
        next(r for r in m["parts"] if r["id"]==name)["reviewed_patch"]=True
    if patches:m["note"]="Visible source preserved; reviewed patches replace geometric overlap only. Patch origin is user-supplied; visual quality requires review."


# Fine surfaces share the existing skeleton; terminal and waist offsets are
# local rotations about registered pivots, not extra editable joint positions.
LOCAL_PARTS=tuple(PARTS)

def binding_signature(profile):
    import hashlib
    data={k:v for k,v in profile.items() if k!="fine_binding"}
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def validate_binding(value):
    if not isinstance(value,dict):raise ValueError("Invalid fine binding")
    import re
    signature=value.get("signature")
    if not isinstance(signature,str) or not re.fullmatch("[0-9a-f]{64}",signature):raise ValueError("Invalid fine binding signature")
    radius=modular.integer(value.get("radius",0),0,32,"overlap radius")
    strokes=value.get("strokes",[])
    if not isinstance(strokes,list) or len(strokes)>256:raise ValueError("Invalid fine strokes")
    clean=[]
    for row in strokes:
        if not isinstance(row,list) or len(row)!=4 or row[0] not in PARTS:raise ValueError("Invalid fine stroke")
        clean.append([row[0],modular.integer(row[1],0,1023,"x"),modular.integer(row[2],0,1023,"y"),modular.integer(row[3],1,128,"radius")])
    patches=value.get("patches",{})
    if not isinstance(patches,dict) or any(k not in PARTS or not isinstance(v,str) or not v.startswith("data:image/png;base64,") for k,v in patches.items()) or sum(map(len,patches.values()))>24_000_000:
        raise ValueError("Invalid or oversized fine patches")
    replacements=value.get("replacements",{})
    if not isinstance(replacements,dict) or any(k not in PARTS or not isinstance(v,str) or not v.startswith("data:image/png;base64,") for k,v in replacements.items()) or sum(map(len,replacements.values()))>24_000_000:
        raise ValueError("Invalid or oversized limb replacements")
    angles=value.get("angles",{})
    if not isinstance(angles,dict) or any(k not in LOCAL_PARTS for k in angles):raise ValueError("Invalid local part angles")
    import math
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>90 for v in angles.values()):raise ValueError("Local angles must be between -90 and 90 degrees")
    tracks=validate_tracks(value.get("tracks",{}))
    seam=modular.integer(value.get("seam",0),0,12,"fine seam radius")
    return {"signature":signature,"radius":radius,"strokes":clean,"patches":patches,"replacements":replacements,"angles":angles,"tracks":tracks,"seam":seam,"flex":modular.integer(value.get("flex",0),0,32,"fine flex radius"),"sync_equipment":value.get("sync_equipment",False) is True}

def bind(recipe,strokes=None,radius=0,patches=None,angles=None):
    clean,_,_,_,valid,_=modular_rig.prepare(recipe)
    if not valid:raise ValueError("Fit and save joints first")
    profile=clean["rig"]
    prior=profile.get("fine_binding",{})
    binding=validate_binding({"signature":binding_signature(profile),"strokes":strokes or [],"radius":radius,"patches":patches or {},"angles":angles or {},"replacements":prior.get("replacements",{}),"tracks":prior.get("tracks",{}),"seam":prior.get("seam",0),"flex":prior.get("flex",0),"sync_equipment":prior.get("sync_equipment",False)})
    surfaces,manifest=bound_surfaces(recipe,binding)
    return {**profile,"fine_binding":binding},manifest

def bound_surfaces(recipe,binding):
    body,images,m=extract(recipe,binding["strokes"])
    if body.width*body.height*len(PARTS)>16_000_000:raise ValueError("Fine anatomy exceeds source surface budget")
    rebuilt,masks=reconstruct(body,images,m,binding["radius"])
    apply_patches(images,rebuilt,masks,m,binding["patches"])
    if m["missing"]:raise ValueError("Correct missing anatomical parts before binding: "+", ".join(m["missing"]))
    apply_replacements(rebuilt,m,binding.get("replacements",{}))
    surfaces=[(row["id"],row["legacy_bone"],row["pivot"],rebuilt[row["id"]],binding["angles"].get(row["id"],0)) for row in m["parts"]]
    return surfaces,m


def validate_tracks(tracks):
    import math
    if not isinstance(tracks,dict) or any(c not in rig.CLIPS for c in tracks):raise ValueError("Invalid fine animation clips")
    result={}
    for clip,parts in tracks.items():
        if not isinstance(parts,dict) or any(p not in LOCAL_PARTS for p in parts):raise ValueError("Invalid fine animation parts")
        result[clip]={}
        for part,keys in parts.items():
            if not isinstance(keys,list) or len(keys)>32:raise ValueError("At most 32 fine keys per track")
            seen=set();rows=[]
            for k in keys:
                if not isinstance(k,list) or len(k)!=2:raise ValueError("Invalid fine key")
                t,a=k
                if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in k) or not 0<=t<=1 or abs(a)>90 or t in seen:raise ValueError("Invalid or duplicate fine key")
                seen.add(t);rows.append([float(t),float(a)])
            result[clip][part]=sorted(rows)
    return result

def update_motion(recipe,tracks,seam,flex=None,sync_equipment=None):
    clean,_,_,_,valid,_=modular_rig.prepare(recipe)
    if not valid or not clean["rig"].get("fine_binding"):raise ValueError("Bind reviewed fine anatomy first")
    profile=clean["rig"];binding=profile["fine_binding"]
    if binding["signature"]!=binding_signature(profile):raise ValueError("Reviewed binding changed; rebind anatomy")
    binding=validate_binding({**binding,"tracks":tracks,"seam":seam,"flex":binding["flex"] if flex is None else flex,"sync_equipment":binding["sync_equipment"] if sync_equipment is None else sync_equipment})
    return {**profile,"fine_binding":binding}


def apply_replacements(rebuilt,manifest,replacements):
    """Explicit user replacements are registered full-canvas PNGs, not overlap patches."""
    for name,data in replacements.items():
        try:
            raw=base64.b64decode(data.split(",",1)[1],validate=True)
            with Image.open(io.BytesIO(raw)) as source:
                if source.format!="PNG" or source.size!=rebuilt[name].size:
                    raise ValueError("Replacement must be a registered full-canvas PNG")
                im=source.convert("RGBA")
        except (OSError,ValueError,KeyError,IndexError) as e:
            raise ValueError("Invalid registered replacement PNG") from e
        if not im.getbbox():raise ValueError("Replacement cannot be empty")
        rebuilt[name]=im
        next(row for row in manifest["parts"] if row["id"]==name)["replacement"]=True

def replace_part(recipe,part,image):
    clean,_,_,_,valid,_=modular_rig.prepare(recipe)
    if not valid or not clean["rig"].get("fine_binding"):raise ValueError("Bind reviewed anatomy first")
    if part not in PARTS:raise ValueError("Unknown anatomical part")
    profile=clean["rig"];binding=profile["fine_binding"]
    if binding["signature"]!=binding_signature(profile):raise ValueError("Reviewed binding changed; rebind anatomy")
    replacements=dict(binding.get("replacements",{}))
    if image is None:replacements.pop(part,None)
    else:replacements[part]=image
    binding=validate_binding({**binding,"replacements":replacements})
    bound_surfaces(clean,binding)
    return {**profile,"fine_binding":binding}
