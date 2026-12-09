# Locução v3 — Kokoro TTS offline (Apache-2.0; pip install kokoro-onnx soundfile)
# Voz pf_dora pura (sem mistura e sem alterar o tom). Cada cena é gerada numa fala contínua:
# os fonemas do inglês e do português são unidos e sintetizados de uma vez (sem emendas = sem "travadas").
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
T = sys.argv[1] if len(sys.argv) > 1 else "kokoro/"     # kokoro-v1.0.onnx + voices-v1.0.bin
k = Kokoro(T + "kokoro-v1.0.onnx", T + "voices-v1.0.bin")
SPEED = 1.12
SCENES = {
 "h": [("Are you free on Friday?", "en-us"), ("Como você responderia?", "pt-br")],
 "s1": [("A aula começa assim: com uma situação do dia a dia.", "pt-br")],
 "s2": [("Aí você treina com a professora:", "pt-br"), ("Yes, I am!", "en-us")],
 "s3": [("Em outra aula, você usa numa situação nova:", "pt-br"), ("I'm free on Saturday!", "en-us")],
 "s4": [("Inglês ao vivo, em turmas de três a quatro alunos. Oito aulas em quatro semanas, por duzentos e dezenove reais.", "pt-br")],
 "s5": [("Quer saber os horários de fevereiro? Manda TURMA no Direct!", "pt-br")],
}
info = {}
for name, parts in SCENES.items():
    ph = " ".join(k.tokenizer.phonemize(t, l) for t, l in parts)
    a, sr = k.create(ph, voice="pf_dora", speed=SPEED, is_phonemes=True, trim=False)
    # recorte suave: mantém 60 ms antes da 1ª sílaba e aplica fade-in de 15 ms (sem cortar o ataque)
    idx = np.where(np.abs(a) > 0.006)[0]; i0 = max(0, idx[0] - int(.06 * sr)); i1 = min(len(a), idx[-1] + int(.12 * sr))
    a = a[i0:i1].copy(); f = int(.015 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    sf.write(f"audio/raw_{name}.wav", a, sr)
    # pausas internas (para sincronizar a animação com cada parte da frase)
    env = np.convolve(np.abs(a), np.ones(int(.02 * sr)) / int(.02 * sr), 'same'); quiet = env < 0.004
    gaps, run = [], 0
    for j, q in enumerate(quiet):
        if q: run += 1
        else:
            if run > int(.09 * sr): gaps.append(round((j - run / 2) / sr, 3))
            run = 0
    info[name] = {"dur": round(len(a) / sr, 3), "pausas": gaps, "fonemas": ph}
json.dump(info, open("audio/locucao_info.json", "w"), ensure_ascii=False, indent=1)
for n, v in info.items(): print(n, v["dur"], v["pausas"])
