"""Conservative same-picture runs. For review only, not a determination of origin."""
from .local_media import CACHE, ROOT
import numpy as np
from collections import defaultdict
from .style_review import write_table
def pairs(k):
    raw=np.memmap(CACHE/(k+'.yuv'),mode='r',dtype='u1').reshape(-1,13824)
    y=raw[:,:9216].reshape(-1,72,128)
    # Every sixth frame against older candidate frames in the same file.
    thumb=y.reshape(-1,4,18,4,32).mean((2,4),dtype='f').reshape(-1,16)
    keys=np.packbits(thumb>thumb.mean(1)[:,None],axis=1).copy().view('u2').ravel()
    index=defaultdict(list)
    for i,tag in enumerate(keys):
        index[tag].append(i)
    hits=[]
    for i in range(0,len(y)-24,6):
        if thumb[i].std()<9:continue
        pool=np.asarray(index[keys[i]])
        idx=pool[pool<i-360]
        if not len(idx):continue
        idx=idx[np.abs(thumb[idx]-thumb[i]).mean(1)<2.0]
        if not len(idx):continue
        score=np.zeros(len(idx))
        for j in [0,6,12,18,24]:
            v=np.abs(y[idx+j,::2,::2].astype('f')-y[i+j,::2,::2]).mean((1,2))
            score=np.maximum(score,v)
        if score.min()<4:
            hits.append((int(idx[score.argmin()]),i,float(score.min())))
    groups=[]
    for a,b,score in hits:
        if groups and b-groups[-1][2]<=6 and abs((b-a)-(groups[-1][1]-groups[-1][0]))<=2:
            groups[-1][2]=b
            groups[-1][3]=max(groups[-1][3],score)
        else:groups.append([a,b,b,score])
    return [dict(id=k,first_s=round(a/6,2),later_s=round(b/6,2),span_s=round((end-b)/6+4,1),max_luma_error=round(score,2)) for a,b,end,score in groups if end>b]
if __name__=='__main__':
    rows=pairs('river')+pairs('forest')
    from datetime import datetime, timezone
    import json
    if rows:
        write_table('repeats.csv',rows)
    else:
        (ROOT/'repeats.csv').write_text('id,first_s,later_s,span_s,max_luma_error\n',encoding='utf-8-sig')
    (ROOT/'repeats-run.json').write_text(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(),
        files=['river','forest'],candidates=len(rows))),encoding='utf-8')
    print(len(rows),'review candidates')
