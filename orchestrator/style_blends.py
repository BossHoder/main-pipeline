"""Measure gradual transitions in the regional films at 6 fps."""
import numpy as np
from .local_media import CACHE
def blend(k,limit=None):
    raw=np.memmap(CACHE/(k+'.yuv'),mode='r',dtype='u1')
    n=min(limit or len(raw)//13824,len(raw)//13824)
    raw=raw[:n*13824].reshape(n,13824)
    scores=np.zeros((n,3),'f')
    for i in range(3,n-3,300):
        end=min(n-3,i+300)
        part=raw[i-3:end+3]
        y=part[:,:9216].reshape(-1,18,4,32,4).mean((2,4),dtype='f').reshape(len(part),-1)
        uv=part[:,9216:].reshape(-1,2,18,2,32,2).mean((3,5),dtype='f').reshape(len(part),-1)
        x=np.concatenate((y,uv*1.4),axis=1)
        pre=x[:-6]; mid=x[3:-3]; post=x[6:]
        diff=post-pre
        amp=np.sqrt(np.mean(diff**2,axis=1))
        residual=np.sqrt(np.mean((mid-.5*(pre+post))**2,axis=1))
        score=(amp-1.9*residual)
        scores[i:end]=np.stack((amp,residual,score),axis=1)
    return scores
def gradual(x,scale=1):
    a,b,s=x.T
    candidate=(s>5*scale)&(a>12*scale)&(b<.36*a)
    candidate[:6]=candidate[-6:]=False
    for j in range(1,7):
        candidate&=(s>=np.roll(s,j))&(s>np.roll(s,-j))
    return np.flatnonzero(candidate)
if __name__=='__main__':
    for k in ['river','forest']:
        x=blend(k,1080)
        t=gradual(x)
        print(k,[(round(i/6,1),int(x[i,2])) for i in t])
