"""Trilha original, efeitos sonoros originais e mix com a locução.
Tudo sintetizado aqui (sem samples de terceiros). Gera:
  audio/trilha.wav, audio/sfx.wav, audio/voz.wav, audio/mix_pre.wav (antes da normalização final)
Uso: python3 audio_mix.py
"""
import wave, numpy as np

SR = 48000
DUR = 24.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

# ---------- utilidades ----------
def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a

def write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1: x = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)):  # curto o bastante para laço simples
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y

def fft_conv(x, ir):
    n = len(x) + len(ir) - 1; nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]

def make_ir(sec=1.1, tone=0.0004):
    n = int(SR * sec); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t / (sec / 5.5))
    ir = np.convolve(ir, np.ones(6) / 6, 'same')  # escurece
    ir[:int(0.012 * SR)] = 0
    return ir / np.sqrt(np.sum(ir ** 2)) * 0.9

def place(buf, sig, t):
    i = int(t * SR); j = min(N, i + len(sig))
    if j > i: buf[i:j] += sig[:j - i]

def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)

# ---------- trilha original: Ré maior, 96 BPM ----------
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT  # 2,5 s
# acordes (MIDI) por compasso: D, Bm, G, A, D, Bm, G, A, G, D(final)
CH = {
    'D':  [50, 57, 62, 66, 69, 73, 76],   # Dmaj9 voicing
    'Bm': [47, 54, 59, 62, 66, 69, 73],   # Bm9
    'G':  [43, 50, 55, 59, 62, 66, 69],   # Gmaj9
    'A':  [45, 52, 57, 61, 64, 66, 71],   # A6/9
}
PROG = ['D', 'Bm', 'G', 'A', 'D', 'Bm', 'G', 'A', 'G', 'D']

pad = np.zeros(N); pluck = np.zeros(N); bass = np.zeros(N); drums = np.zeros(N)

def pad_note(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * d * t + rng.uniform(0, 6)) for d in (0.996, 1.0, 1.004)) / 3
    s += 0.18 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 0.45) * np.minimum(1, (dur - t) / 0.6).clip(0, 1)
    return s * env

def pluck_note(f, vel=1.0, tau=0.38):
    n = int(1.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.12) \
        + 0.08 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.06)
    env = np.minimum(1, t / 0.004) * np.exp(-t / tau)
    return s * env * vel

def bass_note(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.tanh(1.4 * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)))
    env = np.minimum(1, t / 0.015) * np.exp(-t / 1.1) * np.minimum(1, (dur - t) / 0.08).clip(0, 1)
    return s * env

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 46 + 70 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)

def hat():
    n = int(0.06 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - onepole_lp(x, 6000)
    return x * np.exp(-t / 0.012)

KICK = kick()
for b, name in enumerate(PROG):
    t0 = b * BAR
    if t0 >= DUR: break
    notes = CH[name]
    last = (b == len(PROG) - 1)
    dur = (DUR - t0) if last else BAR + 0.5
    for m in notes[1:5]:
        place(pad, pad_note(midi(m), dur), t0)
    # baixo: tempos 1 e 3
    root = midi(notes[0] - 12 if notes[0] > 45 else notes[0])
    if last:
        place(bass, bass_note(root, DUR - t0), t0)
    else:
        place(bass, bass_note(root, 2 * BEAT), t0); place(bass, bass_note(root, 2 * BEAT), t0 + 2 * BEAT)
    # arpejo em colcheias (para antes do acorde final)
    if not last:
        arp = [notes[2], notes[3], notes[4], notes[5], notes[6], notes[5], notes[4], notes[3]]
        for k, m in enumerate(arp):
            tt = t0 + k * BEAT / 2
            vel = (0.95 if k % 2 == 0 else 0.7) * rng.uniform(0.9, 1.05)
            place(pluck, pluck_note(midi(m + 12), vel), tt)
    else:
        for k, m in enumerate([notes[2], notes[3], notes[4], notes[6]]):  # acorde final dedilhado
            place(pluck, pluck_note(midi(m + 12), 0.8, tau=0.9), t0 + k * 0.06)
    # bateria leve a partir do 2º compasso; pausa no fechamento
    if 1 <= b <= 8:
        for beat in (0, 2):
            place(drums, KICK * 0.9, t0 + beat * BEAT)
        if b >= 2:
            for e in range(4):
                place(drums, hat() * 0.35, t0 + (e + 0.5) * BEAT)

IR = make_ir()
pad_w = 0.55 * pad + 0.45 * fft_conv(pad, IR)
pluck_l = onepole_lp(pluck, 3800)
pluck_w = 0.7 * pluck_l + 0.5 * fft_conv(pluck_l, IR)
bass_l = onepole_lp(bass, 400)
music = 0.16 * pad_w + 0.22 * pluck_w + 0.30 * bass_l + 0.22 * drums
# fade final
t = np.arange(N) / SR
music *= np.clip((DUR - t) / 1.2, 0, 1) ** 1.5

# ---------- efeitos sonoros originais ----------
sfx = np.zeros(N)
def bell(f, dur=1.4, amp=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    parts = [(1.0, 1.0, 0.9), (2.0, 0.35, 0.45), (2.76, 0.22, 0.25), (5.4, 0.08, 0.1)]
    s = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / d) for r, a, d in parts)
    return amp * s * np.minimum(1, tt / 0.002)

def whoosh(dur=0.28):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n); x = onepole_lp(x, 2500) - onepole_lp(x, 500)
    return x * np.sin(np.pi * tt / dur) ** 2

# 1) toque de abertura (Lá 6) — leve, não mascara a primeira palavra
place(sfx, bell(midi(81), amp=0.5), 0.0)
# 2) troca sexta → sábado: deslize + dois toques ascendentes (Fá#6 → Lá6)
place(sfx, whoosh() * 0.35, 9.80)
place(sfx, bell(midi(78), amp=0.42), 9.88)
place(sfx, bell(midi(81), amp=0.48), 9.99)
sfx = 0.7 * sfx + 0.3 * fft_conv(sfx, IR)

# ---------- locução ----------
VOICE_AT = [0.12, 2.52, 5.80, 9.92, 14.70, 19.24]
voice = np.zeros(N)
for i, at in enumerate(VOICE_AT, 1):
    place(voice, read_wav(f'audio/voz_l{i}.wav'), at)
# EQ simples: corta graves (HPF) e leve presença
voice = voice - onepole_lp(voice, 90)
voice = voice + 0.25 * (voice - onepole_lp(voice, 2800))
voice *= 10 ** ((-17.5 - rms_db(voice[np.abs(voice) > 1e-4])) / 20)
voice_w = voice + 0.06 * fft_conv(voice, make_ir(0.6))  # ambiência sutil

# ---------- ducking da trilha sob a voz ----------
env = np.abs(voice)
win = int(0.03 * SR); env = np.convolve(env, np.ones(win) / win, 'same')
active = (env > 0.004).astype(float)
# ataque 80 ms, release 350 ms
g = np.empty(N); s = 0.0
aa = np.exp(-1 / (0.08 * SR)); ar = np.exp(-1 / (0.35 * SR))
for i in range(N):
    c = aa if active[i] > s else ar
    s = c * s + (1 - c) * active[i]; g[i] = s
duck = 1 - 0.55 * g            # ≈ −7 dB com voz
music_d = music * duck

# níveis: trilha sem voz ~ −27 dB RMS
music_d *= 10 ** ((-27 - rms_db(music)) / 20)
sfx *= 10 ** ((-12 - 20 * np.log10(np.max(np.abs(sfx)) + 1e-9)) / 20)  # pico −12 dBFS

mix = voice_w + music_d + sfx
# estéreo leve: trilha um pouco aberta
L = voice_w + music_d * 1.0 + sfx * 0.95
R = voice_w + np.roll(music_d, int(0.012 * SR)) * 0.97 + sfx * 1.0
st = np.stack([L, R], 1)
st /= max(1.0, np.max(np.abs(st)) / 0.89)

write_wav('audio/trilha.wav', music_d / max(1e-9, np.max(np.abs(music_d))) * 0.8)
write_wav('audio/sfx.wav', sfx / max(1e-9, np.max(np.abs(sfx))) * 0.8)
write_wav('audio/voz.wav', voice_w / max(1e-9, np.max(np.abs(voice_w))) * 0.9)
write_wav('audio/mix_pre.wav', st)
print('ok', 'voz', round(rms_db(voice[np.abs(voice) > 1e-4]), 1), 'trilha', round(rms_db(music_d), 1))
