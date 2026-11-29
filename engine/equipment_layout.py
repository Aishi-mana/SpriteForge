"""Joint-relative equipment targets and explicit manual anchor alignment."""
import hashlib
import math
from PIL import Image
from . import modular, modular_assets, rig

# Canvas side follows the existing l/r rig convention.
TARGETS={"weapon":"wrist","shield":"wrist","helmet":"head","chestplate":"chest",
         "pauldron":"shoulder","bracer":"forearm","greave":"shin",
         "single_boot":"ankle","wings":"chest","cape":"chest","belt":"pelvis"}

def guide(recipe,body,profile,hand="right"):
    if profile not in TARGETS:raise ValueError("Unknown equipment target")
    if hand not in ("left","right"):raise ValueError("Invalid equipment side")
    if not isinstance(recipe,dict) or body.size!=(recipe["width"],recipe["height"]):
        raise ValueError("Equipment guide must match the character canvas")
    w,h=body.size
    marks=modular_assets.body_landmarks(body)
    x,y,r,b=marks["body"];height=b-y
    saved=recipe.get("rig")
    key=hashlib.sha256(f"{w}x{h}:".encode()+body.tobytes()).hexdigest()
    verified=saved is not None and saved["body_key"]==key
    joints=saved["joints"] if verified else rig.autoplace(body)
    if any(not (0<=a<=w and 0<=b<=h) for a,b in joints.values()):
        raise ValueError("Equipment joint outside character canvas")
    side=hand[0]
    def mid(a,b):return [(v+z)/2 for v,z in zip(joints[a],joints[b])]
    target_type=TARGETS[profile]
    if target_type=="chest":target=mid("neck","pelvis")
    elif target_type=="forearm":target=mid(side+"_elbow",side+"_wrist")
    elif target_type=="shin":target=mid(side+"_knee",side+"_ankle")
    elif target_type in ("wrist","shoulder","ankle"):target=joints[side+"_"+target_type]
    else:target=joints[target_type]
    # Cape and wings attach near the shoulders rather than the middle of the chest.
    if profile in ("cape","wings"):target=mid("l_shoulder","r_shoulder")
    if profile=="helmet" and not verified:
        # Legacy estimated head joint is at the crown; center the head band instead.
        hx,hy,hr,hb=marks["head"];target=[(hx+hr)/2,(hy+hb)/2]
    tx,ty=target
    # Generous fit areas: guides are recommendations, not segmentation masks.
    rx,ry={
        "weapon":(.40,.43),"shield":(.23,.27),"helmet":(.24,.19),
        "chestplate":(.27,.24),"pauldron":(.16,.13),"bracer":(.15,.20),
        "greave":(.16,.23),"single_boot":(.16,.17),"wings":(.65,.38),
        "cape":(.38,.56),"belt":(.27,.10)}[profile]
    left=max(0,min(w-1,math.floor(tx-height*rx)))
    top=max(0,min(h-1,math.floor(ty-height*ry)))
    right=max(left+1,min(w,math.ceil(tx+height*rx)))
    bottom=max(top+1,min(h,math.ceil(ty+height*ry)))
    rect=(left,top,right,bottom)
    mask=Image.new("L",body.size,0);mask.paste(255,rect)
    return rect,mask,{**marks,"equipment_target":{"point":[round(float(tx),3),round(float(ty),3)],
                 "kind":target_type,"side":hand,"profile":profile,
                 "joint_source":"saved_rig" if verified else "estimated_joints",
                 "review_required":True}}
