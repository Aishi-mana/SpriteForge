from _common import *
from engine import custom_skeleton as C, custom_skin as S
p=C.preset("chain")
p["skin"]={"mode":"weighted","automatic":"anatomy","blend":.12,"resolution":32,"strokes":[]}
p=C.validate(p)
ids=[b["id"] for b in p["bones"]]
for angle in (-180,-120,-90,0,90,120,180):
    p["bones"][1]["angle"]=angle
    mat,seg=C.transforms(p,(100,100))
    pivot=seg[ids[1]][0]
    uv=np.array([[pivot+[0,10],pivot,pivot+[0,10],pivot+[0,10]]],dtype=float)
    weights=np.zeros((1,4,len(ids)))
    weights[0,0:2,0:2]=.5
    weights[0,2,0]=1
    weights[0,3,1]=1
    dst=S.deform_vertices(p,uv,weights,ids,mat,seg)
    ok(np.isfinite(dst).all(),"finite extreme bends")
    ok(np.isclose(np.linalg.norm(dst[0,0]-pivot),10),"equal weights preserve joint radius")
    ok(np.allclose(dst[0,1],pivot),"shared pivot fixed")
    for j,k in ((2,ids[0]),(3,ids[1])):
        ok(np.allclose(dst[0,j],(mat[k]@np.r_[uv[0,j],1])[:2]),"single influence unchanged")
    p["skin"]["automatic"]="distance"
    legacy=S.deform_vertices(p,uv,weights,ids,mat,seg)
    expected=sum((uv@mat[k][:2,:2].T+mat[k][:2,2])*weights[...,i,None] for i,k in enumerate(ids))
    ok(np.allclose(legacy,expected),"legacy linear blend unchanged")
    p["skin"]["automatic"]="anatomy"
done("test_phase69d3_joint_deformation")
