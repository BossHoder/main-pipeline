"""Snapshot control code and documents to D, verify restored bytes in temp. No media, .env or inbox."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZIP_DEFLATED
from .workspace import digest,check,stamp
import json

def snapshot(root,dest):
    files=[root/n for n in ("README.md","AGENTS.md","START.html","pipeline.py","test_pipeline.py","test_guards.py",
                             "package.json","package-lock.json","research/benchmark.md",
                             ".agents/skills/wildlife-edit/SKILL.md","research/styles/changes.csv")]
    for folder in ("orchestrator","docs"):
        files.extend(p for p in (root/folder).iterdir() if p.is_file() and not p.name.startswith(".")
                     and p.suffix in (".py",".md",".mjs",".html",".json"))
    index={p.relative_to(root).as_posix():digest(p) for p in sorted(files)}
    dest.mkdir(exist_ok=True,parents=True)
    archive=dest/("controls-"+stamp(index)[:16]+".zip")
    if not archive.exists():
        with ZipFile(archive,"x",ZIP_DEFLATED) as z:
            for name in index: z.write(root/name,name)
            z.writestr("SHA256.json",json.dumps(index,indent=2))
    with TemporaryDirectory() as temp,ZipFile(archive) as z:
        check(set(z.namelist())==set(index)|{"SHA256.json"} and json.loads(z.read("SHA256.json"))==index,
              "Sai danh mục backup")
        for name,value in index.items():
            path=Path(z.extract(name,temp))
            check(value==digest(path)==digest(root/name),"Sai bản khôi phục "+name)
    print(archive,len(index),"files restored and hash-checked")
    return archive

if __name__=="__main__":
    snapshot(Path(__file__).resolve().parents[1],Path("D:/main-pipeline/backups"))
