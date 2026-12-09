# Locução: Kokoro TTS (offline), voz pf_dora. pip install kokoro-onnx soundfile
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
T="kokoro/"  # kokoro-v1.0.onnx + voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx, releases model-files-v1.0)
k=Kokoro(T+"kokoro-v1.0.onnx",T+"voices-v1.0.bin")
print([v for v in k.get_voices() if v[0] in "pe"] if hasattr(k,'get_voices') else '')
lines=[
 ("l1","Are you free on Friday?","en-us",0.92),
 ("l2","A aula começa com uma situação do dia a dia.","pt-br",0.95),
 ("l3","Você ensaia a resposta com a professora.","pt-br",0.95),
 ("l4","Em outra aula, você usa o que aprendeu numa situação nova.","pt-br",0.97),
 ("l5","Inglês ao vivo, em turmas de até quatro pessoas.","pt-br",0.95),
 ("l6","Quer saber os horários de fevereiro? Manda TURMA no Direct.","pt-br",0.95),
]
voice=sys.argv[1] if len(sys.argv)>1 else "pf_dora"
out={}
for n,t,l,sp in lines:
    a,sr=k.create(t,voice=voice,speed=sp,lang=l)
    # trim silence
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-240):idx[-1]+2400]
    sf.write(f"audio/voz24k_{n}.wav",a,sr)
    out[n]=round(len(a)/sr,2)
print(voice,sr,out)
