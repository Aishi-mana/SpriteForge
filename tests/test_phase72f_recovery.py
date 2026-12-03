from pathlib import Path

UI = (Path(__file__).resolve().parents[1] / 'ui' / 'index.html').read_text(encoding='utf-8')


def test_recovery_hub_wiring():
    for name in ('mg72SaveHub', 'mg72PersistentProgress', 'mg72SaveNow', 'mg72ResumeSaved', 'mg72SaveStatus'):
        assert UI.count(f'id="{name}"') == 1
    assert 'mg72PersistentProgress(d.steps,d.next)' in UI
    assert 'await pf8Recover()' in UI
    assert 'await pf8AutoSave()' in UI
    assert 'Checkpoint save failed:' in UI
    assert 'Recovery saves accepted production work' in UI
