"""W only. Prepare an editable local CapCut timeline. The owner exports the MP4."""
import json
import math
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

from .handoff import local, probe, safeid
from .workspace import check, digest, fixed, media, read, stamp


def cli():
    exe = shutil.which("capcut.cmd") or shutil.which("capcut")
    check(exe, "Thiếu capcut-cli trên PATH")
    # Invoke Node directly for npm on Windows, including paths with spaces and &.
    entry = Path(exe).parent / "node_modules/capcut-cli/dist/index.js"
    if entry.is_file():
        return ["node", str(entry)]
    return [exe]


def version():
    return subprocess.check_output(cli()+["--version"], encoding="utf-8", timeout=15).strip()


def run(*args, store, lint=False):
    import os
    p = subprocess.run(cli()+list(map(str,args)), cwd=store,
                       env=dict(os.environ,CAPCUT_DRAFT_DIR=str(store)),
                       capture_output=True, encoding="utf-8", errors="replace")
    check(p.returncode == 0 or (lint and p.returncode == 1),
          f"CapCut {args[0]} · "+(p.stderr or p.stdout)[:700])
    result = json.loads(p.stdout)
    check(result.get("ok"), "Lỗi CapCut "+str(result)[:500])
    return result


def specification(cfg, edl, edit):
    """Resolve absolute positions once. Keep footage and all audio editable."""
    fps = Fraction(edl["fps"])
    end = float(edl["frames"]/fps)
    root = Path(cfg["media"])
    width,height = cfg["size"]
    check(fps.denominator == 1, "CapCut cần fps nguyên")
    opts = edit["metadata"].get("capcut", {})
    check(isinstance(opts,dict) and set(opts) <= {"clip_volume","revision"}, "Sai metadata.capcut")
    levels = opts.get("clip_volume",{})
    check(isinstance(levels,dict) and set(levels) <= {c["id"] for c in edit["cuts"]},
          "Sai mã shot trong clip_volume")
    check(not edit.get("music") and not edit.get("subtitles",{}).get("enabled")
          and not edit.get("bespoke") and not edit.get("end_tag"),
          "Dùng audio.music, phụ đề SRT riêng và overlay cho W")
    tracks = []
    operations = []

    def path(asset):
        return str(local(root, edl["inventory"][asset]["path"]))

    def place(kind, name, item):
        start, duration = item["start"],item["duration"]
        check(0 <= start and duration > 0 and start+duration <= end+.000001 and
              0 <= item["volume"] <= 1, "Sai thời gian hoặc âm lượng "+item["ref"])
        for tr in tracks:
            if tr["name"].split("#")[0] != name:
                continue
            last = tr["items"][-1]
            if last["start"]+last["duration"] <= start+.0000001:
                tr["items"].append(item)
                return
        n = sum(t["name"].split("#")[0]==name for t in tracks)
        tracks.append(dict(type=kind,name=name if not n else f"{name}#{n+1}",items=[item]))

    cuts = {c["id"]:c for c in edit["cuts"]}
    for block in edl["chapters"].values():
        for c in block:
            key = c["shot"]
            cut = cuts[key]
            check(all(cut.get(k,"cut")=="cut" for k in ("transition_in","transition_out"))
                  and not cut.get("backgroundColor"), "Chuyển cảnh W cần overlay hoặc chỉnh trong Desktop · "+key)
            speed = float(Fraction(c["speed"]))
            duration = float(c["frames"]/fps)
            source = float(Fraction(c["source_in"]))
            check(source+duration*speed <= float(Fraction(c["source_out"]))+.00001,
                  "Căn lại out_seconds theo frame để không lấy quá đoạn duyệt · "+key)
            place("video","Wildlife",dict(ref="shot-"+key,path=path(c["asset"]),
                  start=float(c["start"]/fps),duration=duration,sourceStart=source,
                  speed=speed,volume=levels.get(key,0)))

    for i,o in enumerate(edit.get("overlays",[])):
        pos = o["position"]
        check(not o.get("animation") and pos.get("width",width)==width and pos.get("height",height)==height
              and -1<=pos["x"]<=1 and -1<=pos["y"]<=1, "W cần overlay toàn khung, x/y chuẩn hóa")
        f = path(o["asset_id"])
        photo = Path(f).suffix.lower() in (".jpg",".jpeg",".png",".webp")
        place("video","Graphics",dict(ref=f"overlay-{i}",path=f,type="photo" if photo else "video",
              start=o["start_seconds"],duration=o["end_seconds"]-o["start_seconds"],
              x=pos["x"],y=pos["y"],opacity=o.get("opacity",1),volume=0))

    def audio(name, i, row):
        f = path(row["asset_id"])
        a,v,seconds = probe(Path(f))
        check(a and not v and seconds>0, "Cần file âm thanh riêng · "+row["asset_id"])
        start = row.get("start_seconds",0)
        stop = min(end,row.get("end_seconds",start+seconds))
        check(stop-start<=seconds+.001 and (name!="GenMax" or abs(stop-start-seconds)<=.001),
              "Không cắt hoặc kéo giọng GenMax · "+row["asset_id"])
        ref = f"{name}-{i}"
        place("audio",name,dict(ref=ref,path=f,start=start,duration=stop-start,volume=row.get("volume",1)))
        fade_in,fade_out = row.get("fade_in_seconds",0),row.get("fade_out_seconds",0)
        if fade_in or fade_out:
            check(fade_in+fade_out<=stop-start, "Fade dài hơn đoạn nhạc")
            operations.append(dict(op="audio-fade",target=ref,fadeIn=fade_in,fadeOut=fade_out))

    mix = edit["audio"]
    for i,n in enumerate(mix["narration"]["segments"]):
        audio("GenMax",i,n)
    if mix.get("music"):
        music = mix["music"]
        duck = music.get("ducking",False)
        check(duck is False or (isinstance(duck,dict) and duck.get("enabled") is False),
              "Dùng stem nhạc đã duck hoặc chỉnh ducking trong Desktop")
        audio("Music",0,music)
    for i,s in enumerate(mix.get("sfx",[])):
        audio("Ambience",i,s)
    rev = safeid(opts.get("revision","v1"))
    name = f'{cfg["episode"].upper()}-{cfg["scope"]}-{rev}-{stamp([edl,edit])[:10]}'
    return dict(name=name,width=width,height=height,fps=int(fps),tracks=tracks,operations=operations)


def paths(d, edl):
    base = d/"artifacts"/("edl-"+stamp(edl)[:16])
    return base.with_suffix(".capcut.json"),base.with_suffix(".handoff.json")


def receipt(d, edl):
    spec,note = paths(d,edl)
    check(note.is_file(),"Chưa có bàn giao CapCut. Chạy capcut-project")
    result = read(note)
    check(result["edl"]==stamp(edl) and read(spec)==edl["capcut"] and
          result["frames"]==edl["frames"] and result["spec_sha256"]==digest(spec)
          and result["draft_sha256"] and not result["lint"]["errors"],"Sai bản dựng CapCut")
    project = local(media(d)/"edit/capcut",result["project"])
    check(local(project,result["timeline"]).is_file(),"Mất timeline CapCut đã bàn giao")
    return note


def handoff(d):
    cp = read(d/"checkpoint_edit.json")
    paths_in = [Path(x) for x in cp["metadata"]["inputs"] if x.endswith(".capcut.json")]
    check(len(paths_in)==1,"Thiếu đặc tả CapCut đã khóa")
    spec = paths_in[0]
    note = spec.with_suffix("").with_suffix(".handoff.json")
    if not note.exists():
        return dict(status="build-draft",spec=str(spec))
    edl = read(spec.with_suffix("").with_suffix(".json"))
    result = read(receipt(d,edl))
    target = media(d)/"renders/final.mp4"
    return dict(status="verify-export" if target.is_file() else "owner-export",
                project=result["project"],frames=result["frames"],output=str(target))


def verify_project(root, project, file, edl):
    """Read the generated timeline back, including the actual staged bytes."""
    spec = edl["capcut"]
    obj = read(local(project,file))
    canvas = obj["canvas_config"]
    check(all(canvas[k]==spec[k] for k in ("width","height")) and obj["fps"]==spec["fps"]
          and abs(obj["duration"]-edl["frames"]*1e6/spec["fps"])<=1,"Sai canvas, fps hoặc độ dài CapCut")
    tracks = [tr for tr in obj["tracks"] if tr["segments"]]
    check(len(tracks)==len(spec["tracks"]),"Lệch số track CapCut")
    materials = {m["id"]:m for k in ("videos","audios") for m in obj["materials"][k]}
    expected = {local(root,m["path"]):m["sha256"] for m in edl["inventory"].values()}
    hashes = {}
    for real,plan in zip(tracks,spec["tracks"]):
        check(real["type"]==plan["type"] and len(real["segments"])==len(plan["items"]),
              "Sai track CapCut · "+plan["name"])
        for seg,item in zip(real["segments"],plan["items"]):
            target,src = seg["target_timerange"],seg["source_timerange"]
            rate = item.get("speed",1)
            check(abs(target["start"]-item["start"]*1e6)<=1 and
                  abs(target["start"]+target["duration"]-(item["start"]+item["duration"])*1e6)<=1 and
                  abs(src["start"]-item.get("sourceStart",0)*1e6)<=1 and
                  abs(src["duration"]-target["duration"]*rate)<=1 and
                  math.isclose(seg["speed"],rate) and math.isclose(seg["volume"],item["volume"]),
                  "Lệch timing, tốc độ hoặc volume · "+item["ref"])
            dest = local(project,materials[seg["material_id"]]["path"])
            if dest not in hashes:
                hashes[dest] = digest(dest)
            check(hashes[dest]==expected[Path(item["path"])],"Sai byte media CapCut · "+item["ref"])


def build(d, edl, reserve, into=None, check_only=False):
    spec,note = paths(d,edl)
    plan = edl["capcut"]
    check(read(spec)==plan,"Đặc tả CapCut khác EDL đã khóa")
    root = media(d)
    store = local(root,"edit/capcut")
    project = local(store,safeid(into) if into else plan["name"])
    check(project.parent==store and store.is_dir(),"Sai thư mục CapCut của lượt dựng")
    active = ["--active-timeline"] if into and (project/"Timelines/project.json").is_file() else []
    if note.exists():
        previous = read(receipt(d,edl))
        check(not into or Path(previous["project"])==project,"Đã bàn giao bản này. Tăng metadata.capcut.revision")
        if check_only:
            project = Path(previous["project"])
            verify_project(root,project,project/previous["timeline"],edl)
            print("Thông số và media khớp EDL ·",project)
        print("Đã tạo, giữ nguyên chỉnh sửa Desktop ·",previous["project"])
        return previous
    flags = ["--into",project,*active] if into else ["--drafts",store]
    check(project.is_dir() if into else not project.exists(),
          "Cần project trống có sẵn cho --into hoặc tên draft mới")
    run("compile",spec,*flags,"--check",store=store)
    sources = {Path(i["path"]) for tr in plan["tracks"] for i in tr["items"]}
    need = sum(p.stat().st_size for p in sources)*(1+reserve/100)
    check(shutil.disk_usage(store).free>=need,"Thiếu dung lượng cho bản sao media CapCut")
    if check_only:
        print("CapCut CLI · đặc tả hợp lệ, chưa tạo draft ·",spec)
        return
    result = run("compile",spec,*flags,store=store)
    check(Path(result["draft_path"]).resolve()==project,"Sai đích CapCut")
    # CLI 0.39.1 compile updates segment.speed but may leave its speed material at 1.
    for item in plan["tracks"][0]["items"]:
        if item["speed"]!=1:
            run("speed",project,result["refs"][item["ref"]],item["speed"],*active,store=store)
    lint = run("lint",project,*active,store=store,lint=True)
    check(not lint["summary"]["errors"] and not any(i["code"] in
          ("speed-material-mismatch","main-track-gap","media-outside-draft")
          for i in lint["issues"]),"Cần xử lý lint CapCut "+str(lint["issues"])[:500])
    file = Path(result["file_path"])
    verify_project(root,project,file,edl)
    record = dict(edl=stamp(edl),spec_sha256=digest(spec),project=str(project),
                  timeline=str(file.relative_to(project)),
                  draft_sha256=digest(file),frames=edl["frames"],version=version(),
                  lint=lint["summary"],issues=lint["issues"],warnings=result.get("warnings",[]),
                  template=result.get("template",{}).get("app_version"))
    fixed(note,json.dumps(record,ensure_ascii=False,indent=2))
    print("CapCut ·",project,"·",edl["frames"],"frames ·",note)
    print("Cần kiểm trên Desktop. Chủ kênh tự xuất MP4 vào",root/"renders/final.mp4")
    if record["warnings"] or record["issues"]:
        print("Cần rà",record["warnings"],record["issues"])
    return record
