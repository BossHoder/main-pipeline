"""Validated checkpoint adapter. OM handles schema, stage order and history only."""
import sys, os, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from orchestrator import gates
from orchestrator.handoff import local
from orchestrator.workspace import check,read,fixed,digest,stamp,verify,media,writer,setup_media

def hashes(d,paths):
    roots=[p.resolve() for p in (d,media(d))]
    result={}
    for p in set(paths):
        p=Path(p).resolve()
        check(any(p.is_relative_to(root) for root in roots) and p.is_file() and p.stat().st_size,"Thiếu bằng chứng "+str(p))
        result[str(p)]=digest(p)
    return result

def approval(record,required,revision,scope,waiting):
    if not required and record is None: return False
    check(isinstance(record,dict) and record.get("decision")=="approved" and record.get("by")=="owner"
          and record.get("scope")==scope and record.get("version")==revision and record.get("budget_usd")==0
          and isinstance(record.get("ref"),str) and len(record["ref"].strip())>=8
          and record["ref"].strip().lower() not in ("rejected","declined","pending","awaiting_human"),
          "Thiếu duyệt rõ ràng, đúng người, phiên bản, phạm vi và ngân sách")
    check(waiting==revision,"Chưa trình bản này để duyệt")
    return True

def run(root,mode,ident,profile,title,cfg):
    os.environ["OPENMONTAGE_PROJECTS_DIR"]=root
    sys.path.insert(0,os.getcwd())
    from lib.checkpoint import (init_project,get_pipeline_stages,write_checkpoint,read_checkpoint,
        _stage_requires_approval,CANONICAL_STAGE_ARTIFACTS,_validate_artifacts_for_stage)
    root=Path(root)
    d=root/ident
    check(profile==cfg["pipeline"] and ident==d.name,"Sai danh tính tập")
    if mode=="start":
        check(title.strip() and not (d/"project.json").exists(),"Thiếu tiêu đề hoặc đã mở")
        setup_media(Path(cfg["media"]),cfg["kind"])
        fixed(d/"contract.json",json.dumps(cfg,ensure_ascii=False,indent=2))
        init_project(ident,title=title,pipeline_type=profile,pipeline_dir=root)
    opened=(d/"project.json").is_file()
    check(opened or not any(d.glob("checkpoint_*.json")),"Mất project.json, cần phục hồi")
    if opened: verify(d,cfg)
    stages=get_pipeline_stages(profile)
    parent=stamp([cfg,digest(d/"project.json") if opened else None,digest(Path("pipeline_defs")/(profile+".yaml"))])
    stale=None
    current=None
    delivery=False
    for stage in stages:
        current=stage
        cp=read_checkpoint(root,ident,stage)
        if not cp or cp["status"]!="completed": break
        meta=cp.get("metadata",{})
        try:
            check(meta.get("parent")==parent and cp["pipeline_type"]==profile and cp["stage"]==stage,
                  "Đổi phiên bản bước trước hoặc manifest")
            check(meta["payload"]==stamp(cp["artifacts"]),"Checkpoint bị sửa")
            check(meta.get("inputs") and meta["inputs"]==hashes(d,meta["inputs"]),"Đầu vào đã đổi, cần duyệt lại")
            if _stage_requires_approval(profile,stage) or stage=="compose":
                check(cp["human_approved"],"Thiếu duyệt")
                approval(meta.get("approval"),True,meta["revision"],cfg["episode"]+"/"+cfg["scope"]+"/"+stage,meta["waiting"])
        except (ValueError,KeyError,OSError) as e:
            stale=str(e)
            break
        parent=digest(d/("checkpoint_"+stage+".json"))
        if stage=="compose": delivery=True
    else: current=None
    if mode=="checkpoint":
        check(opened and current,"Chưa mở hoặc hết bước")
        note=json.load(sys.stdin)
        stage=current
        check(note["stage"]==stage,"Sai bước, cần "+stage)
        status=note["status"]
        check(status in ("awaiting_human","completed","in_progress","failed"),"Sai trạng thái")
        key=CANONICAL_STAGE_ARTIFACTS[stage]
        pending=status in ("in_progress","failed")
        files=note.get("files",{})
        check(isinstance(files,dict) and (set(files)=={key} or (pending and not files)),"Sai khóa tài liệu "+key)
        paths=[local(d,s) for s in files.values()]
        check(all(p.is_relative_to((d/"artifacts").resolve()) for p in paths),"Hồ sơ cần ở artifacts")
        payload={k:read(p) for k,p in zip(files,paths)}
        _validate_artifacts_for_stage(stage,status,payload)
        mandatory=bool(_stage_requires_approval(profile,stage)) or stage=="compose"
        if not pending: paths+=gates.evidence(d,cfg,stage,payload[key])
        inputs=hashes(d,paths)
        content=inputs.copy()
        if stage=="proposal" and not pending:
            obj=dict(payload[key])
            decision=obj.pop("approval")
            check(decision.get("approved_budget_usd",0)==0,"Vượt phạm vi chi")
            content[str(paths[0])]=stamp(obj)
        revision=stamp([parent,stage,content])
        scope=cfg["episode"]+"/"+cfg["scope"]+"/"+stage
        record=note.get("approval")
        waiting=cp.get("metadata",{}).get("revision") if cp and cp["status"]=="awaiting_human" else None
        approved=False
        if status=="completed":
            approved=approval(record,mandatory,revision,scope,waiting)
        else: check(record is None,"Không ghi duyệt khi đang chờ")
        meta=dict(approval=record,scope=scope,revision=revision,parent=parent,files=files,inputs=inputs,
                  waiting=waiting,payload=stamp(payload))
        write_checkpoint(root,ident,stage,status,payload,pipeline_type=profile,
                         human_approved=approved,human_approval_required=mandatory,metadata=meta)
        if status=="completed":
            return run(str(root),"plan",ident,profile,title,cfg)
        cp=read_checkpoint(root,ident,stage)
        stale=None
    if delivery and cfg["scope"]!="episode": current=None
    status=cp["status"] if current and cp and not stale else None
    extra={}
    if cfg["runtime"]=="capcut-cli":
        extra.update(export_by=cfg["export_by"],export_app=cfg["export_app"])
        if current=="compose" and not stale:
            from orchestrator.capcut import handoff
            extra["capcut"]=handoff(d)
    print(json.dumps(dict(id=cfg["episode"],scope=cfg["scope"],pipeline=profile,runtime=cfg["runtime"],**extra,
        stages=stages,next=current,status=status,stale=stale,delivery="episode" if delivery and cfg["scope"]=="episode"
        else "test-only" if delivery else "blocked",
        review=({k:cp["metadata"][k] for k in ("scope","revision")} if status=="awaiting_human" else None)),
        ensure_ascii=False))

if __name__=="__main__":
    from contextlib import nullcontext
    try:
        root,mode,ident,profile,title,encoded=sys.argv[1:]
        with writer(Path(root)/ident) if mode in ("start","checkpoint") else nullcontext():
            run(root,mode,ident,profile,title,json.loads(encoded))
    except Exception as e:
        print("STOP",type(e).__name__,str(e)[:600],file=sys.stderr)
        sys.exit(1)
