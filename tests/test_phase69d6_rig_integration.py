from _common import *
from engine import softmesh as S, custom_skeleton as C, rig_quality as Q
p=C.preset("chain")
p["bones"][1]["angle"]=90
mat,seg=C.transforms(p,(100,100))
a,b=p["bones"][0]["id"],p["bones"][1]["id"]
pivot=seg[b][0]
xy=np.array([[pivot+[0,10],pivot+[0,20]],[pivot+[10,10],pivot+[10,20]]],dtype=float)
weight=np.full((2,2),.5)
out=S.pair_vertices(xy,weight,mat[a],mat[b],pivot)
ok(np.allclose(np.linalg.norm(out-pivot,axis=-1),np.linalg.norm(xy-pivot,axis=-1)),"connected garment preserves radius")
legacy=S.pair_vertices(xy,weight,mat[a],mat[b])
ok(not np.allclose(out,legacy),"legacy path unchanged")
ok(np.allclose(S.pair_vertices(xy,weight,mat[a],mat[b],pivot+[10,10]),legacy),"nonshared pivot rejected")
ok(S.mesh_quality(xy,xy)["inverted"]==0,"rest mesh valid")
ok(S.mesh_quality(xy,xy[...,::-1])["inverted"]==2,"inversion reported")
p["bones"][1]["angle"]=150
p["skin"]={"mode":"weighted","automatic":"anatomy","resolution":16,"blend":.12,"strokes":[]}
r=Q.inspect(p,(100,100))
ok(r["binding"]=="weighted" and r["mesh"]["triangles"]>0,"weighted diagnostic report")
ok(any("extreme_rotation" in j["flags"] for j in r["joints"]),"extreme joint flagged")
done("test_phase69d6_rig_integration")
