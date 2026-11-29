"""Multi-clip runtime package using the existing synchronized sheet exporter."""
import json
import shutil
import tempfile
from pathlib import Path
from . import modular, layer_export, rig

def export(recipe, clips, motion, root, name="character"):
    clean,_=modular.validate(recipe)
    if not isinstance(clips,list) or not 1<=len(clips)<=8 or any(not isinstance(c,str) or c not in rig.CLIPS for c in clips) or len(set(clips))!=len(clips):
        raise ValueError("Select 1–8 distinct standard rig clips")
    if not isinstance(motion,dict):raise ValueError("Invalid motion settings")
    count=modular.integer(motion.get("count",8),1,32,"frame count")
    fps=modular.integer(motion.get("fps",10),1,60,"FPS")
    columns=modular.integer(motion.get("columns",8),1,32,"columns")
    pad=modular.integer(motion.get("pad",0),0,200,"padding")
    if not pad:
        pad=max(1,max(round(rig.CLIP_PAD.get(c,.25)*max(clean["width"],clean["height"])) for c in clips))
    if pad>200:raise ValueError("Automatic shared padding exceeds 200; choose explicit padding or smaller canvas")
    if count*len(clips)>128:raise ValueError("Package exceeds 128 total frames")
    # Limit total sheet work across clips before allocating.
    import math
    cells=min(count,columns)*math.ceil(count/min(count,columns))
    if (clean["width"]+2*pad)*(clean["height"]+2*pad)*cells*(len(clean["layers"])+1)*len(clips)>96_000_000:
        raise ValueError("Package exceeds sheet budget; reduce layers, canvas, clips or frames")
    parent=Path(root)/"exports";parent.mkdir(parents=True,exist_ok=True)
    dest=Path(tempfile.mkdtemp(prefix="modular_game_",dir=parent))
    try:
        entries=[]
        with tempfile.TemporaryDirectory() as scratch:
            for clip in clips:
                result=layer_export.export(clean,clip,count,fps,motion.get("facing","right"),motion.get("near","r"),
                    motion.get("weapon","r"),motion.get("amp",1.),pad,motion.get("softness",0),name,scratch,columns,True,False)
                source=Path(result["dir"])
                target=dest/"clips"/clip;target.parent.mkdir(exist_ok=True)
                shutil.move(str(source),str(target))
                if not (dest/"runtime").exists():shutil.copytree(target/"runtime",dest/"runtime")
                shutil.rmtree(target/"runtime")
                m=json.loads((target/"manifest.json").read_text(encoding="utf-8"))
                entries.append({"name":clip,"manifest":f"clips/{clip}/manifest.json","fps":m["fps"],"loop":m["loop"],"frame_count":m["frame_count"],"pivot_px":m["pivot_px"]})
        package={"version":1,"format":"spriteforge_modular_game","character_id":layer_export.character_id(clean),"clips":entries,"default_clip":clips[0],"padding":pad}
        (dest/"package.json").write_text(json.dumps(package,indent=2),encoding="utf-8")
        (dest/"README.txt").write_text("Copy this folder to your game. See runtime/README.md. Load package.json then play a named clip. All clips include hidden equipment alternatives. Baked sprites, not a live skeleton.\n",encoding="utf-8")
        return {"dir":str(dest),"clips":len(clips),"frames":count*len(clips),"padding":pad}
    except Exception:
        shutil.rmtree(dest,ignore_errors=True)
        raise
