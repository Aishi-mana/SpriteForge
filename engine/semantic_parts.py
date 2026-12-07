"""Offline semantic segmentation using a locally installed Transformers checkpoint."""
from pathlib import Path
import numpy as np
from PIL import Image
from . import artwork_parts as P, modular_rig

FOLDER="semantic_segmentation"
# Explicit aliases only; unknown model classes retain geometric assignment.
ALIASES={"face":"head","head":"head","hair":"hair","upper clothes":"clothing","upper-clothes":"clothing","shirt":"clothing","dress":"clothing","pants":"clothing","skirt":"clothing","coat":"clothing","hat":"accessory","bag":"accessory","scarf":"accessory","torso":"torso"}

def readiness(root):
    path=Path(root)/FOLDER if root else None
    models=[]
    incomplete=[]
    if path and path.is_dir():
        models=sorted(p.name for p in path.iterdir() if p.is_dir() and (p/"config.json").is_file() and (p/"preprocessor_config.json").is_file() and (p/"model.safetensors").is_file())
        for entry in sorted(path.iterdir()):
            if entry.is_dir() and entry.name not in models:
                incomplete.append({"name":entry.name,"missing":[n for n in ("config.json","preprocessor_config.json","model.safetensors") if not (entry/n).is_file()]})
    return {"models":models,"folder":str(path) if path else FOLDER,"incomplete":incomplete}

def map_predictions(ids,scores,names):
    ids=np.asarray(ids);scores=np.asarray(scores)
    if ids.ndim!=2 or ids.shape!=scores.shape or not np.isfinite(scores).all():raise ValueError("Invalid model predictions")
    out=np.zeros(ids.shape,np.uint8);conf=np.zeros(ids.shape,np.uint8)
    for k,name in names.items():
        name=str(name).lower().strip()
        part=name if name in P.PARTS else ALIASES.get(name)
        if part is None:continue
        sel=ids==int(k);out[sel]=P.PARTS.index(part)
        conf[sel]=np.rint(np.clip(scores[sel],0,1)*255).astype(np.uint8)
    return out,conf

def predict_images(images,root,model,device="cpu"):
    if not isinstance(model,str) or model not in readiness(root)["models"]:raise ValueError("Install a local semantic segmentation checkpoint and select it")
    if device not in ("cpu","cuda"):raise ValueError("Choose CPU or CUDA")
    from . import generate as gen
    if not gen._lock.acquire(blocking=False):raise RuntimeError("Generation busy; retry after current job")
    try:
        import torch
        from transformers import AutoImageProcessor,AutoModelForSemanticSegmentation
        if device=="cuda" and not torch.cuda.is_available():raise ValueError("CUDA unavailable; choose CPU")
        path=str(Path(root)/FOLDER/model)
        processor=AutoImageProcessor.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        net=AutoModelForSemanticSegmentation.from_pretrained(path,local_files_only=True,trust_remote_code=False,use_safetensors=True).to(device).eval()
        results=[]
        for body in images:
            rgb=Image.new("RGB",body.size,(127,127,127));rgb.paste(body.convert("RGB"),mask=body.getchannel("A"))
            inputs=processor(images=rgb,return_tensors="pt")
            with torch.inference_mode():
                logits=net(**{k:v.to(device) for k,v in inputs.items()}).logits
                logits=torch.nn.functional.interpolate(logits,size=(body.height,body.width),mode="bilinear",align_corners=False)
                scores,ids=logits.softmax(dim=1).max(dim=1)
            results.append((ids[0].cpu().numpy(),scores[0].cpu().numpy(),dict(net.config.id2label)))
        return results
    finally:
        gen._lock.release()

def infer(recipe,root,model,device="cpu",face=False,quality=False):
    _,body,key,_,_,_=modular_rig.prepare(recipe)
    ids,scores,names=predict_images([body],root,model,device)[0]
    if quality:
        from . import anatomy_quality
        return anatomy_quality.inspect(body,ids,scores,names,model)
    if face:
        from . import face_generation
        parts=face_generation.cutouts(body,ids,scores,names)
        if not parts:raise ValueError("No facial features detected; install a face-parsing checkpoint")
        return {"body_key":key,"parts":parts,"model":model}
    labels,confidence=map_predictions(ids,scores,names)
    confidence[np.asarray(body)[...,3]==0]=0
    if not confidence.any():raise ValueError("Model returned no recognized character classes; choose a human-parsing model")
    return {"body_key":key,"detected":{"model":model,"palette":list(P.PARTS),"mask":P.encode_semantic_mask(labels,confidence)}}

