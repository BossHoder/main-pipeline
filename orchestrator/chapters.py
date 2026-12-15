"""Read public chapter markers only. Never infer edit points from a chapter list."""
import csv
import datetime as dt
from pathlib import Path
import re
from statistics import median
from .youtube import ROOT, call, duration

BASE=ROOT/"research"/"styles"

def markers(description, length):
    stamps=[]
    for line in description.splitlines():
        m=re.match(r"^\s*[-•▶]?\s*\[?((?:\d{1,2}:)?\d{1,3}:\d{2})\]?(?:\s|[-–—])", line)
        if not m: continue
        fields=list(map(int,m[1].split(":")))
        if any(f>=60 for f in fields[1:]): continue
        sec=sum(x*60**i for i,x in enumerate(reversed(fields)))
        if not 0<=sec<length: continue
        if not stamps and sec: continue
        if stamps and sec<=stamps[-1]: return []
        stamps.append(sec)
    return stamps if len(stamps)>=3 else []

def refresh():
    with (BASE/"references.csv").open(encoding="utf-8-sig") as f:
        refs=list(csv.DictReader(f))
    data={}
    for j in range(0,len(refs),50):
        batch=refs[j:j+50]
        ids=",".join(r["video_id"] for r in batch)
        data.update({v["id"]:v for v in call("videos",part="snippet,contentDetails",id=ids)})
    out=[]
    for r in refs:
        v=data.get(r["video_id"])
        length=duration(v["contentDetails"]["duration"]) if v else 0
        marks=markers(v["snippet"]["description"],length) if v else []
        inner=[b-a for a,b in zip(marks[1:],marks[2:])]
        out.append(dict(source=r["source"],handle=r["handle"],url="https://www.youtube.com/watch?v="+r["video_id"],
                        duration_s=length or "",markers=len(marks) if v else "",first_change_s=marks[1] if marks else "",
                        median_inner_s=median(inner) if inner else "",starts_s="|".join(map(str,marks)),
                        sampled_at=r["sampled_at"],checked_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")))
    path=BASE/"chapters.csv"
    tmp=path.with_suffix(".tmp")
    with tmp.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=out[0])
        w.writeheader()
        w.writerows(out)
    tmp.replace(path)
    print(len(data),"videos,",sum(bool(r["markers"]) for r in out),"with chapter lists")
if __name__=="__main__": refresh()
