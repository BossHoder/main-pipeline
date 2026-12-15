"""Read-only style recommendations and planned shot checks."""
import json, csv
from pathlib import Path
from itertools import groupby
from statistics import median
from .handoff import rows, check

ROOT=Path(__file__).resolve().parents[1]

def source_overlaps(shots):
    used={}
    for row in shots:
        asset=row["asset_id"]
        if not asset or not row["source_in_ms"].isdigit():
            continue
        start=int(row["source_in_ms"])
        end=start+int(row["duration_ms"])
        for lo,hi,previous in used.setdefault(asset,[]):
            repeated=min(hi,end)-max(lo,start)
            if repeated>0:
                yield asset,previous,row["shot"],repeated
        used[asset].append((start,end,row["shot"]))

def lessons(kind):
    data=json.loads((ROOT/"orchestrator/wildlife.json").read_text(encoding="utf-8"))
    return {key:item for key,item in data.items() if kind in item}

def show_lesson(kind,key,version):
    check(kind in ("w","d"),"Bài dựng thiên nhiên chỉ dành cho W/D")
    available=lessons(kind)
    if key=="list":
        for name,item in available.items():
            print(name,"·",item["title"])
        return
    check(key in available,"Bài không có trong nhóm này. Xem --lesson list")
    item=available[key]
    source,start,end=item["sample"]
    def clock(t):
        return f"{t//60:02}:{t%60:02}"
    print(kind.upper(),f"v{version}",key,"·",item["title"])
    print("Mẫu ·",source,clock(start)+"–"+clock(end),"· docs/wildlife-study.md")
    for field,label in (("picture","Hình"),("sound","Tiếng"),(kind,"Áp dụng"),("review","Xem lại")):
        print(label,"·",item[field])
    if kind=="w":
        print("CapCut CLI · cắt thẳng, tiếng clip mặc định tắt. Ghi hòa cảnh và ducking động vào SPEC.md để xử lý riêng.")
    else:
        print("HyperFrames · dựng tay, căn lời thật. Ghi rõ phần quan sát và phần minh họa.")

def describe(folder,kind,lesson=None):
    book=json.loads((ROOT/"orchestrator/styles.json").read_text(encoding="utf-8"))
    rule=book[kind]
    if lesson is not None:
        return show_lesson(kind,lesson,rule.get("version",book["version"]))
    print(folder.name.upper(), "·", rule["name"], "· v"+str(rule.get("version",book["version"])))
    print(rule["principle"])
    if kind in ("w","d"):
        print("Bài theo cảnh · --lesson", " | ".join(lessons(kind)), "· .agents/skills/wildlife-edit/SKILL.md")
    for label,edit in rule["recipes"]:
        print("•",label,"·",edit)
    print("Mẫu MP4 · khoảng giữa hai lần đổi hình ước tính, không phải định mức shot")
    research=ROOT/"research/styles"
    if (research/"measures.csv").exists():
        with (research/"measures.csv").open(encoding="utf-8-sig") as f:
            measured={r["id"]:r for r in csv.DictReader(f)}
        notes=json.loads((research/"watch.json").read_text(encoding="utf-8"))
        for key in rule["local"]:
            data=measured[key]
            ref=notes[key]
            print(ref["channel"],"·",ref["title"],"·",data["median"],"s · giọng",data["speech_pct"]+"%","· research/styles/review.html#"+key)
    print("Cách kể")
    for label,edit in rule["options"]:
        print("-",label,"·",edit)
    print("Duyệt ·",rule["check"])
    with (ROOT/"research/styles/chapters.csv").open(encoding="utf-8-sig") as f:
        refs={r["url"].split("=")[-1]:r for r in csv.DictReader(f)}
    print("Tham khảo · trung vị phần giữa theo mốc chương, đơn vị giây")
    for code in rule["refs"]:
        r=refs[code]
        print(r["handle"],r["url"],r["median_inner_s"] or "chưa có mốc")
    shots=rows(folder,"artifacts/shots.csv")
    if not shots:
        print("Chưa có shot. Chỉ hiển thị hướng dựng, chưa đánh giá.")
        return
    seen=set()
    for i,r in enumerate(shots,2):
        name=r["shot"]
        check(name and name not in seen and r["chapter"],f"Thiếu mã hoặc trùng shot ở dòng {i}")
        seen.add(name)
        check(r["duration_ms"].isdigit() and int(r["duration_ms"])>0,f"Sai duration_ms ở {name}")
        absent=[field for field in ("action","cut_reason","sound") if not r[field]]
        if absent: print(name,"· cần bổ sung",", ".join(absent))
        if kind in ("w","d") and r["fact_id"] and not r["asset_id"]:
            print(name,"· có luận cứ nhưng chưa có hình")
    if kind in ("w","d"):
        for asset,first,second,ms in source_overlaps(shots):
            print(asset,"· trùng khoảng nguồn",first,"↔",second,"·",ms/1000,"s ở tốc độ 1× · kiểm tra mục đích lặp")
    print("Bảng shot dự kiến · chỉ cộng thời lượng, chưa trừ chồng hình hoặc cộng khoảng hở")
    for chapter,grp in groupby(shots,key=lambda r:r["chapter"]):
        block=list(grp)
        lengths=[int(r["duration_ms"]) for r in block]
        print(chapter,"·",len(block),"shot ·",sum(lengths)/1000,"s · trung vị",median(lengths)/1000,"s")
        # Compare the range directly, so a rounding boundary cannot hide a run.
        left=0
        for right in range(len(block)):
            while max(lengths[left:right+1])-min(lengths[left:right+1])>100:
                left+=1
            if right-left==4:
                print(block[left]["shot"],"→",block[right]["shot"],"· 5 shot đều ±0,1 s ·",rule["flag"])
        for asset,run in groupby(block,key=lambda r:r["asset_id"]):
            same=list(run)
            if asset and len(same)>=3:
                print(same[0]["shot"],"→",same[-1]["shot"],"· cùng nguồn",asset,"· rà góc nhìn và nội dung mới")
    print("Gợi ý rà thủ công. Không tự đổi timing.")
