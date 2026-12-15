"""Measured file QA and independent human review linked by SHA-256."""
import math, re, subprocess
from fractions import Fraction
from .workspace import check,digest,read
from .handoff import rows,local

def measure(f,cfg,probe):
    check(f.is_file() and f.stat().st_size>0,"Thiếu master thật")
    before=f.stat()
    audio,video,sec=probe(f)
    fps=Fraction(cfg["fps"])
    tolerance=1/float(fps)
    lo,hi=cfg["seconds"]
    check(audio and video and [video["width"],video["height"]]==cfg["size"],"Thiếu hình/tiếng hoặc sai kích thước")
    starts=[float(s["start_time"]) for s in (audio,video)]
    ends=[p+float(s["duration"]) for p,s in zip(starts,(audio,video))]
    check(all(math.isfinite(x) and abs(x)<=tolerance for x in starts) and
          abs(starts[0]-starts[1])<=tolerance and abs(ends[0]-ends[1])<=tolerance
          and max(abs(x-sec) for x in ends)<=tolerance,"PTS đầu/cuối hoặc độ trôi vượt 1 frame")
    check(lo-tolerance<=sec<=hi+tolerance,"Sai thời lượng theo phạm vi đã mở")
    check(Fraction(video["avg_frame_rate"])==Fraction(video["r_frame_rate"])==fps and
          video.get("sample_aspect_ratio","1:1") in ("1:1","N/A") and
          int(audio["sample_rate"])==48000 and int(audio["channels"])==2,"Cần CFR, pixel vuông và stereo 48 kHz")
    cmd=["ffmpeg","-nostdin","-nostats","-hide_banner","-xerror","-progress","pipe:1","-i",str(f),
         "-map",f"0:{video['index']}","-map",f"0:{audio['index']}","-fps_mode","passthrough",
         "-vf","blackdetect=d=0.5:pix_th=0.1,freezedetect=d=2",
         "-af","silencedetect=n=-55dB:d=1,ebur128=peak=true:framelog=verbose","-f","null","-"]
    run=subprocess.run(cmd,capture_output=True,encoding="utf-8",errors="replace")
    check(run.returncode==0 and "progress=end" in run.stdout,"Lỗi giải mã "+run.stderr[-500:])
    n=int(re.findall(r"^frame=\s*(\d+)",run.stdout,re.M)[-1])
    check(abs(n-round(sec*fps))<=1,"Sai số frame giải mã")
    levels={}
    for field,pattern in [("LUFS",r"I:\s+([-\d.]+) LUFS"),("dBTP",r"Peak:\s+([-\d.]+) dBFS")]:
        hits=re.findall(pattern,run.stderr)
        check(hits,"Không đo được mức âm "+field)
        levels[field]=float(hits[-1])
    check(levels["dBTP"]<0 and levels["LUFS"]>-70,"Im hoàn toàn hoặc peak chạm 0, cần remix")
    flags=[line.split("] ")[-1] for line in run.stderr.splitlines()
           if re.search(r"black_start|freeze_(start|end)|silence_(start|end)",line)]
    sha=digest(f)
    check(before.st_mtime_ns==f.stat().st_mtime_ns and before.st_size==f.stat().st_size,"File đổi trong khi đo")
    return dict(sha256=sha,frames=n,seconds=sec,size=cfg["size"],fps=str(fps),starts=starts,ends=ends,
                audio=levels,flags=flags,contract=cfg["contract"])

def captions(f,seconds):
    cues=re.split(r"\r?\n\s*\r?\n",f.read_text(encoding="utf-8-sig").strip())
    last=0
    for cue in cues:
        lines=cue.splitlines()
        check(len(lines)>=3 and lines[0].isdigit() and lines[2].strip(),"SRT sai cấu trúc")
        times=[]
        for part in lines[1].split(" --> "):
            check(re.fullmatch(r"\d{2}:[0-5]\d:[0-5]\d,\d{3}",part),"Sai timecode SRT")
            h,m,s,ms=map(int,re.split("[:,]",part))
            times.append(((h*60+m)*60+s)*1000+ms)
        check(len(times)==2 and last<=times[0]<times[1]<=round(seconds*1000),"SRT chồng hoặc vượt phim")
        last=times[1]

def final_review(d,cfg,root,edl,report):
    f=local(root,"renders/final.mp4")
    check(f.is_file() and f.stat().st_size,"Chưa có phim")
    sha=digest(f)
    qa=d/"artifacts"/("qa-"+sha+".json")
    check(qa.is_file(),"Chạy master lại cho đúng bản phim")
    q=read(qa)
    fps=Fraction(cfg["fps"])
    from .handoff import probe
    a,v,actual=probe(f)
    check(a and v and [v["width"],v["height"]]==cfg["size"] and abs(actual-q["seconds"])<.001 and
          Fraction(v["avg_frame_rate"])==fps and int(a["sample_rate"])==48000 and
          q["audio"]["dBTP"]<0 and q["audio"]["LUFS"]>-70,"Kết quả QA khác tệp giao")
    check(q["sha256"]==sha and q["size"]==cfg["size"] and q["fps"]==str(fps)
          and q["contract"]==cfg["contract"] and abs(q["frames"]-edl["frames"])<=1
          and abs(q["seconds"]-edl["frames"]/fps)<=1/float(fps)+.001,"QA khác timeline hoặc cấu hình")
    outputs=report["outputs"]
    check(len(outputs)==1 and outputs[0]["path"]=="renders/final.mp4" and outputs[0]["format"].lower()=="mp4"
          and outputs[0]["resolution"]=="x".join(map(str,cfg["size"]))
          and abs(outputs[0]["duration_seconds"]-q["seconds"])<=1/float(fps),"Báo cáo sai bản giao")
    cues=d/"publish/final.srt"
    captions(cues,q["seconds"])
    reviews=rows(d,"artifacts/review.csv")
    check(reviews and all(r["result"] in ("OK","CLOSED") and r["reviewer"] and r["issue"] for r in reviews),
          "Còn lỗi hoặc thiếu review")
    required={"full","audio","sync","captions","rights","content","mobile","recovery",
              dict(jp="japanese",d="science",w="geography")[cfg["kind"]]}
    required.update("join-"+ch for ch in list(edl["chapters"])[1:])
    if cfg["runtime"]=="capcut-cli": required.add("capcut")
    if q["flags"]: required.add("signals")
    ok={r["stage"] for r in reviews if r["version"]==sha and r["result"]=="OK" and r["timecode"]}
    check(required<=ok,"Thiếu duyệt đúng hash "+str(sorted(required-ok)))
    if cfg["scope"]=="episode":
        packs=rows(d,"artifacts/packaging.csv")
        check(packs and all(packs[-1].values()) and packs[-1]["result"]=="OK","Chưa duyệt lời hứa và thumbnail")
    return [f,qa,cues,d/"artifacts/review.csv",d/"artifacts/packaging.csv",d/"artifacts/cost.csv"]
