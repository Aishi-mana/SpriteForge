"""Heuristic diagnostics, not a learned visual quality score."""
import numpy as np
from scipy import ndimage as ndi

def inspect(frames,meta,loop):
    issues=[];areas=[];components=[];previous=None;first=None;changes=[]
    for i,im in enumerate(frames):
        a=np.asarray(im)[...,3]>=128
        count=int(a.sum());areas.append(count)
        labels,n=ndi.label(a)
        sizes=np.bincount(labels.ravel())[1:]
        components.append(int(np.count_nonzero(sizes>=max(4,count*.005))))
        if not count:issues.append({"frame":i,"kind":"empty"})
        elif a[0].any() or a[-1].any() or a[:,0].any() or a[:,-1].any():issues.append({"frame":i,"kind":"canvas_edge"})
        if first is None:first=a
        if previous is not None:
            change=float(np.count_nonzero(a^previous)/max(1,np.count_nonzero(a|previous)))
            changes.append(change)
            if change>.65:issues.append({"frame":i,"kind":"large_silhouette_change","value":round(change,3)})
        previous=a
    if loop and len(frames)>1:
        wrap=float(np.count_nonzero(first^previous)/max(1,np.count_nonzero(first|previous)))
        if wrap>.65:issues.append({"frame":0,"kind":"loop_silhouette_jump","value":round(wrap,3)})
    else:wrap=None
    baseline=components[0] if components else 0
    for i,c in enumerate(components):
        if c>baseline+2:issues.append({"frame":i,"kind":"extra_components","value":c})
    return {"frames":len(frames),"issues":issues,"area_range":[min(areas,default=0),max(areas,default=0)],"max_components":max(components,default=0),"peak_silhouette_change":round(max(changes,default=0),3),"loop_change":None if wrap is None else round(wrap,3),"method":"alpha coverage heuristics; intentional motion and detached gear may trigger warnings"}
