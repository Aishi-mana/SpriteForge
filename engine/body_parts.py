"""Registered template-only body separation; no semantic segmentation or AI inference."""
import io
import json
import zipfile
from PIL import Image, ImageChops
from . import body_base, modular

# Back-to-front order matches the template painter at the limb-group level.
PARTS=("l_leg_u","l_leg_l","l_foot","r_leg_u","r_leg_l","r_foot","torso",
       "l_arm_u","l_arm_l","l_hand","r_arm_u","r_arm_l","r_hand","head")
JOINTS={"head":"neck","torso":"pelvis",
        **{s+"_"+part:s+"_"+joint for s in ("l","r") for part,joint in
           (("arm_u","shoulder"),("arm_l","elbow"),("hand","wrist"),
            ("leg_u","hip"),("leg_l","knee"),("foot","ankle"))}}

def separate(preset, image):
    p=body_base.validate_saved(preset)
    if p is None:raise ValueError("Generate a body template first")
    original=modular.decode(image)
    expected=body_base.render(**p)
    if original.size!=expected.size or original.tobytes()!=expected.tobytes():
        raise ValueError("Only the unchanged procedural template can be separated automatically; edited/imported artwork needs manual segmentation")
    guide=body_base.describe(p)
    alpha=original.getchannel("A")
    remaining=alpha.copy()
    parts={}
    for name in reversed(PARTS):
        reconstructed=body_base.render(**p,_part=name)
        coverage=reconstructed.getchannel("A").point(lambda a:255 if a else 0)
        assigned=ImageChops.multiply(remaining,coverage)
        remaining=ImageChops.subtract(remaining,assigned)
        visible=original.copy();visible.putalpha(assigned)
        hidden=ImageChops.subtract(coverage,assigned.point(lambda a:255 if a else 0))
        parts[name]={"visible":visible,"reconstructed":reconstructed,"hidden":hidden}
    # Preserve even rounding/resampling edge pixels that no isolated shape claims.
    torso=parts["torso"]["visible"]
    torso.putalpha(ImageChops.add(torso.getchannel("A"),remaining))
    rows=[]
    for name in PARTS:
        entry=parts[name]
        visible=entry["visible"].getchannel("A")
        hidden=entry["reconstructed"].getchannel("A").point(lambda a:255 if a else 0)
        entry["hidden"]=ImageChops.subtract(hidden,visible.point(lambda a:255 if a else 0))
        rows.append(dict(id=name,pivot=guide["joints"][JOINTS[name]],
                         visible_pixels=sum(visible.histogram()[1:]),
                         inferred_pixels=entry["hidden"].histogram()[255]))
    return original,parts,{"version":1,"source":"procedural_template","size":guide["size"],
                           "pivot":guide["pivot"],"joints":guide["joints"],"preset":p,
                           "parts":rows,"side_convention":"template canvas left/right",
                           "reconstruction":"independent procedural geometry; review overlaps; not AI inpainting"}

def preview(preset,image,part):
    if part not in PARTS:raise ValueError("Unknown body part")
    _,parts,manifest=separate(preset,image)
    item=parts[part]
    return {"manifest":manifest,**{k:modular.png_uri(v) for k,v in item.items()}}

def bundle(preset,image):
    original,parts,manifest=separate(preset,image)
    buf=io.BytesIO()
    def png(z,path,im):
        b=io.BytesIO();im.save(b,"PNG");z.writestr(path,b.getvalue())
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        png(z,"original.png",original)
        for row in manifest["parts"]:
            name=row["id"]
            for kind,im in parts[name].items():
                path=f"{kind}/{name}.png"
                png(z,path,im);row[kind]=path
        z.writestr("manifest.json",json.dumps(manifest,indent=2))
    return buf.getvalue()
