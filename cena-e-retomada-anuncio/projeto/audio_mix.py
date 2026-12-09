"""v3 — Trilha original (120 BPM), efeitos sincronizados e mix com a locução.
Tudo sintetizado aqui (sem samples de terceiros).
Entrada: audio/voz_*.wav (48 kHz mono, de tts_locucao.py + rubberband)
Saída:   audio/trilha.wav, audio/sfx.wav, audio/voz.wav, audio/mix_pre.wav
"""
import wave, json, subprocess, numpy as np

SR = 48000; DUR = 23.0; N = int(SR * DUR)
rng = np.random.default_rng(11)

# ---------- locução: início de cada fala (s) — a animação (index.html) segue estes tempos ----------
VOICE_AT = {'h': 0.05, 's1': 2.62, 's2': 5.70, 's3': 8.30, 's4': 12.10, 's5': 18.55}

def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a.astype(np.float64)

def write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1: x = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_var(x, fc_arr):  # passa-baixa com corte variável no tempo
    a = np.exp(-2 * np.pi * fc_arr / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def fft_conv(x, ir):
    n = len(x) + len(ir) - 1; nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
def make_ir(sec=1.0):
    n = int(SR * sec); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t / (sec / 5.5)); ir = np.convolve(ir, np.ones(5) / 5, 'same')
    ir[:int(.01 * SR)] = 0; return ir / np.sqrt(np.sum(ir ** 2)) * .9
def place(buf, sig, t, g=1.0):
    i = int(round(t * SR));
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    if j > i: buf[i:j] += g * sig[:j - i]
def env_t(n): return np.arange(n) / SR
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)

# =========================== TRILHA (120 BPM, Ré maior) ===========================
BPM = 120; ST = 60 / BPM / 4; BAR = 16 * ST      # compasso = 2 s
CH = {'D': [38, 62, 66, 69, 73, 74], 'Bm': [35, 62, 66, 69, 71, 73], 'G': [31, 62, 66, 67, 71, 74], 'A': [33, 61, 64, 69, 71, 73]}
PROG = ['D', 'Bm', 'G', 'A']
LEAD = [78, None, 81, None, 83, 81, None, 78, 76, None, 74, None, 76, None, None, None]   # motivo em colcheias (2 compassos)

def kick():
    t = env_t(int(.32 * SR)); f = 47 + 95 * np.exp(-t / .028)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13) + .12 * rng.standard_normal(len(t)) * np.exp(-t / .003)
def clap():
    t = env_t(int(.3 * SR)); x = hp(lp(rng.standard_normal(len(t)), 5000), 900); e = np.zeros(len(t))
    for d in (0, .01, .021): e += (t >= d) * np.exp(-np.clip(t - d, 0, None) / (.007 if d < .02 else .09))
    return x * e
def hat(dec=.02):
    t = env_t(int(.12 * SR)); return hp(rng.standard_normal(len(t)), 7500) * np.exp(-t / dec)
def crash(dur=1.0):
    t = env_t(int(dur * SR)); x = hp(lp(rng.standard_normal(len(t)), 11000), 4000); return x * np.exp(-t / .28) * np.minimum(1, t / .005)
def marimba(f, vel=1., dec=.25):
    t = env_t(int(.9 * SR))
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .025) + .1 * np.sin(2 * np.pi * 2 * f * t)
    return s * np.minimum(1, t / .002) * np.exp(-t / dec) * vel
def bellv(f, vel=1., dec=.5):
    t = env_t(int(1.2 * SR))
    s = np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t / .15))
    return s * np.minimum(1, t / .003) * np.exp(-t / dec) * vel
def stab(freqs, dur=.1):
    t = env_t(int(.3 * SR)); s = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t) for f in freqs) / len(freqs)
    return s * np.minimum(1, t / .003) * np.exp(-t / dur)
def bassn(f, dur):
    t = env_t(int(dur * SR)); s = np.tanh(1.9 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)))
    return s * np.minimum(1, t / .005) * np.exp(-t / .2) * np.clip((dur - t) / .02, 0, 1)
def padn(freqs, dur):
    t = env_t(int(dur * SR))
    s = sum(np.sin(2 * np.pi * f * d * t + rng.uniform(0, 6)) for f in freqs for d in (.996, 1.004)) / (2 * len(freqs))
    return s * np.minimum(1, t / .2) * np.clip((dur - t) / .3, 0, 1)

with open('index_times.json') as fh: TT = json.load(fh)   # tempos da animação (exportados do index.html)
drums = np.zeros(N); kicks = np.zeros(N); keys = np.zeros(N); bass = np.zeros(N); pad = np.zeros(N); lead = np.zeros(N)
KICK, CLAP = kick(), clap(); kick_times = []
END_HIT = 22.0
BREAKS = [(TT['wipeB'] - .5, TT['wipeB']), (TT['irisC'] - .3, TT['irisC'])]   # respiros antes das viradas
for b in range(int(np.ceil(END_HIT / BAR))):
    t0 = b * BAR; c = CH[PROG[b % 4]]
    for s in range(16):
        tt = t0 + s * ST
        if tt >= END_HIT - .01: break
        brk = any(a <= tt < z for a, z in BREAKS)
        if not brk:
            if s in (0, 6, 8) or (s == 14 and b % 2): place(kicks, KICK, tt, 1. if s in (0, 8) else .6); kick_times.append(tt)
            if s in (4, 12): place(drums, CLAP, tt, .5)
            place(drums, hat(.05 if s == 14 else .02), tt, (.12 if s % 4 == 2 else .06) if s % 2 == 0 else .035)
            if s in (0, 3, 6, 8, 10, 13): place(bass, bassn(midi(c[0] + (12 if s in (6, 13) else 0)), ST * 2), tt, .9)
            if s in (2, 6, 10, 14): place(keys, stab([midi(x) for x in c[1:4]]), tt, .3)
        if s % 2 == 0:
            seq = [c[1], c[2], c[3], c[4], c[5], c[4], c[3], c[2]]
            place(keys, marimba(midi(seq[s // 2] + 12), .85 if s % 4 == 0 else .6), tt)
        ln = LEAD[(b % 2) * 8 + s // 2] if s % 2 == 0 else None
        if ln and b >= 1 and not brk: place(lead, bellv(midi(ln), .6), tt)
    place(pad, padn([midi(x) for x in c[1:5]], BAR + .3), t0)
fin = CH['D']
place(kicks, KICK, END_HIT, 1.); place(drums, CLAP, END_HIT, .45); place(drums, crash(), END_HIT, .18)
place(bass, bassn(midi(fin[0]), 1.0), END_HIT)
place(keys, sum(marimba(midi(x + 12), .8, .6) for x in fin[1:5]) / 2, END_HIT)
place(lead, bellv(midi(86), .7, .8), END_HIT)
place(pad, padn([midi(x) for x in fin[1:5]], 1.0), END_HIT)
for x in (TT['toScene'], TT['wipeB'] + .12, TT['irisC']): place(drums, crash(), x, .14)

IR = make_ir()
t = np.arange(N) / SR
pump = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); j = min(N, i + int(.28 * SR)); pump[i:j] = np.minimum(pump[i:j], 1 - .38 * np.exp(-env_t(j - i) / .08))
keys_w = .75 * keys + .35 * fft_conv(keys, IR); pad_w = .6 * pad + .5 * fft_conv(pad, IR); lead_w = .6 * lead + .45 * fft_conv(lead, IR)
music = (.22 * keys_w + .10 * pad_w + .07 * lead_w + .32 * lp(bass, 650)) * pump + .32 * kicks + .30 * drums
fc = np.where(t < TT['toScene'] - .1, 1000.0, 1000.0 + 15000 * np.clip((t - TT['toScene'] + .1) / .2, 0, 1))   # gancho abafado → abre
music = lp_var(music, fc)
music *= np.clip((DUR - t) / .8, 0, 1)

# =========================== EFEITOS ===========================
sfx = np.zeros(N)
def pop(f0=520, f1=980, dur=.07):
    tt = env_t(int(dur * SR)); f = f0 + (f1 - f0) * (tt / dur) ** .5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** .6 * np.exp(-tt / (dur * .6))
def click(dec=.003):
    tt = env_t(int(.02 * SR)); return hp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / dec)
def whoosh(dur=.45, f0=400, f1=3500, peak=.6):
    n = int(dur * SR); tt = env_t(n); x = rng.standard_normal(n)
    fcv = f0 + (f1 - f0) * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    y = lp_var(x, fcv) - lp_var(x, fcv * .35)
    return y * np.where(tt < dur * peak, (tt / (dur * peak)) ** 2, ((dur - tt) / (dur * (1 - peak))) ** 1.5)
def riser(dur=.6):
    n = int(dur * SR); tt = env_t(n); x = rng.standard_normal(n)
    return (lp_var(x, 300 + 7000 * (tt / dur) ** 2) - lp_var(x, 150 + 2000 * (tt / dur) ** 2)) * (tt / dur) ** 2.5
def bell(f, dur=1.0, amp=1.0):
    tt = env_t(int(dur * SR))
    return amp * sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / d) for r, a, d in [(1, 1, .6), (2, .35, .3), (2.76, .2, .18), (5.4, .07, .07)]) * np.minimum(1, tt / .002)
def sparkle(n=6, start=84, step=.04):
    out = np.zeros(int((n * step + 1) * SR))
    for k in range(n):
        b = bell(midi(start + [0, 4, 7, 12, 16, 19][k % 6]), .6, .5 * (1 - k * .08)); i = int(k * step * SR); out[i:i + len(b)] += b
    return out
def thud():
    tt = env_t(int(.3 * SR)); f = 50 + 70 * np.exp(-tt / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / .1)
def confetti(dur=.7, n=26):
    out = np.zeros(int((dur + .05) * SR))
    for k in range(n):
        tt = rng.uniform(0, dur) ** 1.4; c = click(.0015) * rng.uniform(.3, 1) * (1 - tt / dur * .7); i = int(tt * SR); out[i:i + len(c)] += c
    return out

place(sfx, bell(midi(81), 1.1, .5), 0.0); place(sfx, pop(700, 1200), 0.0, .45)               # toque de abertura
place(sfx, pop(600, 1000, .05), TT['hookSub'], .25); place(sfx, pop(), TT['typingIn'], .3)
place(sfx, riser(.45), TT['toScene'] - .45, .35); place(sfx, whoosh(.4), TT['toScene'] - .12, .7); place(sfx, thud(), TT['calIn'] + .15, .55)
for i in range(7): place(sfx, click(), TT['calIn'] + .1 + i * .04, .2)                          # dias em cascata
place(sfx, pop(400, 760, .06), TT['step1'], .35)
for k in ('step2', 'step3'): place(sfx, whoosh(.2, 900, 4500), TT[k] - .05, .3); place(sfx, pop(420, 800, .06), TT[k] + .05, .35)
place(sfx, pop(560, 1150, .08), TT['ans1'], .6); place(sfx, confetti(), TT['ans1'] + .05, .5)
place(sfx, whoosh(.25, 800, 4200), TT['roll'] - .04, .35)
place(sfx, bell(midi(78), .9, .45), TT['calSwap']); place(sfx, bell(midi(85), .9, .5), TT['calSwap'] + .09); place(sfx, sparkle(5, 93, .035), TT['calSwap'] + .1, .3)
place(sfx, pop(560, 1150, .08), TT['ans2'], .6)
place(sfx, pop(800, 1500, .06), TT['satMark'], .45); place(sfx, confetti(), TT['satMark'], .5)
place(sfx, riser(.7), TT['wipeB'] - .7, .5); place(sfx, whoosh(.65, 300, 3200, .45), TT['wipeB'] - .02, 1.0); place(sfx, thud(), TT['wipeB'] + .35, .6)
place(sfx, pop(500, 900, .06), TT['title'], .3)
place(sfx, whoosh(.25, 900, 4500), TT['turma'] - .05, .35); place(sfx, whoosh(.25, 900, 4500), TT['aulas'] - .05, .35)
for i in range(3): place(sfx, pop(700 + i * 120, 1100 + i * 150, .04), TT['turma'] + .15 + i * .09, .25)
for i in range(7): place(sfx, click(.002), TT['aulas'] + .05 + .5 * (1 - (1 - (i + 1) / 7) ** 2), .3)      # contador 1→8
place(sfx, pop(450, 900, .09), TT['preco'], .6)
for i in range(14): place(sfx, click(.0025), TT['preco'] + .05 + .6 * (1 - (1 - (i + 1) / 14) ** 2), .35)  # dígitos rolando
place(sfx, bell(midi(86), .9, .45), TT['preco'] + .62); place(sfx, confetti(), TT['preco'] + .25, .45); place(sfx, sparkle(6, 88, .03), TT['shine1'], .3)
place(sfx, riser(.4), TT['irisC'] - .4, .35); place(sfx, whoosh(.5, 250, 2600, .5), TT['irisC'] - .05, .85)
place(sfx, pop(), TT['chip'], .45)
for k in range(5): place(sfx, click(), TT['type0'] + k * .07, .55)
place(sfx, whoosh(1.15, 1200, 6500, .35), TT['plane'], .4)
place(sfx, pop(500, 1000, .08), TT['logo'], .5); place(sfx, bell(midi(86), 1.0, .3), TT['logo'] + .05)
sfx = .8 * sfx + .25 * fft_conv(sfx, make_ir(.8))

# =========================== LOCUÇÃO ===========================
voice = np.zeros(N)
for k, at in VOICE_AT.items(): place(voice, read_wav(f'audio/voz_{k}.wav'), at)
write_wav('audio/_voz_crua.wav', voice / (np.max(np.abs(voice)) + 1e-9) * .7)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'audio/_voz_crua.wav', '-af',
                'highpass=f=85,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.4:g=2,'
                'acompressor=threshold=0.12:ratio=2.5:attack=6:release=120:makeup=1.6',
                '-ar', str(SR), 'audio/_voz_proc.wav'], check=True)
voice = read_wav('audio/_voz_proc.wav')[:N]; voice = np.pad(voice, (0, N - len(voice)))
voice *= 10 ** ((-16.5 - rms_db(voice[np.abs(voice) > 1e-4])) / 20)
voice_w = voice + .06 * fft_conv(voice, make_ir(.45))

e = np.convolve(np.abs(voice), np.ones(1440) / 1440, 'same'); act = (e > .004).astype(float)
g = np.empty(N); s = 0.; aa = np.exp(-1 / (.05 * SR)); ar = np.exp(-1 / (.28 * SR))
for i in range(N):
    c = aa if act[i] > s else ar; s = c * s + (1 - c) * act[i]; g[i] = s
music_d = music * (1 - .5 * g)
music_d *= 10 ** ((-24 - rms_db(music)) / 20)
sfx *= 10 ** ((-12 - 20 * np.log10(np.max(np.abs(sfx)) + 1e-9)) / 20)

L = voice_w + music_d + .9 * sfx
R = voice_w + np.roll(music_d, int(.01 * SR)) * .97 + sfx
st = np.stack([L, R], 1); st /= max(1.0, np.max(np.abs(st)) / .89)
for nm, x in (('trilha', music_d), ('sfx', sfx), ('voz', voice_w)): write_wav(f'audio/{nm}.wav', x / (np.max(np.abs(x)) + 1e-9) * .85)
write_wav('audio/mix_pre.wav', st)
import os; [os.remove(f) for f in ('audio/_voz_crua.wav', 'audio/_voz_proc.wav') if os.path.exists(f)]
print('ok · voz', round(rms_db(voice[np.abs(voice) > 1e-4]), 1), 'dB · trilha', round(rms_db(music_d), 1), 'dB')
