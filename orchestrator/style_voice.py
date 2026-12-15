"""Estimate speech activity locally with the Silero 6.3 ONNX sequence model."""
from .local_media import source,probe,IDS,CACHE
import subprocess as sp, numpy as np, onnxruntime as ort
from concurrent.futures import ThreadPoolExecutor
def voice(k):
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=opts.inter_op_num_threads=1
    model=CACHE/'silero_vad/data/silero_vad_16k_sequence.onnx'
    session=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider'])
    p=source(k)
    meta=probe(p)
    h=c=np.zeros((1,1,128),'f')
    carry=np.zeros(64,'f')
    probs=[]
    with sp.Popen(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(p),'-vn','-ac','1','-ar','16000','-f','f32le','-'],stdout=sp.PIPE) as proc:
        while data:=proc.stdout.read(512*512*4):
            pcm=np.frombuffer(data,'<f4')
            wave=np.concatenate((carry,pcm,np.zeros((-len(pcm))%512,'f')))
            batch=np.ascontiguousarray(np.lib.stride_tricks.sliding_window_view(wave,576)[::512])
            carry=wave[-64:]
            prob,h,c=session.run(['speech_probs','hn','cn'],dict(input=batch,h=h,c=c))
            probs.append(prob.reshape(-1))
    pred=np.concatenate(probs)
    if proc.returncode or abs(len(pred)*.032-meta['seconds'])>1: raise ValueError(k)
    np.savez_compressed(CACHE/(k+'.voice.npz'),mtime=meta['mtime'],prob=pred)
    print(k,round((pred>.5).mean()*100,2),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(voice,IDS))
