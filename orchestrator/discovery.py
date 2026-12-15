"""Read-only footage discovery for a specific production brief. No handoff writes."""
import json, re, subprocess
from pathlib import Path
from .handoff import check,safeid,valid_url,PROVIDERS
from .workspace import read,verify

def queries(plan,cfg):
    check(plan.get("episode")==cfg["episode"] and plan.get("scope")==cfg["scope"],"Sai tập hoặc phạm vi")
    jobs=[]
    seen=set()
    for shot in plan["needs"]:
        need=safeid(shot["need"])
        providers=shot.get("providers",cfg["providers"])
        check(providers and set(providers)<=set(cfg["providers"])<=set(PROVIDERS),"Sai kho")
        variants=shot["queries"]
        check("en" in variants and len(variants)>1,"Cần tiếng Anh và ít nhất một ngôn ngữ địa phương hoặc tên khoa học")
        for lang,terms in variants.items():
            check(re.fullmatch("[a-z]{2,3}(-[A-Za-z]{2,8})?",lang) and isinstance(terms,list) and terms,"Sai nhóm ngôn ngữ")
            for phrase in terms:
                term=" ".join(phrase.split())
                check(1<len(term)<=180 and not re.search(r"https?://|@|[=\\]",term),"Chỉ gửi từ khóa ngắn, không gửi URL hay hồ sơ")
                key=(need,term.casefold(),tuple(providers))
                if key in seen: continue
                jobs.append(dict(need=need,lang=lang,query=term,providers=providers))
                seen.add(key)
    check(jobs,"Chưa có cảnh cần tìm")
    return jobs

def collect(results):
    picked={}
    review=[]
    for group in results:
        if group["status"]!="candidates":
            review.append({k:v for k,v in group.items() if k!="hits"})
            continue
        vendor=group["provider"]
        check(vendor in PROVIDERS,"Sai kho kết quả")
        for hit in group["hits"]:
            valid_url(hit["url"],vendor)
            key=group["need"],vendor,hit["item_id"]
            row=picked.setdefault(key,dict(need=group["need"],provider=vendor,item_id=hit["item_id"],
                title=hit["title"],url=hit["url"],queries=[],status="unverified"))
            row["queries"].append([group["lang"],group["query"]])
    return dict(candidates=list(picked.values()),review=review)

def discover(d,cfg):
    check(cfg["stock"],"Chỉ tìm footage cho W và D")
    if (d/"project.json").exists(): verify(d,cfg)
    else: check(cfg["kind"]=="w" and cfg["scope"]=="episode","Cần mở đúng lượt sản xuất")
    f=d/"artifacts/stock-queries.json"
    check(f.is_file(),"Chưa có yêu cầu tìm nguồn của tập, không truy cập kho")
    jobs=queries(read(f),cfg)
    task=subprocess.run(["node",str(Path(__file__).with_name("stock-check.mjs")),"--discover"],
        input=json.dumps(jobs,ensure_ascii=False),encoding="utf-8",capture_output=True,errors="replace")
    check(task.returncode==0 and task.stdout.strip(),"CloakBrowser không hoàn tất, kiểm tra doctor")
    print(json.dumps(collect(json.loads(task.stdout.strip().splitlines()[-1])),ensure_ascii=False,indent=2))
