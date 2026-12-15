"""Version-aware manual handoffs. Offline, no service calls."""
import csv, hashlib, io, json, re, subprocess, math
from pathlib import Path
from urllib.parse import urlsplit, unquote
from datetime import date
from .workspace import fixed, media, digest, check

SCHEMAS={
 "artifacts/dialogue.csv":"line,scene,speaker,text,reading,delivery,gap_ms",
 "artifacts/facts.csv":"fact_id,claim,source_url,locator,scope,checked_on,review",
 "artifacts/shots.csv":"shot,chapter,start_line,offset_ms,duration_ms,asset_id,source_in_ms,action,cut_reason,sound,fact_id",
 "artifacts/sources.csv":"asset_id,shot,provider,query,url,backup_url,preview_in,preview_out,match_note,checked_on,file",
 "artifacts/rights.csv":"asset_id,file,origin,license_record,review",
 "artifacts/review.csv":"stage,version,timecode,issue,fix,reviewer,result",
 "artifacts/supply.csv":"need,chapter,priority,seconds,provider,item_id,url,backup_url,origin_group,in_ms,out_ms,species,region,season,behaviour,evidence,review,minutes",
 "artifacts/roles.csv":"speaker,age,relationship,address,voice,appearance,prop,reading_test,reviewer,result",
 "artifacts/diagrams.csv":"shot,fact_id,observation,mechanism,uncertainty,units,return_shot,reviewer,result",
 "artifacts/cost.csv":"date,stage,task,operator,minutes,units,gb,usd,notes",
 "artifacts/packaging.csv":"version,title,thumbnail,query,alternate_meaning,promise,answer_timecode,disclosure,reviewer,result",
 "artifacts/clearance.csv":"asset_id,sha256,project,item_id,variant,scope,credit,reviewer,checked_on,result",
 "publish/metrics.csv":"measured_at,age_hours,views,impressions,ctr,retention_30s,avd_sec,apv,traffic,notes",
}
PROVIDERS={"envato":("envato.com","videohive.net"),"storyblocks":("storyblocks.com",),"artgrid":("artgrid.io","artlist.io")}
def rows(folder,name):
    file=folder/name
    with file.open(encoding="utf-8-sig",newline="") as f:
        rd=csv.DictReader(f)
        check(rd.fieldnames==SCHEMAS[name].split(","),f"Sai cột {name}")
        result=[]
        for i,r in enumerate(rd,2):
            check(None not in r and None not in r.values(),f"{name} dòng {i} sai số cột")
            result.append({k:v.strip() for k,v in r.items()})
        return result

def csvdata(columns,data):
    out=io.StringIO(newline="")
    w=csv.DictWriter(out,fieldnames=columns)
    w.writeheader()
    w.writerows(data)
    return "\ufeff"+out.getvalue()

def version(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:12]

def safeid(x):
    check(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,54}",x) and
          not re.fullmatch(r"CON|AUX|PRN|NUL|COM\d|LPT\d",x,re.I),f"ID lỗi {x!r}")
    return x

def local(folder,name):
    p=(folder/name).resolve()
    check(p.is_relative_to(folder.resolve()),"Đường dẫn ra ngoài tập")
    return p

def voice(folder):
    data=rows(folder,"artifacts/dialogue.csv")
    seen=set()
    result=[]
    for r in data:
        code=safeid(r["line"])
        check(code.lower() not in seen,"Trùng line "+code)
        seen.add(code.lower())
        check(r["speaker"] and r["scene"] and r["text"],"Thiếu speaker/scene/text "+code)
        check(r["gap_ms"].isdigit(),"Sai gap_ms "+code)
        spoken=r["reading"] or r["text"]
        prefix=folder.parent.parent.name+"-"+folder.name if folder.parent.name=="pilots" else folder.name
        token=version([prefix,code,spoken,r["speaker"],r["delivery"]])
        result.append(dict(**r,spoken=spoken,stem=f"{prefix}-{code}-{token}"))
    return result

def valid_url(url,provider=None):
    u=urlsplit(url)
    host=(u.hostname or "").lower()
    opts=PROVIDERS[provider] if provider else sum(PROVIDERS.values(),())
    path=unquote(u.path).lower()
    check(not re.search(r"[\s\\]",url) and not u.fragment and not u.query and u.port is None and
          not re.search(r"/(search|signin|login|download|browse|collections?|categories|stock-video|stock-footage|videos?|footage|catalog|library|pricing|music|stock-photos?|sound-effects|templates|photos?)/?$",path)
          and not re.search(r"/(search|signin|login|download|browse|collections?|categories|catalog)(/|$)",path)
          and not re.search(r"\.(mp4|mov|zip|mxf|webm)$",path)
          and u.scheme=="https" and not u.username and not u.password and
          any(host==d or host.endswith("."+d) for d in opts) and u.path.strip("/") and
          not re.search(r"/(search|signin|login|download)(/|$)",u.path,re.I) and
          not re.search(r"(token|signature|credential|api_key)=",u.query,re.I),
          "Cần URL trang chi tiết stock công khai, đúng nhà cung cấp")

def dated(v):
    check(date.fromisoformat(v)<=date.today(),"Ngày kiểm trong tương lai")

def stock(folder):
    data=rows(folder,"artifacts/sources.csv")
    files=set()
    ids=set()
    shots={a["shot"]:a for a in rows(folder,"artifacts/shots.csv")}
    for r in data:
        code=safeid(r["asset_id"])
        dated(r["checked_on"])
        check(all(q in shots and shots[q]["asset_id"]==code for q in r["shot"].split("|")),"Nguồn sai shot "+code)
        check(len(r["match_note"])>2 and len(r["query"])>1,"Thiếu mô tả "+code)
        if Path(r["file"]).suffix.lower() in (".mp4",".mov",".mxf",".webm"):
            check(0<=float(r["preview_in"])<float(r["preview_out"])<math.inf,"Khoảng preview sai "+code)
        name=r["file"]
        check(code.lower() not in ids and name.lower() not in files,"Trùng asset/file "+code)
        ids.add(code.lower())
        files.add(name.lower())
        check(re.fullmatch(re.escape(code)+r"\.(mp4|mov|mxf|webm|wav|mp3|flac|m4a|jpg|png)",name,re.I),"Tên file cần là asset_id.ext "+code)
        check(all(r[k] for k in ("shot","match_note","checked_on","query")),"Thiếu đối soát "+code)
        provider=r["provider"].lower()
        check(provider in PROVIDERS,"Nhà cung cấp không hợp lệ "+code)
        valid_url(r["url"],provider)
        if r["backup_url"]: valid_url(r["backup_url"])
    return data

def package(folder,kind,table,items):
    base=folder/"handoff"/kind
    out=base/version(items)
    columns=list(items[0])
    content=csvdata(columns,items)
    if (out/table).exists():
        fixed(out/table,content)
    else:
        prev=max(base.glob("*/"+table),key=lambda p:p.stat().st_mtime_ns,default=None)
        known=set()
        if prev:
            with prev.open(encoding="utf-8-sig",newline="") as old:
                known={version(row) for row in csv.DictReader(old)}
        delta=[r for r in items if version(r) not in known]
        fixed(out/"changes.csv",csvdata(columns,delta))
        fixed(out/table,content)
    if kind=="genmax":
        for r in items: fixed(out/(r["stem"]+".txt"),r["spoken"])
    print(len(items),table,out)

def export(folder):
    v,s=voice(folder),stock(folder)
    check(v or s,"Chưa có lời đọc hoặc nguồn đã kiểm")
    if v: package(folder,"genmax","manifest.csv",v)
    if s: package(folder,"stock","download.csv",s)
    print("Trả file",media(folder)/"inbox")

def probe(f):
    info=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(f)],
                        capture_output=True,encoding="utf-8",errors="replace",timeout=60)
    check(not info.returncode,"ffprobe lỗi "+f.name)
    obj=json.loads(info.stdout)
    streams=obj.get("streams",[])
    audio=next((x for x in streams if x.get("codec_type")=="audio"),None)
    video=next((x for x in streams if x.get("codec_type")=="video" and not x.get('disposition',{}).get('attached_pic')),None)
    sec=float(obj.get("format",{}).get("duration",0))
    return audio,video,sec

def audit(folder,cfg):
    v,s=voice(folder),stock(folder)
    root=media(folder)
    missing=[]
    if not v: missing.append("Chưa có thoại")
    if cfg["stock"] and not s: missing.append("Chưa có nguồn stock")
    clock=0
    timeline=[]
    for r in v:
        opts=[f for f in (root/"inbox/genmax").glob(r["stem"]+".*") if f.suffix.lower() in (".wav",".mp3",".m4a",".flac")]
        if len(opts)!=1:
            missing.append(f'{r["line"]} cần 1 file âm thanh, có {len(opts)}')
            continue
        local(root/"inbox/genmax",opts[0].name)
        a,vid,t=probe(opts[0])
        if not a or vid or not (math.isfinite(t) and t>0):
            missing.append("Audio lỗi "+opts[0].name)
            continue
        stop=clock+round(1000*t)
        timeline.append(dict(line=r["line"],start_ms=clock,end_ms=stop,text=r["text"],file=opts[0].name,
                             sha256=digest(opts[0]),gap_ms=int(r["gap_ms"]),next_ms=stop+int(r["gap_ms"])))
        clock=stop+int(r["gap_ms"])
    if v and len(timeline)==len(v):
        path=folder/"artifacts"/("speech-"+version(timeline)+".csv")
        fixed(path,csvdata(timeline[0].keys(),timeline))
        print("VO + gaps",clock/1000,"s",path.name)
    rights=rows(folder,"artifacts/rights.csv")
    shots=rows(folder,"artifacts/shots.csv")
    ids={r["line"] for r in v}
    facts={r["fact_id"] for r in rows(folder,"artifacts/facts.csv") if r["review"]=="OK"}
    declared={r["asset_id"] for r in rights}
    for shot in shots:
        if shot["start_line"] not in ids or shot["asset_id"] not in declared or (shot["fact_id"] and shot["fact_id"] not in facts):
            missing.append("Shot thiếu line, quyền hoặc fact "+shot["shot"])
    if cfg["stock"]:
        check(any(Path(r["file"]).suffix.lower() in (".mp4",".mov",".mxf",".webm") for r in s),
              "Thiếu footage thật")
    for r in s:
        p=local(root/"inbox/stock",r["file"])
        if not p.is_file():
            missing.append("Thiếu "+p.name)
            continue
        a,vid,t=probe(p)
        if p.suffix.lower() in (".mp4",".mov",".mxf",".webm"):
            if not vid or not math.isfinite(t) or t+0.001<float(r["preview_out"]) or vid["width"]<cfg["size"][0] or vid["height"]<cfg["size"][1]:
                missing.append("Thiếu độ phân giải/thời lượng "+p.name)
        elif p.suffix.lower() in (".jpg",".png"):
            if not vid: missing.append("Ảnh lỗi "+p.name)
        elif not a or t<=0: missing.append("Âm thanh lỗi "+p.name)
        if not any(k["asset_id"]==r["asset_id"] and k["file"]==p.name and k["origin"]==r["url"] and
                   k["review"]=="OK" and k["license_record"] and local(root/"inbox/licenses",k["license_record"]).is_file() and local(root/"inbox/licenses",k["license_record"]).stat().st_size>0
                   for k in rights):
            missing.append("Thiếu hồ sơ quyền đã duyệt "+p.name)
    check(not missing,"\n".join(missing))
    print("Đã nhận đủ file theo danh sách. Còn kiểm tra nội dung, đồng bộ và quyền sử dụng.")


    return timeline

def master(folder,cfg):
    from .quality import measure
    report=measure(media(folder)/"renders/final.mp4",cfg,probe)
    fixed(folder/"artifacts"/("qa-"+report["sha256"]+".json"),json.dumps(report,indent=2))
    print(json.dumps(report,ensure_ascii=False))
    return report
