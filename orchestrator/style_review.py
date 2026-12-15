"""Compile measured reference timings. Keeps all media on this machine."""
import csv, json, math
from urllib.parse import quote
import numpy as np
from .local_media import ROOT,CACHE,IDS,source
from .style_signals import get,events
from .style_blends import blend,gradual

CHAPTERS={r['url'].split('=')[-1]:[int(a) for a in r['starts_s'].split('|') if a] for r in csv.DictReader((ROOT/'chapters.csv').read_text(encoding='utf-8-sig').splitlines())}
def write_table(name,rows):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
def candidate(k):
    m=get(k)
    if k not in ('river','forest'):
        return 'abrupt',m,lambda scale:events(k,m,scale)/6
    dest=CACHE/(k+'.grad.npy')
    if not dest.exists() or dest.stat().st_mtime_ns<(CACHE/(k+'.json')).stat().st_mtime_ns:
        np.save(dest,blend(k))
    x=np.load(dest)
    return 'gradual',m,lambda scale:gradual(x,scale)/6
def pct(v):return round(float(np.mean(v)*100),1)
def summary(k):
    meta=json.loads((CACHE/(k+'.json')).read_text())
    au=json.loads((CACHE/(k+'.meter.json')).read_text())
    voice=np.load(CACHE/(k+'.voice.npz'))
    assert meta==au['source'] and meta['mtime']==voice['mtime'].item()
    pred=voice['prob']>.5
    level=np.array(au['momentary'],dtype=float)
    seconds=meta['seconds']
    typ,m,det=candidate(k)
    assert all(abs(v-seconds)<1 for v in [len(pred)*.032,len(m)/6,len(level)/10])
    t=det(1)
    def median(q):return round(float(np.median(np.diff(q))),2) if len(q)>1 else None
    def speech(a,b):return pct(pred[max(0,round(a/.032)):round(b/.032)])
    def lufs(a,b):
        sel=level[10*a:10*b]
        return round(float(np.nanmedian(sel)),1) if np.isfinite(sel).any() else None
    quartiles=np.percentile(np.diff(t),[25,50,75]).round(2).tolist()
    info=dict(id=k,youtube=IDS[k],seconds=round(seconds,3),size=f"{meta['width']}x{meta['height']}",fps=meta['fps'],frames=len(m),detector=typ,events=len(t),q25=quartiles[0],median=quartiles[1],q75=quartiles[2],first_60=median(t[t<60]),body=median(t[(t>=60)&(t<seconds-30)]),sensitive_median=median(det(.85)),strict_median=median(det(1.15)),speech_pct=pct(pred),lufs=au['LUFS'],lra=au['LRA'])
    chapters=[]
    for a in CHAPTERS.get(IDS[k],[])[1:]:
        if typ!='gradual':continue
        chapters.append(dict(id=k,start=a,speech_pct_5s_before_to_15s_after=speech(a-5,a+15),median_momentary_lufs=lufs(a-5,a+15)))
    blocks=[]
    for a in range(0,math.floor(seconds),30):
        b=min(math.ceil(seconds),a+30)
        blocks.append(dict(id=k,start=a,stop=min(b,info['seconds']),events=int(((t>=a)&(t<b)).sum()),speech_pct=speech(a,b),median_momentary_lufs=lufs(a,b)))
    return info,chapters,blocks,t.round(3).tolist()
def main():
    index=[]; windows=[]; chapters=[]; points=[]; entries=[]
    guide=json.loads((ROOT/'watch.json').read_text(encoding='utf-8'))
    for k in IDS:
        data,ch,blocks,t=summary(k)
        index.append(data); chapters.extend(ch); windows.extend(blocks)
        points.extend(dict(id=k,second=v) for v in t)
        entries.append(dict(**data,**guide[k],url='mp4/'+quote(source(k).name),segments=blocks,chapters=ch))
    write_table('measures.csv',index)
    write_table('windows.csv',windows)
    write_table('maps.csv',chapters)
    write_table('events.csv',points)
    page=(ROOT/'review.template.html').read_text(encoding='utf-8')
    (ROOT/'review.html').write_text(page.replace('@@ENTRIES@@',json.dumps(entries,ensure_ascii=False,allow_nan=False).replace('</','<\\/')),encoding='utf-8')
if __name__=='__main__':main()
