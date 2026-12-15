"""One metadata home per episode. Pilot runs have isolated checkpoints and media."""
import contextlib, hashlib, json, os, shutil
from pathlib import Path

def check(ok,msg):
    if not ok: raise ValueError(msg)

def read(f):
    return json.loads(f.read_text(encoding="utf-8-sig"))

def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def stamp(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def fixed(f,content):
    data=content.encode("utf-8")
    if f.exists():
        check(f.read_bytes()==data,f"Bản đã thay đổi, không ghi đè {f}")
    else:
        f.parent.mkdir(exist_ok=True,parents=True)
        with f.open("xb") as stream: stream.write(data)

@contextlib.contextmanager
def writer(d):
    lock=d/".writer"
    try: stream=lock.open("x")
    except FileExistsError: raise ValueError(f"Đang ghi hoặc còn khóa sau sự cố {lock}")
    try:
        with stream:
            stream.write(str(os.getpid()))
            stream.flush()
            yield
    finally:
        lock.unlink()

def settings(cfg,name,scope,projects):
    kind=name.rstrip("0123456789")
    profile=dict(cfg["profiles"][kind],kind=kind)
    d=projects/name
    store=d
    if kind=="w":
        profile.update(export_by="owner", export_app="CapCut Desktop")
        base=Path(os.environ.get("WILDLIFE_ROOT") or cfg["wildlife_root"])
        check(base.is_absolute() and base.drive.lower()!="c:","W cần ổ riêng hoặc UNC tuyệt đối")
        store=base/name
    if scope!="episode":
        limits={"w":{"benchmark":[60,60],"chapters":[900,1500]},
                "jp":{"pilot":[90,120]},"d":{"pilot":[90,120]}}
        check(scope in limits[kind],"Sai phạm vi thử")
        d=d/"pilots"/scope
        store=store/"pilots"/scope
        seconds=limits[kind][scope]
    else: seconds=[m*60 for m in profile["minutes"]]
    return d,dict(profile,episode=name,scope=scope,seconds=seconds,media=str(store.absolute()),
                  fps=cfg["fps"][kind],runtime=cfg["runtime"][kind],providers=cfg["stock_providers"],
                  contract=3,genmax="manual",overlay="hyperframes",budget_usd=0)

def media(d):
    lock=d/"contract.json"
    return Path(read(lock)["media"]) if lock.is_file() else d

def verify(d,cfg):
    check(read(d/"contract.json")==cfg,"Cấu hình khác bản khóa, cần đối soát trước khi tiếp tục")
    m=read(d/"project.json")
    check(isinstance(m,dict) and m.get("project_id")==d.name and m.get("title") and
          m.get("pipeline_type")==cfg["pipeline"],"Marker sai ID hoặc manifest")
    check(media(d).is_dir(),"Mất kết nối kho media")
    return m

def capacity(cfg,contract,remaining=None):
    root=Path(contract["media"])
    parent=next((p for p in (root,*root.parents) if p.is_dir()),None)
    check(parent is not None,"Ổ đĩa hoặc UNC không truy cập được")
    free=shutil.disk_usage(parent).free/1e9
    need=cfg["working_gb"][contract["kind"]] if remaining is None else remaining
    required=need*(1+cfg["reserve_percent"]/100)
    print(f"{root} · trống {free:.1f} GB · cần {required:.1f} GB gồm dự phòng {cfg['reserve_percent']}%")
    check(need>0 and free>=required,"Dừng nhận lô, kiểm tra dự toán và dung lượng")
    return free

def setup_media(root,kind):
    paths="assets/images assets/audio assets/video assets/music assets/sfx inbox/genmax inbox/stock inbox/licenses edit/hyperframes renders/preview renders/chapters cache".split()
    for rel in paths+{"d":["edit/lemo"],"w":["edit/capcut"]}.get(kind,[]):
        (root/rel).mkdir(exist_ok=True,parents=True)
