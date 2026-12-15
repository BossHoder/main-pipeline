"""Local desktop project files. Never scaffold over a hand-written composition."""
import json, os, subprocess
from datetime import datetime, timezone
from pathlib import Path
from .handoff import local, safeid
from .workspace import check, fixed, read

# Match the offline landscape scaffold from HyperFrames CLI 0.10.43.
# Do not execute npm or start the desktop app from a checkpoint.
CLI_VERSION="0.10.43"
MANIFESTS=("hyperframes.json","meta.json","package.json")

def folder(root,name):
    base=local(root,"edit/hyperframes")
    result=local(base,safeid(name))
    check(result.parent==base and result.name==name,"Sai thư mục HyperFrames "+name)
    return result

def defaults(name):
    now=datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    scripts={key:f"npx --yes hyperframes@{CLI_VERSION} {cmd}" for key,cmd in
             (("dev","preview"),("check","check"),("render","render"),("share","share"))}
    return {
        "hyperframes.json":{
            "$schema":"https://hyperframes.heygen.com/schema/hyperframes.json",
            "registry":"https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
            "paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"},
            "media":{"autoProxy":True}},
        "meta.json":{"id":name,"name":name,"createdAt":now},
        "package.json":{"name":name.lower(),"private":True,"type":"module","scripts":scripts},
    }

def validate(path):
    try:
        data=read(path)
    except (OSError,ValueError) as exc:
        raise ValueError(f"Không đọc được cấu hình HyperFrames {path} ({exc})") from exc
    check(isinstance(data,dict) and data,f"Cấu hình HyperFrames trống hoặc sai kiểu {path}")
    if path.name=="hyperframes.json":
        paths=data.get("paths")
        check(isinstance(paths,dict) and all(isinstance(paths.get(k),str) and paths[k].strip()
              for k in ("blocks","assets")),f"Thiếu paths.blocks hoặc paths.assets trong {path}")
    else:
        keys=("id","name") if path.name=="meta.json" else ("name",)
        check(all(isinstance(data.get(k),str) and data[k].strip() for k in keys),
              f"Thiếu {'/'.join(keys)} trong {path}")

def manifests(base,*,prepare=False):
    """Validate existing files before filling any gaps. Preserve user metadata byte for byte."""
    paths=[base/name for name in MANIFESTS]
    missing=[]
    for path in paths:
        check(local(base,path.name)==path,f"Cấu hình liên kết ra ngoài dự án {path}")
        if path.exists(): validate(path)
        else: missing.append(path)
    if missing:
        check(prepare,f"Thiếu {missing[0]} · chạy lại hf-project với --folder {base.name}")
        data=defaults(base.name)
        for path in missing:
            fixed(path,json.dumps(data[path.name],ensure_ascii=False,indent=2)+"\n")
            validate(path)
    return paths

def inspect_project(base,attrs):
    """Cross-check the handoff folder with the local CLI, without opening or syncing it."""
    launcher=Path.home()/".agents/skills/hyperframes/scripts/plugin-cli.mjs"
    check(launcher.is_file(),f"Thiếu HyperFrames launcher {launcher}")
    result=subprocess.run(["node",str(launcher),"--cli-version",CLI_VERSION,"info","--json"],
                          cwd=base,capture_output=True,encoding="utf-8",timeout=90,
                          env=dict(os.environ,npm_config_offline="true",DO_NOT_TRACK="1",
                                   HYPERFRAMES_TELEMETRY="0"))
    check(result.returncode==0,f"HyperFrames info thất bại ở {base}. Kiểm tra Node và CLI {CLI_VERSION} trên máy.")
    info=json.loads(result.stdout)
    for field in ("width","height","duration"):
        check(abs(float(info[field])-float(attrs["data-"+field]))<.001,
              f"HyperFrames đọc sai {field} ở {base}")
    check(info["tracks"]>0 and info["elements"]>0,f"Timeline trống ở {base}")
    return info
