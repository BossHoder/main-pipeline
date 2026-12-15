"""Local obligations supplement OM schema validation, without changing OM."""
from pathlib import Path
from . import handoff as h, timeline, coverage, quality
from .workspace import check,media,digest,read

def by_id(data,key):
    result={h.safeid(r[key]):r for r in data}
    check(len({k.lower() for k in result})==len(data),"Trùng mã "+key)
    return result

def timed(data):
    by_id(data,"id")
    last=0
    for r in data:
        check(last<=r["start_seconds"]<r["end_seconds"],"Sai trật tự hoặc khoảng thời gian "+r["id"])
        last=r["end_seconds"]
    return last

def story(d,cfg,scenes):
    kind=cfg["kind"]
    facts=by_id(h.rows(d,"artifacts/facts.csv"),"fact_id")
    for fact in facts.values():
        h.dated(fact["checked_on"])
        check(all(fact.values()) and fact["review"]=="OK" and fact["source_url"].startswith("https://"),"Fact chưa duyệt")
    voice=h.voice(d)
    check(voice and all(v["scene"] in scenes for v in voice),"Line trỏ sai scene")
    lines=by_id(voice,"line")
    shots=by_id(h.rows(d,"artifacts/shots.csv"),"shot")
    check(shots,"Thiếu shots")
    for shot,r in shots.items():
        check(r["start_line"] in lines and r["chapter"] and h.safeid(r["asset_id"]) and
              all(r[k] for k in ("action","cut_reason","sound")) and int(r["duration_ms"])>0
              and int(r["source_in_ms"] or 0)>=0,"Shot chưa đủ "+shot)
        int(r["offset_ms"])
        if r["fact_id"]: check(r["fact_id"] in facts,"Fact sai "+shot)
    if kind!="jp": check(any(r["fact_id"] for r in shots.values()),"Thiếu cảnh đối chiếu fact")
    files=["dialogue","shots","facts"]
    if kind=="jp":
        roles=by_id(h.rows(d,"artifacts/roles.csv"),"speaker")
        check(all(v["speaker"] in roles for v in voice) and all(all(r.values()) and r["result"]=="OK"
              for r in roles.values()),"Thiếu duyệt vai và phát âm")
        if cfg["scope"]=="pilot":
            check(len({v["speaker"] for v in voice})>=2 and 12<=len(shots)<=20,"Pilot JP cần 2 vai và 12–20 lượt hình")
        files.append("roles")
    if kind=="d":
        diagrams=by_id(h.rows(d,"artifacts/diagrams.csv"),"shot")
        check(diagrams,"Thiếu giải thích 2D")
        for k,r in diagrams.items():
            check(all(r.values()) and r["result"]=="OK" and r["fact_id"] in facts and k in shots and
                  shots[k]["fact_id"]==r["fact_id"] and r["return_shot"] in shots and
                  0<list(shots).index(k)<list(shots).index(r["return_shot"]),"Sai vòng chứng cứ "+k)
        files.append("diagrams")
    if kind=="w" and cfg["scope"]=="episode":
        needs=coverage.screen(d,True)
        for k,r in shots.items():
            check(k in needs and needs[k][0]==r["chapter"] and needs[k][2]*1000>=int(r["duration_ms"]),
                  "Kế hoạch chưa phủ "+k)
        files.append("supply")
    return [d/"artifacts"/(s+".csv") for s in files]

def inventory(d,cfg,manifest,scenes):
    root=media(d)
    voice=h.audit(d,cfg)
    rights=by_id(h.rows(d,"artifacts/rights.csv"),"asset_id")
    review=by_id(h.rows(d,"artifacts/clearance.csv"),"asset_id")
    assets=by_id(manifest["assets"],"id")
    sources=by_id(h.stock(d),"asset_id")
    check(sources.keys()<=assets.keys(),"Nguồn thiếu manifest")
    files=[d/"artifacts"/f for f in ("sources.csv","rights.csv","clearance.csv","speech-"+h.version(voice)+".csv")]
    for key,item in assets.items():
        check(item["scene_id"] in scenes and item["path"].startswith(("assets/","inbox/stock/","inbox/genmax/")),
              "Sai scene hoặc path "+key)
        f=h.local(root,item["path"])
        check(f.is_file() and f.stat().st_size and key in rights and key in review,"Thiếu tệp hoặc quyền "+key)
        r=rights[key]
        record=h.local(root/"inbox/licenses",r["license_record"])
        check(r["file"]==f.name and r["origin"] and r["review"]=="OK" and record.is_file() and record.stat().st_size,
              "Sai hồ sơ "+key)
        c=review[key]
        h.dated(c["checked_on"])
        check(all(c.values()) and c["project"]==cfg["episode"] and c["sha256"]==digest(f) and
              c["result"]=="OK" and c["scope"]=="commercial-youtube","Thiếu quyền đúng bản "+key)
        if key in sources:
            s=sources[key]
            check(item["path"]=="inbox/stock/"+s["file"] and r["origin"]==s["url"] and
                  s["provider"].lower() in cfg["providers"],"Sai liên kết nguồn "+key)
        files.extend((f,record))
    shots=by_id(h.rows(d,"artifacts/shots.csv"),"shot")
    check(all(s["asset_id"] in assets for s in shots.values()),"Shot thiếu tài sản")
    check(all("inbox/genmax/"+v["file"] in {a["path"] for a in assets.values()} for v in voice),"Thiếu quyền GenMax")
    if cfg["kind"]=="d":
        for r in h.rows(d,"artifacts/diagrams.csv"):
            a=assets[shots[r["shot"]]["asset_id"]]
            check(a["type"]=="animation" and "lemo" in a["source_tool"].lower() and
                  shots[r["return_shot"]]["asset_id"] in sources and any(s["asset_id"] in sources
                  for s in list(shots.values())[:list(shots).index(r["shot"])]),"Thiếu footage → Lemo → footage")
    return files

def get(d,stage,key):
    return read(d/("checkpoint_"+stage+".json"))["artifacts"][key]

def make_edl(d,cfg,edit):
    assets=by_id(get(d,"assets","asset_manifest")["assets"],"id")
    return timeline.build(d,cfg,edit,assets,h.audit(d,cfg))

def evidence(d,cfg,stage,obj):
    lo,hi=cfg["seconds"]
    files=[]
    if stage=="idea":
        check(lo<=obj["target_duration_seconds"]<=hi and obj["target_platform"]=="youtube","Brief sai phạm vi")
    if stage=="proposal":
        plan=obj["production_plan"]
        chosen=obj["selected_concept"]["concept_id"]
        check(plan.get("render_runtime")==cfg["runtime"] and plan["pipeline"]==cfg["pipeline"] and
              obj["cost_estimate"]["total_estimated_usd"]==0 and
              any(c["id"]==chosen and lo<=c["target_duration_seconds"]<=hi for c in obj["concept_options"]),
              "Proposal sai runtime, thời lượng hoặc vượt chi")
    if stage=="script":
        check(lo<=obj["total_duration_seconds"]<=hi and timed(obj["sections"])<=obj["total_duration_seconds"],
              "Sai thời lượng script")
    if stage=="scene_plan":
        check(lo<=timed(obj["scenes"])<=hi,"Sai thời lượng phân cảnh")
        files=story(d,cfg,by_id(obj["scenes"],"id"))
        files.append(d/"artifacts/SPEC.md")
    if stage=="assets":
        check(all(r.get("cost_usd",0)==0 for r in obj["assets"]),"Tài sản vượt trần chi mới")
        files=inventory(d,cfg,obj,by_id(get(d,"scene_plan","scene_plan")["scenes"],"id"))
    if stage=="edit":
        files=[timeline.save(d,make_edl(d,cfg,obj))]
        if cfg["runtime"]=="capcut-cli":
            files.append(files[0].with_suffix(".capcut.json"))
    if stage=="compose":
        edit=get(d,"edit","edit_decisions")
        edl=make_edl(d,cfg,edit)
        if cfg["runtime"]=="capcut-cli":
            from .capcut import receipt
            files.append(receipt(d,edl))
        files.extend(quality.final_review(d,cfg,media(d),edl,obj))
        if cfg["runtime"]=="hyperframes": files.extend(timeline.check_html(media(d),edl))
        files.extend(d/"artifacts"/n for n in ("REVIEW.md","render-log.txt"))
        cost=h.rows(d,"artifacts/cost.csv")
        check(cost and all(float(r["minutes"])>=0 and float(r["usd"])==0 for r in cost)
              and sum(float(r["minutes"]) for r in cost)>0,"Thiếu log giờ thực hoặc vượt ngân sách")
    if stage=="publish":
        check(cfg["scope"]=="episode","Không publish thử nghiệm")
        check(obj["entries"] and all(r["status"]=="published" and r.get("url","").startswith("https://")
              for r in obj["entries"]),"Chưa có bằng chứng đăng thật")
    return files
