from _common import *
from engine import backend_timing as T, wan_video as W
from unittest.mock import patch

with patch.object(T.time,"monotonic",side_effect=[0,1,3,4]):
    with T.measure("image") as t:
        t.cache_hit=True
        t.mark("load")
        t.mark("sample")
s=T.snapshot()["image"]
ok(s["seconds"]==4 and s["stages"]=={"load":1,"sample":2} and s["success"] and s["cache_hit"],"monotonic stage timings")
s["stages"]["load"]=99
ok(T.snapshot()["image"]["stages"]["load"]==1,"timing snapshot independent")
try:
    with T.measure("qwen"):
        raise RuntimeError("test")
except RuntimeError:pass
ok(not T.snapshot()["qwen"]["success"],"failed runs not labelled successful")
graph={"a":{"class_type":"A"},"b":{"class_type":"B"},"c":{"class_type":"A"}}
with patch.object(W,"http",side_effect=[{"A":{}},{"B":{}}]) as get:
    W.validate_nodes(123,graph)
    ok([c.args[1] for c in get.call_args_list]==["/object_info/A","/object_info/B"],"only unique required nodes inspected")
with patch.object(W,"http",side_effect=[RuntimeError("old server"),{"A":{},"B":{}}]) as get:
    W.validate_nodes(123,graph)
    ok(get.call_args_list[-1].args[1]=="/object_info","fallback for older server")
with patch.object(W,"http",side_effect=[{},{"A":{}}]):
    try:W.validate_nodes(123,graph);ok(False,"missing node")
    except RuntimeError as e:ok("B" in str(e),"missing required node remains explicit")
done("test_backend_timing")
