"""Refresh public channel samples. Only sends API key to YouTube Data API."""
import argparse, datetime as dt, os, re, urllib.request, urllib.parse, urllib.error
from pathlib import Path
import json, statistics as stats
ROOT = Path(__file__).resolve().parents[1]

def key():
    k = os.getenv("YOUTUBE_API_V3")
    if not k and (ROOT/".env").is_file():
        for line in (ROOT/".env").read_text(encoding="utf-8-sig").splitlines():
            name, _, val = line.partition("=")
            if name.strip()=="YOUTUBE_API_V3":
                k = val.strip().strip("\"'")
    return k

def call(endpoint, **params):
    url="https://www.googleapis.com/youtube/v3/"+endpoint+"?"+urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"X-Goog-Api-Key":key()}),timeout=25) as f:
            return json.load(f).get("items",[])
    except urllib.error.HTTPError as e:
        try: reason=json.loads(e.read())["error"]["errors"][0]["reason"]
        except (ValueError,KeyError,IndexError): reason="HTTP error"
        raise ValueError(f"{endpoint} {e.code} {reason}") from None

def duration(iso):
    m=re.fullmatch(r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",iso)
    return sum(int(x or 0)*unit for x,unit in zip(m.groups(),[86400,3600,60,1])) if m else 0

def sample(handle,n):
    ch=call("channels",forHandle=handle,part="snippet,contentDetails")
    if not ch: raise ValueError("Không tìm thấy kênh")
    ch=ch[0]
    uploads=ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items=call("playlistItems",part="contentDetails",playlistId=uploads,maxResults=n)
    ids=",".join(it["contentDetails"]["videoId"] for it in items)
    if not ids: raise ValueError("Không có video")
    data=call("videos",part="snippet,contentDetails,statistics",id=ids)
    rows=[]
    for it in data:
        s=it["snippet"]
        if s["channelId"]!=ch["id"] or s["liveBroadcastContent"]!="none": continue
        rows.append(dict(title=s["title"],published=s["publishedAt"],seconds=duration(it["contentDetails"]["duration"]),
                         views=int(it["statistics"]["viewCount"]) if "viewCount" in it["statistics"] else None,
                         url="https://www.youtube.com/watch?v="+it["id"]))
    now=dt.datetime.now(dt.timezone.utc)
    out=ROOT/"research"/"youtube"/now.strftime("%Y%m%d-%H%M%S")
    out.mkdir(exist_ok=True,parents=True)
    (out/(ch["id"]+".json")).write_text(json.dumps(dict(handle=handle,channel=ch['snippet']['title'],retrieved=now.isoformat(),videos=rows),ensure_ascii=False,indent=2),encoding="utf-8")
    long=[r for r in rows if r["seconds"]>=600 and r["views"] is not None]
    print(handle, ch["snippet"]["title"],len(long),"/",len(rows),">=10 min")
    if long:
        print("median min",round(stats.median(r["seconds"] for r in long)/60,1),"views",stats.median(r["views"] for r in long))
        for r in sorted(long,key=lambda r:-r["views"])[:4]:
            print(r["published"][:10], r["views"],round(r["seconds"]/60,1),r["title"],r["url"])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("handles",nargs="*",default=["WildMeridianDocs","ApexmorphOfficial","taninnojinsei","zabukato","komanotobira"])
    p.add_argument("--limit",type=int,choices=range(1,51),default=30)
    args=p.parse_args()
    if not key(): p.error("Thiếu YOUTUBE_API_V3")
    failed=False
    for handle in args.handles:
        try: sample(handle,args.limit)
        except (OSError,ValueError,KeyError) as err:
            print(handle,str(err) if isinstance(err,ValueError) else type(err).__name__)
            failed=True
    raise SystemExit(int(failed))
