"""v2 — Trilha original animada (112 BPM), efeitos sincronizados e mix com a locução.
Tudo sintetizado aqui (sem samples de terceiros).
Entrada: audio/voz_*.wav (48 kHz mono, de tts_locucao.py + rubberband)
Saída:   audio/trilha.wav, audio/sfx.wav, audio/voz.wav, audio/mix_pre.wav
"""
import wave, json, subprocess, numpy as np

SR = 48000; DUR = 25.0; N = int(SR * DUR)
rng = np.random.default_rng(11)

# ---------- locução: início de cada fala (s) — a animação (index.html) segue estes tempos ----------
VOICE_AT = {'a1': 0.08, 'a2': 1.40, 'b1': 3.10, 'c1': 6.35, 'c2': 8.90,
            'd1': 10.05, 'd2': 13.35, 'e1': 14.95, 'f1': 20.25}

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

# =========================== TRILHA ===========================
BPM = 112; ST = 60 / BPM / 4; BAR = 16 * ST          # 16 semicolcheias por compasso (2,143 s)
CH = {'D': [38, 62, 66, 69, 73], 'A': [33, 61, 64, 69, 71], 'Bm': [35, 62, 66, 69, 71], 'G': [31, 62, 66, 67, 71]}
PROG = ['D', 'A', 'Bm', 'G']

def kick():
    t = env_t(int(.32 * SR)); f = 48 + 90 * np.exp(-t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12) + .15 * rng.standard_normal(len(t)) * np.exp(-t / .004)
def clap():
    t = env_t(int(.25 * SR)); x = rng.standard_normal(len(t)); x = hp(lp(x, 4500), 900)
    e = np.zeros(len(t))
    for d in (0, .011, .022): e += (t >= d) * np.exp(-np.clip(t - d, 0, None) / (.008 if d < .02 else .07))
    return x * e
def hat(dec=.025):
    t = env_t(int(.09 * SR)); x = hp(rng.standard_normal(len(t)), 7000); return x * np.exp(-t / dec)
def marimba(f, vel=1., dec=.28):
    t = env_t(int(1.0 * SR))
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .03) + .12 * np.sin(2 * np.pi * 2 * f * t)
    return s * np.minimum(1, t / .002) * np.exp(-t / dec) * vel
def stab(freqs, dur=.12):
    t = env_t(int(.35 * SR)); s = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t) for f in freqs) / len(freqs)
    return s * np.minimum(1, t / .003) * np.exp(-t / dur)
def bassn(f, dur):
    t = env_t(int(dur * SR)); s = np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)))
    return s * np.minimum(1, t / .006) * np.exp(-t / .22) * np.clip((dur - t) / .02, 0, 1)
def padn(freqs, dur):
    t = env_t(int(dur * SR))
    s = sum(np.sin(2 * np.pi * f * d * t + rng.uniform(0, 6)) for f in freqs for d in (.997, 1.003)) / (2 * len(freqs))
    return s * np.minimum(1, t / .25) * np.clip((dur - t) / .3, 0, 1)

drums = np.zeros(N); kicks = np.zeros(N); keys = np.zeros(N); bass = np.zeros(N); pad = np.zeros(N)
KICK, CLAP = kick(), clap()
kick_times = []
END_HIT = 24.0
nbars = int(np.ceil(END_HIT / BAR))
for b in range(nbars):
    t0 = b * BAR; chn = PROG[b % 4]; c = CH[chn]
    for s in range(16):
        tt = t0 + s * ST
        if tt >= END_HIT - 0.01: break
        brk = 19.70 <= tt < 20.00          # pequena pausa antes do CTA
        if not brk:
            if s in (0, 8, 10) or (s == 14 and b % 2 == 1):
                place(kicks, KICK, tt, .95 if s in (0, 8) else .6); kick_times.append(tt)
            if s in (4, 12): place(drums, CLAP, tt, .55)
            if s % 2 == 0: place(drums, hat(), tt, .16 if s % 4 else .10)
            else: place(drums, hat(.012), tt, .07)
        # baixo
        if s in (0, 3, 6, 8, 11, 14) and not brk:
            f = midi(c[0] + (12 if s in (6, 14) else 0)); place(bass, bassn(f, ST * (2 if s in (0, 8) else 1.5)), tt, .9)
        # marimba (arpejo em colcheias, motivo que sobe e desce)
        if s % 2 == 0:
            seq = [c[1], c[2], c[3], c[4], c[3] + 12 - 12, c[2], c[3], c[1] + 12]
            m = seq[s // 2] + 12
            place(keys, marimba(midi(m), .9 if s % 4 == 0 else .65), tt)
        # acordes curtos no contratempo (balanço)
        if s in (2, 6, 10, 14) and not brk:
            place(keys, stab([midi(x) for x in c[1:4]]), tt, .35)
    place(pad, padn([midi(x) for x in c[1:5]], BAR + .3), t0, 1)
# batida final
fin = CH['D']
place(kicks, KICK, END_HIT, 1.0); place(drums, CLAP, END_HIT, .5)
place(bass, bassn(midi(fin[0]), .9), END_HIT, 1)
place(keys, sum(marimba(midi(x + 12), .8, .7) for x in fin[1:5]) / 2, END_HIT)
place(pad, padn([midi(x) for x in fin[1:5]], 1.0), END_HIT, 1)

IR = make_ir()
t = np.arange(N) / SR
# sidechain (bombeamento suave) a partir dos bumbos
pump = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = int(.3 * SR); j = min(N, i + n)
    pump[i:j] = np.minimum(pump[i:j], 1 - .35 * np.exp(-env_t(j - i) / .09))
keys_w = .75 * keys + .35 * fft_conv(keys, IR)
pad_w = .6 * pad + .5 * fft_conv(pad, IR)
music = (.24 * keys_w + .10 * pad_w + .32 * lp(bass, 600)) * pump + .30 * kicks + .30 * drums
# introdução abafada (gancho) que abre na entrada da cena: filtro 700 Hz → aberto em 2,95 s
fc = np.where(t < 2.85, 900.0, 900.0 + 15000 * np.clip((t - 2.85) / .25, 0, 1))
music = lp_var(music, fc)
# filtro descendo antes da pausa do CTA
fc2 = np.where((t > 19.3) & (t < 20.0), 16000 - 15000 * np.clip((t - 19.3) / .45, 0, 1), 16000.0)
music = lp_var(music, fc2)
music *= np.clip((DUR - t) / .9, 0, 1)          # cauda final

# =========================== EFEITOS ===========================
sfx = np.zeros(N)
def pop(f0=520, f1=980, dur=.07):
    tt = env_t(int(dur * SR)); f = f0 + (f1 - f0) * (tt / dur) ** .5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** .6 * np.exp(-tt / (dur * .6))
def click():
    tt = env_t(int(.02 * SR)); return hp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / .003)
def whoosh(dur=.45, f0=400, f1=3500, peak=.6):
    n = int(dur * SR); tt = env_t(n); x = rng.standard_normal(n)
    fc = f0 + (f1 - f0) * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    y = lp_var(x, fc) - lp_var(x, fc * .35)
    e = np.where(tt < dur * peak, (tt / (dur * peak)) ** 2, ((dur - tt) / (dur * (1 - peak))) ** 1.5)
    return y * e
def riser(dur=.6):
    n = int(dur * SR); tt = env_t(n); x = rng.standard_normal(n)
    y = lp_var(x, 300 + 6000 * (tt / dur) ** 2) - lp_var(x, 150 + 1500 * (tt / dur) ** 2)
    return y * (tt / dur) ** 2.5
def bell(f, dur=1.2, amp=1.0):
    tt = env_t(int(dur * SR))
    s = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / d) for r, a, d in [(1, 1, .7), (2, .35, .35), (2.76, .2, .2), (5.4, .07, .08)])
    return amp * s * np.minimum(1, tt / .002)
def sparkle(n=6, start=84, step=.045):
    out = np.zeros(int((n * step + 1) * SR))
    for k in range(n):
        b = bell(midi(start + [0, 4, 7, 12, 16, 19][k % 6]), .6, .5 * (1 - k * .08)); i = int(k * step * SR); out[i:i + len(b)] += b
    return out
def thud():
    tt = env_t(int(.25 * SR)); f = 55 + 60 * np.exp(-tt / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / .08)

with open('index_times.json') as fh: TT = json.load(fh)   # tempos da animação (exportados do index.html)
place(sfx, bell(midi(81), 1.2, .55), 0.0); place(sfx, pop(700, 1200), 0.0, .5)      # toque de abertura
place(sfx, pop(), TT['typingIn'], .35)
place(sfx, whoosh(.45), TT['toScene'] - .2, .8); place(sfx, thud(), TT['calIn'] + .12, .6)
for k in ('step1', 'step2', 'step3'): place(sfx, click(), TT[k], .45); place(sfx, pop(400, 700, .05), TT[k] + .02, .25)
place(sfx, pop(560, 1100, .08), TT['ans1'], .55)
place(sfx, whoosh(.28, 800, 4000), TT['roll'] - .05, .35)
place(sfx, bell(midi(78), 1.0, .45), TT['calSwap']); place(sfx, bell(midi(85), 1.0, .5), TT['calSwap'] + .1)   # sábado
place(sfx, sparkle(5, 93, .04), TT['calSwap'] + .12, .35)
place(sfx, pop(560, 1100, .08), TT['ans2'], .55); place(sfx, pop(800, 1500, .06), TT['satMark'], .4)
place(sfx, riser(.6), TT['wipeB'] - .6, .45); place(sfx, whoosh(.6, 300, 3000, .45), TT['wipeB'] - .05, 1.0)
place(sfx, thud(), TT['wipeB'] + .25, .5)
place(sfx, whoosh(.25, 900, 4500), TT['turma'] - .05, .3); place(sfx, whoosh(.25, 900, 4500), TT['aulas'] - .05, .3)
place(sfx, pop(450, 900, .09), TT['preco'], .6); place(sfx, sparkle(6, 88, .035), TT['shine1'], .35); place(sfx, sparkle(4, 93, .035), TT['shine2'], .2)
place(sfx, whoosh(.5, 250, 2500, .5), TT['irisC'] - .1, .8)
place(sfx, whoosh(.95, 1200, 6000, .3), TT['plane'], .35)
place(sfx, pop(), TT['chip'], .45)
for k in range(5): place(sfx, click(), TT['type0'] + k * .08, .5)
place(sfx, pop(500, 1000, .08), TT['logo'], .45); place(sfx, bell(midi(86), 1.0, .3), TT['logo'] + .05)
IR2 = make_ir(.8)
sfx = .8 * sfx + .25 * fft_conv(sfx, IR2)

# =========================== LOCUÇÃO ===========================
voice = np.zeros(N)
for k, at in VOICE_AT.items(): place(voice, read_wav(f'audio/voz_{k}.wav'), at)
write_wav('audio/_voz_crua.wav', voice / (np.max(np.abs(voice)) + 1e-9) * .7)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'audio/_voz_crua.wav', '-af',
                'highpass=f=90,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.2:g=3,equalizer=f=9000:t=q:w=1:g=2,'
                'acompressor=threshold=0.08:ratio=3:attack=4:release=90:makeup=2,deesser=i=0.35',
                '-ar', str(SR), 'audio/_voz_proc.wav'], check=True)
voice = read_wav('audio/_voz_proc.wav')[:N]; voice = np.pad(voice, (0, N - len(voice)))
voice *= 10 ** ((-17 - rms_db(voice[np.abs(voice) > 1e-4])) / 20)
voice_w = voice + .05 * fft_conv(voice, make_ir(.5))

# ducking da trilha sob a voz (≈ −6 dB)
e = np.convolve(np.abs(voice), np.ones(1440) / 1440, 'same'); act = (e > .004).astype(float)
g = np.empty(N); s = 0.; aa = np.exp(-1 / (.06 * SR)); ar = np.exp(-1 / (.3 * SR))
for i in range(N):
    c = aa if act[i] > s else ar; s = c * s + (1 - c) * act[i]; g[i] = s
music_d = music * (1 - .5 * g)
music_d *= 10 ** ((-25 - rms_db(music)) / 20)
sfx *= 10 ** ((-13 - 20 * np.log10(np.max(np.abs(sfx)) + 1e-9)) / 20)

L = voice_w + music_d + .9 * sfx
R = voice_w + np.roll(music_d, int(.01 * SR)) * .97 + sfx
st = np.stack([L, R], 1); st /= max(1.0, np.max(np.abs(st)) / .89)
for nm, x in (('trilha', music_d), ('sfx', sfx), ('voz', voice_w)): write_wav(f'audio/{nm}.wav', x / (np.max(np.abs(x)) + 1e-9) * .85)
write_wav('audio/mix_pre.wav', st)
print('ok · voz', round(rms_db(voice[np.abs(voice) > 1e-4]), 1), 'dB · trilha', round(rms_db(music_d), 1), 'dB')
