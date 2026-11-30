from _common import *
from engine import custom_skeleton as C, custom_skin as S
p=C.preset("humanoid")
p["skin"]={"mode":"weighted","automatic":"anatomy","blend":.12,"resolution":32,"strokes":[]}
p=C.validate(p)
_,segments=C.transforms(p,(96,96))
uv,weights,ids=S.build_weights(p,(96,96),segments)
ok(np.isfinite(weights).all() and np.allclose(weights.sum(axis=-1),1),"finite normalized weights")
# Independently compute nearest owners; all automatic influence must be connected.
ds=[]
for k in ids:
    a,b=segments[k];v=b-a
    t=np.clip(((uv-a)@v)/max(float(v@v),1e-9),0,1)
    ds.append(np.linalg.norm(uv-a-t[...,None]*v,axis=-1))
owners=np.argmin(np.stack(ds,axis=-1),axis=-1)
parents={b["id"]:b["parent"] for b in p["bones"]}
for i,k in enumerate(ids):
    allowed={k,parents[k]}|{n for n,parent in parents.items() if parent==k}
    for j,n in enumerate(ids):
        if n not in allowed:ok(not np.any(weights[...,j][owners==i]),"unrelated branch excluded")
p["skin"]["strokes"]=[{"bone":ids[-1],"x":.5,"y":.5,"radius":.2,"value":.8,"strength":1}]
p=C.validate(p)
_,manual,_=S.build_weights(p,(96,96),segments)
ok(np.allclose(manual.sum(axis=-1),1),"manual weights remain normalized")
ok(not np.allclose(weights,manual),"manual overrides remain effective")
done("test_phase69d2_anatomy_weights")
