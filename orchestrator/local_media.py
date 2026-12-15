"""Local research proxies only, no network or project writes."""
from pathlib import Path
import json, subprocess as sp, sys, concurrent.futures as cf
ROOT=Path(__file__).resolve().parents[1]/'research/styles'
CACHE=ROOT/'.cache'
IDS=dict(river='i94Sd25s7gE',forest='IuGcj8ZS5Hw',chase='el4CQj-TCbA',hunt='vZnMcN1fz_4',sea='fTQBX172_n0',whale='6q9X9RT-_Dw',deep='R3_e98-GLkk',paper='W9P7inkrLmU',factory='OXt7fiwGm7M',house='28JQ6RAaEhY',office='AVsJf1c7t7U',sale='oQuEiqJXRbA')
def source(k):
    tag='Iguana vs Snakes' if k=='chase' else IDS[k]
    p,=(ROOT/'mp4').glob('*'+tag+'*.mp4')
    return p
def probe(p):
    tracks=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
    v=next(t for t in tracks if t['codec_type']=='video')
    a=next(t for t in tracks if t['codec_type']=='audio')
    return dict(size=p.stat().st_size,mtime=p.stat().st_mtime_ns,seconds=float(v['duration']),width=v['width'],height=v['height'],fps=v['r_frame_rate'],audio=a['codec_name'])
def decode(k,mode):
    p=source(k)
    meta=probe(p)
    out=CACHE/(k+'.yuv')
    index=CACHE/(k+'.json')
    if index.exists() and out.exists() and json.loads(index.read_text())==meta and abs(out.stat().st_size/13824/6-meta['seconds'])<.25:
        return
    index.unlink(missing_ok=True)
    accel={'cpu':['-threads','5'],'cuda':['-hwaccel','cuda','-hwaccel_output_format','cuda'],'qsv':['-hwaccel','qsv','-hwaccel_output_format','qsv']}[mode]
    scale={'cpu':'scale=128:72:flags=area','cuda':'scale_cuda=128:72:interp_algo=bilinear,hwdownload,format=nv12','qsv':'scale_qsv=w=128:h=72,hwdownload,format=nv12'}[mode]
    print('start',k,mode,flush=True)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-y',*accel,'-i',str(p),'-an','-filter_threads','2','-vf','fps=6,'+scale+',format=yuv420p','-f','rawvideo',str(out)]
    ret=sp.run(cmd)
    if ret.returncode and mode!='cpu':
        return decode(k,'cpu')
    ret.check_returncode()
    if abs(out.stat().st_size/13824/6-meta['seconds'])>.25:
        raise ValueError(k+' incomplete')
    index.write_text(json.dumps(meta))
    print('done',k,flush=True)
if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        list(pool.map(lambda k:decode(k,sys.argv[1]),sys.argv[3:] or IDS))
