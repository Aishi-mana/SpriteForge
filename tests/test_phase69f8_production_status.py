from _common import *
from engine import modular_production as P
ok(P.production_status("Hero",[],{},False,False)["next"]=="identity","identity gate")
ok(P.production_status("Hero",[],{},True,False)["next"]=="base","base review gate")
ok(P.production_status("Hero",[],{},True,True)["next"]=="base","invalid recipe cannot progress")
done("test_phase69f8_production_status")
