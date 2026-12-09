# Locução v2 — Kokoro TTS offline (pip install kokoro-onnx soundfile)
# Voz: mistura 75% pf_dora + 25% af_bella (mais jovem/brilhante), fala 1.06x;
# depois ffmpeg rubberband +1,2 semitom com formantes preservados (ver audio_mix.py / README).
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
T = sys.argv[1] if len(sys.argv) > 1 else "kokoro/"   # kokoro-v1.0.onnx + voices-v1.0.bin
k = Kokoro(T + "kokoro-v1.0.onnx", T + "voices-v1.0.bin")
VOICE = (0.75 * k.get_voice_style('pf_dora') + 0.25 * k.get_voice_style('af_bella')).astype(np.float32)
SEG = [  # id, texto, idioma
 ("a1", "Are you free on Friday?", "en-us"),
 ("a2", "Como você responderia?", "pt-br"),
 ("b1", "A aula começa assim: com uma situação do dia a dia.", "pt-br"),
 ("c1", "Aí você treina a resposta com a professora:", "pt-br"),
 ("c2", "Yes, I am!", "en-us"),
 ("d1", "E, em outra aula, você usa isso numa situação nova:", "pt-br"),
 ("d2", "I'm free on Saturday!", "en-us"),
 ("e1", "Inglês ao vivo, em turmas de até quatro pessoas. São oito aulas em quatro semanas.", "pt-br"),
 ("f1", "Quer saber os horários de fevereiro? Manda TURMA no Direct!", "pt-br"),
]
dur = {}
for n, t, l in SEG:
    a, sr = k.create(t, voice=VOICE, speed=1.06, lang=l)
    i = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, i[0] - 120):i[-1] + 1200]
    sf.write(f"audio/raw_{n}.wav", a, sr); dur[n] = round(len(a) / sr, 3)
json.dump(dur, open("audio/raw_dur.json", "w"), indent=1); print(dur)
