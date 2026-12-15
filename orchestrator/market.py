"""Age buckets in public videos, not estimates of D7 or revenue."""
from .youtube import ROOT, sample
import datetime as dt
import json, argparse,statistics
from collections import defaultdict
from .handoff import csvdata
from .workspace import fixed
HANDLES="WildMeridianDocs RealWild FreeDocumentaryNature BBCEarth LoveNature WildTestament1 NaturesTether gaiadocsEN WildDocs88 hostileplanet4k WildlifeSurvival-x2o".split()

def report(refresh=False):
    if refresh:
        for handle in HANDLES:
            try: sample(handle,50)
            except (OSError,ValueError,KeyError) as e:
                print("Skipped",handle,type(e).__name__)
    now=dt.datetime.now(dt.timezone.utc)
    for table in (ROOT/"research/youtube").glob("cohort-*/*.csv"):
        if (now.date()-dt.datetime.strptime(table.parent.name,"cohort-%Y%m%d").date()).days>=28:
            print("Cần rà lại hạn lưu",table)
    latest={}
    for f in sorted((ROOT/"research/youtube").glob("*/*.json")):
        data=json.loads(f.read_text(encoding="utf-8"))
        handle=data["handle"].lstrip("@")
        age=(now-dt.datetime.fromisoformat(data["retrieved"])).days
        if age>=28:
            print("Cần rà lại hạn lưu",f.name)
            continue
        if handle.lower() in {s.lower() for s in HANDLES}: latest[handle.lower()]=data
    buckets=defaultdict(list)
    output=[]
    for ch in latest.values():
        for v in ch["videos"]:
            if v["seconds"]<600: continue
            age=int((dt.datetime.fromisoformat(ch["retrieved"])-dt.datetime.fromisoformat(v["published"])).total_seconds()/86400)
            if age<0: continue
            bucket=next(label for limit,label in [(7,"0-6"),(30,"7-29"),(90,"30-89"),(365,"90-364"),(float("inf"),"365+")] if age<limit)
            group="90-120" if 5400<=v["seconds"]<=7200 else ("10-<90" if v["seconds"]<5400 else ">120")
            row=dict(channel=ch["handle"],age_days=age,age_window=bucket,minutes_band=group,observed=ch["retrieved"],**v)
            output.append(row)
            buckets[bucket,group].append(row)
    if not output: raise ValueError("Không có dữ liệu phù hợp còn mới")
    dest=ROOT/"research/youtube"/("cohort-"+now.strftime("%Y%m%d"))
    out=csvdata(output[0].keys(),output)
    import hashlib
    file=dest/(hashlib.sha256(out.encode()).hexdigest()[:12]+".csv")
    fixed(file,out)
    print(file,len(latest),"channels",len(output),"videos")
    for key,items in sorted(buckets.items()):
        views=[v["views"] for v in items if v["views"] is not None]
        print(*key,len(items),len({v["channel"] for v in items}),len(views),statistics.median(views) if views else "N/A")
    print("90-120",sum(v["minutes_band"]=="90-120" for v in output),sorted({v["channel"] for v in output if v["minutes_band"]=="90-120"}))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--refresh",action="store_true")
    report(parser.parse_args().refresh)
