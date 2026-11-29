"""Deterministic featureless game-character template and rest geometry."""
from PIL import Image, ImageDraw
import math
import re

BUILDS={"masculine":(0.165,0.115,0.125),"feminine":(0.133,0.143,0.105),"androgynous":(0.145,0.125,0.112)}
PROPORTIONS={"chibi":(0.24,0.47),"anime":(0.15,0.48),"realistic":(0.115,0.49),"muscular":(0.13,0.48),"slender":(0.13,0.48)}
VIEWS=("front","side","back","three_quarter")
POSES=("neutral","a_pose","t_pose")
SIZES=(32,64,96,128,160,256,512,768,1024)
ASPECTS={"square":(1,1),"portrait":(3,4),"tall":(2,3)}
SCALES=("head_scale","shoulder_scale","hip_scale","leg_scale","limb_scale")

def preset(build="androgynous",proportions="anime",view="front",pose="a_pose",size=128,color="#C6A58B",pixel=True,
           aspect="square",head_scale=1.,shoulder_scale=1.,hip_scale=1.,leg_scale=1.,limb_scale=1.):
    if build not in BUILDS or proportions not in PROPORTIONS or view not in VIEWS or pose not in POSES or type(size) is not int or size not in SIZES or aspect not in ASPECTS or type(pixel) is not bool:
        raise ValueError("Invalid mannequin preset")
    if not isinstance(color,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",color):
        raise ValueError("Use a six-digit RGB hex color")
    scales=(head_scale,shoulder_scale,hip_scale,leg_scale,limb_scale)
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not .8<=v<=1.2 for v in scales):
        raise ValueError("Proportion adjustments must be between 80 and 120 percent")
    return dict(build=build,proportions=proportions,view=view,pose=pose,size=size,color=color,pixel=pixel,aspect=aspect,**dict(zip(SCALES,scales)))

def validate_saved(value):
    if value is None:return None
    if not isinstance(value,dict) or set(value)-{"build","proportions","view","pose","size","color","pixel","aspect",*SCALES}:
        raise ValueError("Invalid body template preset")
    try:return preset(**value)
    except (TypeError,KeyError) as exc:raise ValueError("Invalid body template preset") from exc

def _geometry(p):
    sh,hip,waist=BUILDS[p["build"]]
    head,leg=PROPORTIONS[p["proportions"]]
    if p["proportions"]=="muscular":sh*=1.17
    if p["proportions"]=="slender":sh*=.88;hip*=.85;waist*=.83
    if p["proportions"]=="chibi":sh*=1.15;hip*=1.1
    head*=p["head_scale"];leg*=p["leg_scale"]
    projection={"front":1,"back":1,"side":.47,"three_quarter":.78}[p["view"]]
    sh*=projection*p["shoulder_scale"];hip*=projection*p["hip_scale"];waist*=projection*(p["hip_scale"]+p["shoulder_scale"])/2
    top=.07;neck=top+head;shoulder=neck+.055;pelvis=max(.92-leg,shoulder+.10)
    joints={"head":(.5,top+head*.52),"neck":(.5,neck),"pelvis":(.5,pelvis)}
    arms=[];legs=[]
    for sign,side in ((-1,"l"),(1,"r")):
        x=.5+sign*hip*.58;foot=.5+sign*hip*.70;knee=(pelvis+.86)/2
        points=[(x,pelvis),(foot,knee),(foot,.90)]
        legs.append(points)
        joints.update({side+"_"+k:v for k,v in zip(("hip","knee","ankle"),points)})
        x=.5+sign*sh
        if p["pose"]=="t_pose":elbow=(.5+sign*max(.30,sh+.025),shoulder+.005);hand=(.5+sign*.425,shoulder+.01)
        elif p["pose"]=="a_pose":elbow=(.5+sign*(sh+.085),shoulder+.105);hand=(.5+sign*(sh+.15),shoulder+.22)
        else:elbow=(.5+sign*(sh+.018),shoulder+.15);hand=(.5+sign*(sh+.022),min(.73,shoulder+.29))
        points=[(x,shoulder),elbow,hand];arms.append(points)
        joints.update({side+"_"+k:v for k,v in zip(("shoulder","elbow","wrist"),points)})
    # Preserve aspect ratio: square rest geometry is uniformly scaled to fit the
    # selected canvas, centered horizontally and registered to the same foot line.
    aw,ah=ASPECTS[p["aspect"]];h=p["size"];w=round(h*aw/ah)
    # Extra clearance for widest poses and thick limbs; legacy defaults use scale 1.
    margin=.045*p["limb_scale"]
    reach=max(abs(x-.5) for x,y in joints.values())+margin
    factor=min(1.,(w/h)*.47/max(reach,.001))
    ox=w/2-h*factor/2;oy=h*.95-h*factor*.95
    def transform(x,y):return (ox+x*h*factor,oy+y*h*factor)
    return dict(sh=sh,hip=hip,waist=waist,head=head,neck=neck,shoulder=shoulder,pelvis=pelvis,arms=arms,legs=legs,joints=joints,size=(w,h),scale=h*factor,offset=(ox,oy),transform=transform)

def describe(value):
    p=validate_saved(value)
    if p is None:raise ValueError("Choose a template preset")
    g=_geometry(p)
    return {"size":list(g["size"]),"joints":{k:[round(v,3) for v in g["transform"](*xy)] for k,xy in g["joints"].items()},
            "pivot":[g["size"][0]/2,round(g["size"][1]*.95,3)],"preset":p}

def render(build="androgynous",proportions="anime",view="front",pose="a_pose",size=128,color="#C6A58B",pixel=True,
           aspect="square",head_scale=1.,shoulder_scale=1.,hip_scale=1.,leg_scale=1.,limb_scale=1.,_part=None):
    p=preset(build,proportions,view,pose,size,color,pixel,aspect,head_scale,shoulder_scale,hip_scale,leg_scale,limb_scale)
    g=_geometry(p);w,h=g["size"];scale=g["scale"];ox,oy=g["offset"]
    rgb=tuple(int(color[i:i+2],16) for i in (1,3,5))
    light=tuple(min(255,int(c*1.08+5)) for c in rgb);shade=tuple(int(c*.80) for c in rgb)
    ss=4 if pixel else 2
    im=Image.new("RGBA",(w*ss,h*ss));d=ImageDraw.Draw(im)
    sh,hip,waist,head,neck,shoulder,pelvis=(g[k] for k in ("sh","hip","waist","head","neck","shoulder","pelvis"))
    def pt(x,y):return (round((ox+x*scale)*ss),round((oy+y*scale)*ss))
    def ellipse(x,y,rx,ry,c):d.ellipse((*pt(x-rx,y-ry),*pt(x+rx,y+ry)),fill=c)
    def limb(points,radii,c):
        radii=[v*limb_scale for v in radii]
        for i in range(len(points)-1):
            a,b=points[i],points[i+1];dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy) or 1
            nx,ny=-dy/n,dx/n;ra,rb=radii[i],radii[i+1]
            d.polygon([pt(a[0]+nx*ra,a[1]+ny*ra),pt(b[0]+nx*rb,b[1]+ny*rb),pt(b[0]-nx*rb,b[1]-ny*rb),pt(a[0]-nx*ra,a[1]-ny*ra)],fill=c)
        for (x,y),r in zip(points,radii):ellipse(x,y,r,r,c)
    if _part is not None:
        # Isolated rest geometry, including the joint caps that other parts hide.
        side=_part[:1]
        i=0 if side=="l" else 1
        tint=shade if i==0 and view in ("side","three_quarter") else rgb
        if _part in ("l_leg_u","r_leg_u","l_leg_l","r_leg_l","l_foot","r_foot"):
            points=g["legs"][i]
            if _part.endswith("_u"):limb(points[:2],[.047,.035],tint)
            elif _part.endswith("_l"):limb(points[1:],[.035,.025],tint)
            else:
                ellipse(*points[-1],.025*limb_scale,.025*limb_scale,tint)
                ellipse(points[-1][0]+(.018 if view=="side" else 0),.925,.041*limb_scale,.023,rgb)
        elif _part in ("l_arm_u","r_arm_u","l_arm_l","r_arm_l","l_hand","r_hand"):
            points=g["arms"][i]
            if _part.endswith("_u"):limb(points[:2],[.036,.027],tint)
            elif _part.endswith("_l"):limb(points[1:],[.027,.022],tint)
            else:ellipse(*points[-1],.022*limb_scale,.022*limb_scale,tint)
        elif _part=="head":ellipse(.5,.07+head*.52,head*.39*(.82 if view=="side" else 1),head*.52,light)
        elif _part!="torso":raise ValueError("Unknown body part")
        if _part!="torso":return im.resize((w,h),Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS)
    if _part is None:
        for i,points in enumerate(g["legs"]):
            foot=points[-1][0]
            limb(points,[.047,.035,.025],shade if i==0 and view in ("side","three_quarter") else rgb)
            ellipse(foot+(.018 if view=="side" else 0),.925,.041*limb_scale,.023,rgb)
    d.polygon([pt(.5-sh,shoulder),pt(.5+sh,shoulder),pt(.5+waist,pelvis-.085),pt(.5+hip,pelvis),pt(.5+hip*.55,pelvis+.055),pt(.5-hip*.55,pelvis+.055),pt(.5-hip,pelvis),pt(.5-waist,pelvis-.085)],fill=rgb)
    ellipse(.5,shoulder,sh,.043,rgb);ellipse(.5,pelvis,hip,.055,rgb)
    if _part is None:
        for i,points in enumerate(g["arms"]):
            limb(points,[.036,.027,.022],shade if i==0 and view in ("side","three_quarter") else rgb)
    limb([(.5,neck-.015),(.5,shoulder)],[.035,.038],rgb)
    if _part is None:ellipse(.5,.07+head*.52,head*.39*(.82 if view=="side" else 1),head*.52,light)
    return im.resize((w,h),Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS)
