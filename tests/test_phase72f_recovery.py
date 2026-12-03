from _common import *
ui=(ROOT/"ui/index.html").read_text(encoding="utf-8")
for name in ('mg72SaveHub','mg72PersistentProgress','mg72SaveNow','mg72ResumeSaved','mg72SaveStatus'):
    ok(ui.count(f'id="{name}"')==1,"unique "+name)
for token in ('mg72PersistentProgress(d.steps,d.next)','await pf8Recover()','await pf8AutoSave()','Checkpoint save failed:','Recovery saves accepted production work'):
    ok(token in ui,token)
done("test_phase72f_recovery")
