"""Find candidate image changes, not exact edit points, in local 6 Hz proxies."""
from .local_media import IDS,CACHE,source,probe
import numpy as np, json, sys

def features(k):
    path=CACHE/(k+'.yuv')
    data=np.memmap(path,mode='r',dtype='u1').reshape(-1,13824)
    chunks=[]
    for i in range(0,len(data),400):
        a=data[i:i+400]
        y=a[:,:9216].reshape(-1,36,2,64,2).mean((2,4),dtype='f')
        uv=a[:,9216:].reshape(-1,2,36,64).astype('f')
        chunks.append(np.concatenate([y[:,None],uv],axis=1))
    return np.concatenate(chunks)
def delta(a,b):
    diff=np.abs(a-b)
    change=diff[:,0]+.55*(diff[:,1]+diff[:,2])
    return np.stack([change.mean((1,2)),(change>16).mean((1,2)),change[:,3:29,12:52].mean((1,2)),change[:,30:].mean((1,2))],axis=1)
def measure(k):
    x=features(k)
    vals=np.zeros((len(x),5),'f')
    for i in range(1,len(x),500):
        m=min(500,len(x)-i)
        vals[i:i+m,:4]=delta(x[i-1:i-1+m],x[i:i+m])
        j=max(2,i)
        end=min(i+m,len(x)-1)
        if end>j: vals[j:end,4]=delta(x[j-2:end-2],x[j+1:end+1])[:,0]
    return vals

def events(k,m,scale=1):
    # Compare each change to the motion on either side. Suppress short flashes.
    a,frac,center,bottom,outer=m.T
    jp=k in ('office','sale','paper','house','factory')
    graphic=k in ('whale','deep')
    ctx=np.median([np.roll(a,n) for n in [-3,-2,-1,1,2,3]],axis=0)
    good=(a>(9 if graphic else 19 if jp else 14)*scale)&(frac>(.14 if graphic else .4 if jp else .31)*scale)
    good&=(a>(ctx*1.55+3))&(outer>a*.6)
    if jp: good&=center>17*scale
    ids=np.flatnonzero(good)
    keep=[]
    for idx in ids:
        if keep and idx-keep[-1]<3:
            if a[idx]>a[keep[-1]]: keep[-1]=idx
        else: keep.append(idx)
    return np.array(keep,dtype=int)
def get(k):
    index=CACHE/(k+'.json')
    meta=json.loads(index.read_text())
    if meta!=probe(source(k)): raise ValueError(k+' changed')
    dest=CACHE/(k+'.changes.npy')
    if not dest.exists() or dest.stat().st_mtime_ns<index.stat().st_mtime_ns:
        np.save(dest,measure(k))
    return np.load(dest)
if __name__=='__main__':
    for k in sys.argv[1:] or IDS:
        if not (CACHE/(k+'.json')).exists():continue
        x=get(k)
        t=events(k,x)/6
        print(k,len(t),np.round(np.percentile(np.diff(t),[25,50,75]),1),np.round(t[t<65],1),'still',round((x[:,0]<1.5).mean(),2),flush=True)
