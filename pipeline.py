"""Local orchestration for long-form YouTube projects. No production or publish by default."""
from pathlib import Path
import argparse, html, json, shutil, subprocess, sys
from orchestrator import handoff as h
from orchestrator.youtube import key
from orchestrator import workspace as ws, coverage, gates, timeline, hyperframes

ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/"orchestrator/config.json").read_text(encoding="utf-8"))
OM=(ROOT/CFG["openmontage"]).resolve()
PY=OM/".venv/Scripts/python.exe"
PROJECTS=ROOT/"projects"
SLOTS={f"{k}{i:02}":dict(p,kind=k) for k,p in CFG["profiles"].items() for i in range(1,p["count"]+1)}
def layout(d,cfg):
    for sub in ("artifacts","handoff/genmax","handoff/stock","publish"):
        (d/sub).mkdir(parents=True,exist_ok=True)
    if cfg["kind"]!="w": ws.setup_media(d,cfg["kind"])
    for rel,header in h.SCHEMAS.items():
        if not (d/rel).exists(): ws.fixed(d/rel,"\ufeff"+header+"\n")

def scaffold():
    for name,cfg in SLOTS.items(): layout(PROJECTS/name,cfg)
    print(len(SLOTS),"thư mục · giữ nguyên file đã có")

def om(name,op,title="-",note=None,scope="episode",quiet=False):
    d,cfg=ws.settings(CFG,name,scope,PROJECTS)
    if op=="start": layout(d,cfg)
    result=subprocess.run([str(PY),"-X","utf8",str(ROOT/"orchestrator/om.py"),str(d.parent),op,d.name,
                           SLOTS[name]["pipeline"],title,json.dumps(cfg,ensure_ascii=False)],cwd=OM,
                           capture_output=True,input=note,encoding="utf-8",errors="replace")
    if result.returncode: raise ValueError(result.stderr.strip() or result.stdout.strip())
    if not quiet: print(result.stdout.strip())
    return json.loads(result.stdout.strip().splitlines()[-1])

def state(d):
    if not d.is_dir(): return "Cần init"
    if not (d/"project.json").exists(): return "Chờ lệnh"
    try:
        cfg=ws.settings(CFG,d.name,"episode",PROJECTS)[1]
        title=ws.verify(d,cfg)["title"]
        pending=[p.stem[11:] for p in d.glob("checkpoint_*.json") if ws.read(p)["status"]=="awaiting_human"]
        return title+" · "+("chờ duyệt "+", ".join(pending) if pending else "kiểm lại bằng next")
    except (OSError,ValueError,KeyError,TypeError): return "Lỗi hồ sơ · cần kiểm tra"

def qualify(name,scope):
    kind=SLOTS[name]["kind"]
    if kind=="w":
        coverage.screen(PROJECTS/name,scope=="episode")
    previous={"chapters":"benchmark","episode":"chapters" if kind=="w" else "pilot"}.get(scope)
    if previous:
        pilot=om(name if kind=="w" or (PROJECTS/name/"pilots"/previous/"project.json").exists() else kind+"01","plan",scope=previous,quiet=True)
        h.check(pilot["delivery"]=="test-only","Chưa nghiệm thu thử nghiệm "+previous)
    if scope=="episode" and not name.endswith("01"):
        h.check(om(kind+"01","plan",quiet=True)["delivery"]=="episode","Chưa nghiệm thu tập đầu của nhóm")

def doctor():
    home=Path.home()
    from orchestrator.capcut import version
    try: print("CapCut CLI · W",version())
    except (OSError,ValueError,subprocess.SubprocessError) as err: print("CapCut CLI · W",err)
    for binary in ["python","node","ffmpeg","ffprobe"]:
        print(binary,shutil.which(binary) or "MISSING")
    for name,f in {"OpenMontage":PY,"HyperFrames launcher":home/".agents/skills/hyperframes/scripts/plugin-cli.mjs",
                  "Lemo JS":home/"lemo-opuscar/node_modules/.lemo-ok","Lemo Python":home/"lemo-opuscar/.venv/.lemo-core",
                  "CloakBrowser package":ROOT/"node_modules/cloakbrowser/package.json",
                  "Playwright Core":ROOT/"node_modules/playwright-core/package.json"}.items():
        print(name,"OK" if f.is_file() else "MISSING")
    if shutil.which("node"):
        info=subprocess.run(["node",str(ROOT/"orchestrator/stock-check.mjs")],capture_output=True,encoding="utf-8")
        if info.returncode:
            print("CloakBrowser check failed")
        else:
            state=json.loads(info.stdout)
            print("CloakBrowser key", "present" if state["keyDetected"] else "not detected")
            print("CloakBrowser binary",state["version"] if state["installed"] else "missing")
    print("YouTube key", "present" if key() else "missing")
    print("Free GiB",round(shutil.disk_usage(ROOT).free/2**30))
    for k in CFG["profiles"]: om(k+"01","plan")

def board():
    cards=[]
    for k,cfg in CFG["profiles"].items():
        links=[]
        for name,p in SLOTS.items():
            if p["kind"]!=k: continue
            d=PROJECTS/name
            title=state(d)
            media=Path(ws.settings(CFG,name,"episode",PROJECTS)[1]["media"])
            target=html.escape((media/"inbox").as_uri()+"/")
            links.append(f'<div class="row"><a class="slot" href="projects/{name}/">{name.upper()} ↗</a><strong>{html.escape(title)}</strong><a href="projects/{name}/handoff/">Lấy file</a><a href="{target}">Trả file</a></div>')
            for test in sorted((d/"pilots").glob("*/project.json")):
                run=test.parent.name
                if run not in ("pilot","benchmark","chapters"): continue
                base=f"projects/{name}/pilots/{run}/"
                inbox=html.escape((media/"pilots"/run/"inbox").as_uri()+"/")
                links.append(f'<div class="row"><a class="slot" href="{base}">{name.upper()} ↗</a><strong>Thử · {run}</strong><a href="{base}handoff/">Lấy file</a><a href="{inbox}">Trả file</a></div>')
        cards.append(f'<section class="{k}"><h2>{cfg["label"]}</h2><p>{cfg["minutes"][0]}–{cfg["minutes"][1]} phút　/　{cfg["size"][0]} × {cfg["size"][1]}　/　{cfg["language"].upper()}</p>{"".join(links)}</section>')
    body=(ROOT/"orchestrator/board.html").read_text(encoding="utf-8")
    (ROOT/"START.html").write_text(body.replace("<!--SLOTS-->","".join(cards)).replace("{{COUNT}}",str(len(SLOTS))),encoding="utf-8")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="op",required=True)
    for k in ["init","status","doctor","board"]: sub.add_parser(k)
    for k in ["start","next","export","audit","master","checkpoint","style","storage","supply","edl","discover","hf-project","capcut-project"]:
        sp=sub.add_parser(k)
        sp.add_argument("id",type=str.lower,choices=SLOTS)
        sp.add_argument("--scope",choices=["episode","pilot","benchmark","chapters"],default="episode")
        if k=="start": sp.add_argument("--title",required=True)
        if k=="style": sp.add_argument("--lesson",help="Chỉ đọc một bài dựng W/D, dùng list để xem danh mục")
        if k=="capcut-project":
            sp.add_argument("--into",help="Tên project trống của Desktop trong edit/capcut")
            sp.add_argument("--check",action="store_true",help="Chỉ kiểm tra, không tạo draft")
        if k=="hf-project": sp.add_argument("--folder",required=True,help="Tên thư mục con trong edit/hyperframes đã có index.html")
        if k in ("storage","export"): sp.add_argument("--remaining-gb",type=float)
    args=parser.parse_args()
    if args.op=="doctor": return doctor()
    if args.op in ["init","board"]:
        if args.op=="init": scaffold()
        return board()
    if args.op=="status":
        for name,cfg in SLOTS.items():
            print(name,cfg["language"],cfg["minutes"],state(PROJECTS/name))
            for child in (PROJECTS/name/"pilots").glob("*/project.json"):
                print("  thử",child.parent.name,"· xem next",name,"--scope",child.parent.name)
        return
    name=args.id
    scope=args.scope
    d,cfg=ws.settings(CFG,name,scope,PROJECTS)
    if args.op=="capcut-project":
        h.check(cfg["kind"]=="w" and cfg["runtime"]=="capcut-cli","CapCut chỉ dành cho W")
    if args.op=="storage": return ws.capacity(CFG,cfg,args.remaining_gb)
    if args.op=="discover":
        from orchestrator.discovery import discover
        return discover(d,cfg)
    if args.op=="supply":
        h.check(cfg["kind"]=="w","Chỉ dành cho W")
        return coverage.screen(d,False)
    if args.op=="style":
        from orchestrator.style import describe
        return describe(d,cfg["kind"],args.lesson)
    opened=(d/"project.json").exists()
    if args.op=="hf-project":
        # Existing edits can be reviewed locally before an episode is registered.
        if opened or (d/"contract.json").exists(): ws.verify(d,cfg)
        with ws.writer(d):
            parser,files=timeline.desktop_project(Path(cfg["media"]),args.folder,prepare=True)
            info=hyperframes.inspect_project(files[0].parent,parser.root)
            print("HyperFrames ·",files[0].parent)
            print(info["width"],"×",info["height"],"·",info["duration"],"s ·",info["tracks"],"tracks")
            print("Đã kiểm",", ".join(f.name for f in files))
        return
    if args.op=="next":
        if not opened: print("Chờ lệnh · các bước OpenMontage dự kiến")
        return om(name,"plan",scope=scope)
    if args.op=="start":
        h.check(not opened,"Đã mở. Dùng next để tiếp tục.")
        qualify(name,scope)
        om(name,"start",args.title,scope=scope)
        return board()
    h.check(opened,"Chưa có lệnh sản xuất tập "+name)
    ws.verify(d,cfg)
    if args.op=="checkpoint":
        return om(name,"checkpoint",note=(d/"artifacts/step.json").read_text(encoding="utf-8-sig"),scope=scope)
    with ws.writer(d):
        if args.op=="capcut-project":
            from orchestrator import capcut
            state_now=om(name,"plan",scope=scope,quiet=True)
            h.check(state_now["next"]=="compose" and not state_now["stale"],
                    "Cần hoàn thành checkpoint edit đúng phiên bản trước khi dựng CapCut")
            edit=gates.get(d,"edit","edit_decisions")
            edl=gates.make_edl(d,cfg,edit)
            return capcut.build(d,edl,CFG["reserve_percent"],args.into,args.check)
        if args.op=="export":
            if cfg["kind"]=="w" and h.stock(d):
                ws.capacity(CFG,cfg,args.remaining_gb)
                coverage.screen(PROJECTS/name,scope=="episode")
            h.export(d)
        if args.op=="audit": h.audit(d,cfg)
        if args.op=="master": h.master(d,cfg)
        if args.op=="edl":
            edit=ws.read(d/"artifacts/edit_decisions.json")
            timeline.save(d,gates.make_edl(d,cfg,edit))

if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    try: main()
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,subprocess.SubprocessError) as err:
        print("STOP",err)
        sys.exit(1)
