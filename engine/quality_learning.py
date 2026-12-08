"""Persistent, bounded, advisory quality feedback across app sessions."""
import json, os, threading, time
from pathlib import Path
OUTCOMES={"accepted","rejected","needs_work"}
ISSUES={"empty","no_clear_background","edge_contact","tiny_subject","detached_regions","stray_pixels","soft_alpha","reference_color_shift"}
MAX_EVENTS=1000
class QualityLearningError(ValueError): pass
class QualityLearning:
 def __init__(self,root):
  self.path=Path(root)/"quality-learning.json";self.lock=threading.RLock();self.events=[];self._load()
 def _load(self):
  with self.lock:
   try:
    d=json.loads(self.path.read_text(encoding="utf-8"))
    if isinstance(d,dict) and d.get("schema")==1 and isinstance(d.get("events"),list):
     self.events=[x for x in d["events"] if isinstance(x,dict) and isinstance(x.get("job_id"),str) and x.get("outcome") in OUTCOMES][-MAX_EVENTS:]
   except (OSError,ValueError,TypeError):self.events=[]
 def _write(self,events):
  self.path.parent.mkdir(parents=True,exist_ok=True);tmp=self.path.with_suffix(".json.tmp")
  with tmp.open("w",encoding="utf-8") as f:
   json.dump({"schema":1,"events":events[-MAX_EVENTS:]},f,ensure_ascii=False,separators=(",",":"));f.flush();os.fsync(f.fileno())
  tmp.replace(self.path)
 def record(self,job_id,kind,outcome,score=None,issues=None,note=""):
  if not isinstance(job_id,str) or not job_id or len(job_id)>80:raise QualityLearningError("Invalid job id")
  if kind not in ("generate","reference"):raise QualityLearningError("Invalid job kind")
  if outcome not in OUTCOMES:raise QualityLearningError("Outcome must be accepted, rejected or needs_work")
  if score is not None and (isinstance(score,bool) or not isinstance(score,(int,float)) or not 0<=score<=100):raise QualityLearningError("Quality score must be between 0 and 100")
  if issues is None:issues=[]
  if not isinstance(issues,list) or len(issues)>16 or any(x not in ISSUES for x in issues):raise QualityLearningError("Unknown or excessive quality issue codes")
  if not isinstance(note,str):raise QualityLearningError("Feedback note must be text")
  e={"job_id":job_id,"kind":kind,"outcome":outcome,"score":round(float(score),2) if score is not None else None,"issues":sorted(set(issues)),"note":note.strip()[:500],"created":time.time()}
  with self.lock:
   rows=(self.events+[e])[-MAX_EVENTS:];self._write(rows);self.events=rows
  return dict(e)
 def history(self,kind=None,limit=100):
  with self.lock:rows=list(self.events)
  if kind:rows=[x for x in rows if x["kind"]==kind]
  return {"total":len(rows),"events":rows[-max(1,min(int(limit),250)):][::-1]}
 def summary(self,kind=None):
  with self.lock:rows=[dict(x) for x in self.events if not kind or x["kind"]==kind]
  groups={}
  for e in rows:
   for code in e["issues"]:
    g=groups.setdefault(code,{"issue":code,"samples":0,"accepted":0,"rejected":0,"needs_work":0,"scores":[]})
    g["samples"]+=1;g[e["outcome"]]+=1
    if e["score"] is not None:g["scores"].append(e["score"])
  trends=[]
  for g in groups.values():
   scores=g.pop("scores");g["mean_score"]=round(sum(scores)/len(scores),1) if scores else None
   g["acceptance_rate"]=round(g["accepted"]/g["samples"],3);g["evidence"]="low" if g["samples"]<3 else "developing" if g["samples"]<8 else "established";trends.append(g)
  trends.sort(key=lambda x:(-x["samples"],x["issue"]))
  return {"samples":len(rows),"trends":trends,"limitations":"Learns only from explicit feedback. Small samples are marked low evidence; trends are advisory and never alter scores, approve assets or change generation settings."}
 def compare(self,job_id,source_id):
  with self.lock:rows=[dict(x) for x in self.events if x["job_id"] in (job_id,source_id)]
  def latest(j):return max((x for x in rows if x["job_id"]==j),key=lambda x:x["created"],default=None)
  before,after=latest(source_id),latest(job_id);delta=round(after["score"]-before["score"],2) if before and after and before["score"] is not None and after["score"] is not None else None
  return {"job_id":job_id,"source_id":source_id,"before":before,"after":after,"score_delta":delta,"improved":delta>0 if delta is not None else None,"limitations":"Comparison requires explicit score feedback for both jobs; no candidate is automatically selected or approved."}
