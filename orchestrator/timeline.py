"""Conform primary cuts once. Source time is independent of placement."""
import json
from fractions import Fraction
from html.parser import HTMLParser
from .workspace import check,stamp,fixed,digest,media,read
from .handoff import rows,local,safeid,probe
from . import hyperframes as hf

def ratio(v):
    return Fraction(str(v))

def conform(cuts,fps):
    fps=ratio(fps)
    clock=Fraction(0)
    result=[]
    for c in cuts:
        a,b=ratio(c["in_seconds"]),ratio(c["out_seconds"])
        speed=ratio(c.get("speed",1))
        check(0<=a<b and Fraction(1,10)<=speed<=10 and c.get("layer","primary")=="primary",
              "Sai khoảng, tốc độ hoặc lớp cut "+c["id"])
        check(not c.get("transition_duration"),"Khai chuyển cảnh chồng bằng overlay có mốc riêng")
        start=round(clock*fps)
        clock+=(b-a)/speed
        end=round(clock*fps)
        check(end>start,"Cut dưới 1 frame")
        result.append(dict(shot=c["id"],asset=c["source"],source_in=str(a),source_out=str(b),
                           speed=str(speed),start=start,end=end,frames=end-start))
    check(result,"Thiếu cut")
    return result

def references(obj):
    if isinstance(obj,list):
        for v in obj: yield from references(v)
    if isinstance(obj,dict):
        if "asset_id" in obj: yield obj["asset_id"]
        for v in obj.values(): yield from references(v)

def build(d,cfg,edit,assets,voice):
    root=media(d)
    fps=ratio(cfg["fps"])
    if cfg["runtime"]=="capcut-cli":
        # OM's enum only covers ffmpeg, remotion and hyperframes. Never dispatch
        # the OM renderer. The local contract and metadata select the editor.
        check(cfg["kind"]=="w" and edit["render_runtime"]=="ffmpeg" and
              edit.get("metadata",{}).get("editor")=="capcut-cli",
              "W cần metadata.editor=capcut-cli và render_runtime=ffmpeg cho schema OM")
    else:
        check(edit["render_runtime"]==cfg["runtime"],"Runtime lệch hợp đồng")
    frames=conform(edit["cuts"],fps)
    shots=rows(d,"artifacts/shots.csv")
    check(len(frames)==len(shots),"Số cut khác số shot")
    lo,hi=cfg["seconds"]
    length=frames[-1]["end"]
    check(round(lo*fps)<=length<=round(hi*fps),"Timeline ngoài thời lượng đã chốt")
    check(voice and round(voice[-1]["next_ms"]*fps/1000)<=length+1,"Giọng và gap vượt timeline")
    lines={l["line"]:l for l in voice}
    chapters={}
    inventory={}
    tracks={}
    stock={r["asset_id"]:r for r in rows(d,"artifacts/sources.csv")}
    for key in sorted(set(references(edit))|{r["asset"] for r in frames}):
        check(key in assets,"Lớp thiếu manifest "+key)
        f=local(root,assets[key]["path"])
        sha=digest(f)
        inventory[key]=dict(path=assets[key]["path"],sha256=sha,stage_as=key+"-"+sha[:16]+f.suffix)
    for idx,(c,s) in enumerate(zip(frames,shots)):
        key=c["asset"]
        check((s["shot"],s["asset_id"])==(c["shot"],key),"Lệch shot hoặc ID nguồn "+s["shot"])
        check(s["start_line"] in lines,"Thiếu mốc line")
        at=lines[s["start_line"]]["start_ms"]+int(s["offset_ms"])
        check(abs(round(at*fps/1000)-c["start"])<=1 and
              abs(round((at+int(s["duration_ms"]))*fps/1000)-c["end"])<=1 and
              int(s["source_in_ms"] or 0)==round(ratio(c["source_in"])*1000),"Sai mốc "+s["shot"])
        item=assets[key]
        check(item["type"] in ("image","animation","diagram","video"),"Lớp chính không phải hình")
        f=local(root,item["path"])
        if key not in tracks: tracks[key]=probe(f)
        a,v,t=tracks[key]
        check(v,"Không có hình "+key)
        if cfg["kind"]=="w":
            check(v.get("sample_aspect_ratio","1:1") in ("1:1","N/A") and
                  v.get("color_transfer") not in ("smpte2084","arib-std-b67") and
                  not edit["cuts"][idx].get("transform"),
                  "Cần chuẩn hóa màu, SAR hoặc crop riêng trước khi ráp W")
        if item["type"] in ("video","animation") or f.suffix.lower() in (".mp4",".mov",".mxf",".webm"):
            check(t>0 and float(ratio(c["source_out"]))<=float(v.get("duration",t))+.001,"Vượt nguồn "+key)
            if key in stock:
                r=stock[key]
                check(s["shot"] in r["shot"].split("|") and ratio(r["preview_in"])<=ratio(c["source_in"])
                      and ratio(c["source_out"])<=ratio(r["preview_out"]),"Ngoài đoạn đã duyệt "+key)
            if item["type"]=="animation" and cfg["kind"]=="d":
                check(not a and ratio(v["avg_frame_rate"])==fps,"Lemo cần đúng fps và không kèm track tiếng")
        chapter=safeid(s["chapter"])
        if chapter not in chapters: chapters[chapter]=[]
        check(chapter==next(reversed(chapters)),"Chương không liền mạch")
        block=chapters[chapter]
        start=block[0]["start"] if block else c["start"]
        c.update(local_start=c["start"]-start,attrs={
          "data-start":float((c["start"]-start)/fps),"data-duration":float(c["frames"]/fps),
          "data-media-start":float(ratio(c["source_in"])),"data-playback-rate":float(ratio(c["speed"]))})
        block.append(c)
    for overlay in edit.get("overlays",[]):
        check(0<=overlay["start_seconds"]<overlay["end_seconds"]<=float(length/fps),"Sai khoảng overlay")
    narration=edit.get("audio",{}).get("narration",{}).get("segments",[])
    check(len(narration)==len(voice),"Thiếu segment GenMax")
    for n,line in zip(narration,voice):
        check(inventory[n["asset_id"]]["sha256"]==line["sha256"] and
              abs(n["start_seconds"]-line["start_ms"]/1000)<=1/float(fps),"Sai giọng hoặc mốc "+line["line"])
    if cfg["stock"]:
        check(any(c["asset"] in stock and assets[c["asset"]]["type"]=="video" for c in frames),"Thiếu footage trên timeline")
    if cfg["kind"]=="w":
        if cfg["scope"]=="chapters":
            check(len(chapters)==2,"Thử W dài cần hai chương nối nhau")
        check(all(c["asset"] in stock and assets[c["asset"]]["type"]=="video" for c in frames),
              "W cần footage gốc làm lớp nền, bản đồ đặt ở overlay")
        if cfg["scope"]=="episode":
            supply=rows(d,"artifacts/supply.csv")
            for c in frames:
                check(any(r["need"]==c["shot"] and r["review"]=="OK" and r["url"]==stock[c["asset"]]["url"]
                          and int(r["in_ms"])<=ratio(c["source_in"])*1000
                          and int(r["out_ms"])>=ratio(c["source_out"])*1000 for r in supply),
                      "Cảnh chưa khớp đoạn đã sàng lọc "+c["shot"])
    versions={}
    for chapter,block in chapters.items():
        # Include all shared layers conservatively. A change in primary-only media is chapter-local.
        keys={r["asset"] for r in block}|set(references(edit))
        versions[chapter]=stamp([cfg,block,{k:inventory[k] for k in keys},edit.get("audio"),edit.get("overlays")])
    edl=dict(frames=length,fps=str(fps),chapters=chapters,versions=versions,inventory=inventory)
    if cfg["runtime"]=="capcut-cli":
        from .capcut import specification
        edl["capcut"]=specification(cfg,edl,edit)
    return edl

def save(d,edl):
    out=d/"artifacts"/("edl-"+stamp(edl)[:16]+".json")
    fixed(out,json.dumps(edl,ensure_ascii=False,indent=2))
    cfg=read(d/"contract.json")
    if cfg["runtime"]=="capcut-cli":
        spec=out.with_suffix(".capcut.json")
        fixed(spec,json.dumps(edl["capcut"],ensure_ascii=False,indent=2))
        print("CapCut CLI ·",spec)
    elif cfg["runtime"]=="ffmpeg":
        for ch,block in edl["chapters"].items():
            fixed(out.with_suffix("."+ch+".ffscript"),picture_graph(block,edl["fps"],cfg["size"]))
    elif cfg["runtime"]=="hyperframes":
        for ch in edl["chapters"]:
            hf.manifests(hf.folder(media(d),ch),prepare=True)
    print("EDL",out)
    return out

class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags={}
        self.root=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if self.root is None and a.get("data-composition-id"):
            self.root=a
        if tag in ("video","img") and a.get("id"):
            check(a["id"] not in self.tags,"ID HTML trùng")
            self.tags[a["id"]]=a

def desktop_project(root,name,*,prepare=False):
    base=hf.folder(root,name)
    index=local(base,"index.html")
    check(index.is_file(),f"Thiếu {index}")
    parser=Tags()
    parser.feed(index.read_text(encoding="utf-8-sig"))
    parser.close()
    check(parser.root,f"Thiếu data-composition-id trong {index}")
    for key in ("data-width","data-height","data-duration"):
        try: value=ratio(parser.root.get(key))
        except (ValueError,ZeroDivisionError): value=0
        check(value>0,f"Sai {key} trong {index}")
    return parser,[index,*hf.manifests(base,prepare=prepare)]

def check_html(root,edl):
    files=[]
    for ch,block in edl["chapters"].items():
        parser,project=desktop_project(root,ch)
        base=project[0].parent
        files.extend(project)
        for c in block:
            tag=parser.tags.get(c["shot"])
            check(tag,"Thiếu thẻ hình "+c["shot"])
            record=edl["inventory"][c["asset"]]
            f=local(base,tag["src"])
            check(f.name==record["stage_as"] and digest(f)==record["sha256"],"Sai bản staged "+c["shot"])
            files.append(f)
            for attr,target in c["attrs"].items():
                default=0 if attr=="data-media-start" else 1 if attr=="data-playback-rate" else -1
                check(abs(float(tag.get(attr,default))-target)<.00001,"Sai "+attr+" "+c["shot"])
    return files

def picture_graph(block,fps,size):
    """One input per primary cut, same SDR colour pipeline. Explicitly picture only."""
    filters=[]
    for i,c in enumerate(block):
        a,b=(float(ratio(c[key])) for key in ("source_in","source_out"))
        speed=float(ratio(c["speed"]))
        filters.append(f"[{i}:v:0]setpts=PTS-STARTPTS,trim=start={a:.9f}:end={b:.9f},"
                       f"setpts=(PTS-STARTPTS)/{speed:.9f},fps={fps}:round=near,"
                       f"scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,"
                       f"crop={size[0]}:{size[1]},setsar=1,format=yuv420p,"
                       f"trim=end_frame={c['frames']},setpts=PTS-STARTPTS[v{i}]")
    filters.append("".join(f"[v{i}]" for i in range(len(block)))+
                   f"concat=n={len(block)}:v=1:a=0,settb=expr=1/({fps}),setpts=N[picture]")
    return ";\n".join(filters)
