"""Measure stereo programme loudness. Cache the momentary trace locally."""
from .local_media import source, probe, IDS, CACHE
import subprocess as sp, json, re
from concurrent.futures import ThreadPoolExecutor
def meter(k):
    p=source(k)
    meta=probe(p)
    out=CACHE/(k+'.meter.json')
    if out.is_file() and json.loads(out.read_text())['source']==meta:
        return
    filt='ebur128'
    run=sp.run(['ffmpeg','-nostdin','-v','info','-nostats','-xerror','-i',str(p),'-vn','-af',filt,'-f','null','-'],stderr=sp.PIPE,check=True)
    txt=run.stderr.decode('utf-8','replace')
    trace=[float(m) if m!='nan' else None for m in re.findall(r'\bM:\s*(-?[0-9.]+|nan)',txt)]
    assert abs(len(trace)/10-meta['seconds'])<1,(k,len(trace))
    data=dict(source=meta,LUFS=float(re.findall(r'I:\s*(-?[0-9.]+) LUFS',txt)[-1]),LRA=float(re.findall(r'LRA:\s*([0-9.]+) LU',txt)[-1]),momentary=trace)
    out.write_text(json.dumps(data))
    print(k,data['LUFS'],data['LRA'],flush=True)
if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(meter,reversed(IDS)))
