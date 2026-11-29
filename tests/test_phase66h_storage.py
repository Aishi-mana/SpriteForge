from _common import *
from engine import projects as P, asset_library as L, diag
from unittest.mock import patch
root=tmpdir()
a=data_url(Image.new("RGBA",(8,8),(20,30,40,255)))
b=data_url(Image.new("RGBA",(8,8),(80,70,60,255)))
P.save(root,"hero",{"images":{"ref":a},"settings":{"step":1}})
sid=P.add_sprite(root,"hero",a)
with patch.object(P,"_save_tileset",side_effect=OSError("disk full")):
    try:P.save(root,"hero",{"images":{"ref":b},"settings":{"step":2}});ok(False,"failed save")
    except OSError:ok(True,"staged write failure propagated")
ok(P.load(root,"hero")["settings"]=={"step":1} and from_url(P.load(root,"hero")["images"]["ref"]).getpixel((0,0))==(20,30,40,255),"original settings and image intact")
P.save(root,"hero",{"images":{"ref":b},"settings":{"step":2}})
ok(P.list_sprites(root,"hero")[0]["id"]==sid,"saved sprites retained")
ok(P.recovery_status(root,"hero")["available"],"previous complete project available")
# Failure after moving the live directory rolls back the old folder.
rename=Path.rename
def reject_publish(self,target):
    if self.name=="project" and Path(target).name=="hero":raise OSError("publication failed")
    return rename(self,target)
with patch.object(Path,"rename",reject_publish):
    try:P.save(root,"hero",{"images":{"ref":a},"settings":{"step":3}});ok(False,"publish failure")
    except OSError:ok(True,"publish failure propagated")
ok(P.load(root,"hero")["settings"]=={"step":2},"failed rename restores live folder")
P.recover_previous(root,"hero","hero recovered")
ok(P.load(root,"hero recovered")["settings"]=={"step":1} and P.load(root,"hero")["settings"]=={"step":2},"recovery as independent copy")
try:P.recover_previous(root,"hero","hero");ok(False,"overwrite")
except P.ProjectError:ok(True,"recovery cannot overwrite")
entry=L.save(root,{"kind":"image","name":"sprite","image":a})
ok(L.integrity(root)["verified"]==1,"new asset checksum verified")
target=L._entry(root,entry["id"])/"payload.json"
target.write_bytes(target.read_bytes()+b" ")
ok(len(L.integrity(root)["issues"])==1,"modified valid JSON detected by checksum")
ok(target.exists(),"integrity check does not delete files")
with patch.object(diag,"_HDR_LIMIT",2):
    diag._HDR.clear()
    for i in range(4):
        file=root/("header"+str(i)+".safetensors");file.write_bytes(b"bad")
        diag.inspect_file(file)
    ok(len(diag._HDR)==2,"model header cache bounded")
diag._HDR.clear()
done("test_phase66h_storage")
