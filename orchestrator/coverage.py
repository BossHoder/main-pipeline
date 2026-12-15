"""Screening only. A preview is never an asset clearance."""
from collections import defaultdict
from fractions import Fraction
from .handoff import check,rows,safeid,valid_url,PROVIDERS

def union(intervals):
    end=total=0
    for a,b in sorted(intervals):
        check(0<=a<b,"Khoảng nguồn không hợp lệ")
        total+=max(0,b-max(a,end))
        end=max(end,b)
    return total

def screen(d,full=False):
    table=rows(d,"artifacts/supply.csv")
    needs={}
    covered=set()
    groups={}
    inventory=defaultdict(lambda:defaultdict(list))
    owners=defaultdict(list)
    minutes=0
    for r in table:
        key=safeid(r["need"])
        chapter=safeid(r["chapter"])
        priority=r["priority"]
        seconds=Fraction(r["seconds"])
        required=(chapter,priority,seconds)
        check(priority in ("must","flex") and seconds>0 and needs.setdefault(key,required)==required,
              "Yêu cầu không nhất quán "+key)
        cost=Fraction(r["minutes"])
        check(cost>=0,"Sai phút tìm nguồn")
        minutes+=cost
        if r["review"]!="OK": continue
        vendor=r["provider"].lower()
        check(vendor in PROVIDERS and all(r[k] for k in ("species","region","season","behaviour","evidence",
              "origin_group","item_id")),"Thiếu chứng cứ "+key)
        valid_url(r["url"],vendor)
        if r["backup_url"]:
            valid_url(r["backup_url"])
            check(r["backup_url"]!=r["url"],"Trùng dự phòng "+key)
        a,b=int(r["in_ms"]),int(r["out_ms"])
        group=r["origin_group"]
        check(0<=a<b and groups.setdefault((vendor,r["item_id"]),group)==group and
              groups.setdefault(r["url"],group)==group,"Khoảng nguồn hoặc nhóm trùng sai "+key)
        for ch,x,y in owners[group]:
            check(ch==chapter or min(b,y)<=max(a,x),"Trùng nguồn giữa chương "+group)
        owners[group].append((chapter,a,b))
        inventory[chapter][group].append((a,b))
        if b-a>=seconds*1000 and (priority=="flex" or r["backup_url"]): covered.add(key)
    missing={k for k,(_,p,_) in needs.items() if p=="must"}-covered
    ratios={}
    for chapter in sorted({ch for ch,_,_ in needs.values()}):
        total=sum(n for ch,_,n in needs.values() if ch==chapter)
        unique=sum(union(items) for items in inventory[chapter].values())
        ratios[chapter]=unique/(total*1000)
        print(chapter,f"{unique/1000:g} s độc nhất / {float(total):g} s · {float(ratios[chapter]):.3f}×")
    print(len(needs),"yêu cầu ·",len(covered),"đủ cảnh ·",float(minutes),"phút tìm · thiếu bắt buộc",sorted(missing))
    check(len(needs)>=20 and any(p=="must" for _,p,_ in needs.values()) and not missing and minutes>0,
          "Chưa qua thử nguồn W với 20 yêu cầu, cảnh bắt buộc và dự phòng")
    if full:
        check(all(v>=Fraction(6,5) for v in ratios.values()),"Chưa đủ 1,2× theo từng chương")
        check(all(any(r["need"]==k and r["review"]=="OK" for r in table) for k in needs),
              "Còn yêu cầu chưa có phương án đã xem")
    return needs
