"""Export-only fine anatomical partition of reviewed artwork, not learned inference."""
import io,json,zipfile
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

def preview(recipe,strokes=None,part="waist"):
    if part not in PARTS:raise ValueError("Unknown anatomical part")
    body,images,m=extract(recipe,strokes)
    return {"manifest":m,"body":modular.png_uri(body),"part":modular.png_uri(images[part])}

def bundle(recipe,strokes=None):
    body,images,m=extract(recipe,strokes)
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for path,im in [("original.png",body)]+[("parts/"+k+".png",v) for k,v in images.items()]:
            b=io.BytesIO();im.save(b,"PNG");z.writestr(path,b.getvalue())
        z.writestr("manifest.json",json.dumps(m,indent=2))
    return out.getvalue()
