// v2 — Renderiza index.html (60 quadros/s internos → 30 fps com motion blur), gera o áudio e o MP4.
// Requisitos: Node + Playwright (Chromium), Python 3 + numpy, ffmpeg.   Uso: node render.js
const { chromium } = require('playwright');
const { spawn, execSync } = require('child_process');
const fs = require('fs'), path = require('path');
const FPS = 30, SUB = 2, DUR = 25, W = 1080, H = 1920;
const dir = __dirname;
const OUT = path.join(dir, '..', 'Cena_e_Retomada_Reels_v2_1080x1920.mp4');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'index.html'));
  await page.evaluate(() => window.ready);
  // 1) tempos da animação → efeitos sonoros sincronizados
  fs.writeFileSync(path.join(dir, 'index_times.json'), JSON.stringify(await page.evaluate(() => window.T), null, 1));
  execSync('python3 audio_mix.py', { cwd: dir, stdio: 'inherit' });
  const m = execSync(`ffmpeg -hide_banner -i "${dir}/audio/mix_pre.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1`).toString();
  const j = JSON.parse(m.slice(m.lastIndexOf('{'), m.lastIndexOf('}') + 1));
  const ln = `loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`;
  // 2) vídeo: 60 quadros/s, mistura pares (motion blur) → 30 fps
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS * SUB), '-c:v', 'png', '-i', '-',
    '-i', `${dir}/audio/mix_pre.wav`,
    '-vf', `tmix=frames=${SUB},select='not(mod(n\\,${SUB}))',setpts=N/${FPS}/TB`, '-r', String(FPS),
    '-af', `${ln},aresample=48000`,
    '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'slow', '-crf', '17',
    '-pix_fmt', 'yuv420p', '-g', '60', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
    '-t', String(DUR), '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = FPS * SUB * DUR;
  for (let f = 0; f < total; f++) {
    // sub-quadro centrado: o quadro de saída n mistura n e n+0,5 → mantemos t0 do 1º quadro exato
    await page.evaluate(t => renderAt(t), f / (FPS * SUB));
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) process.stdout.write(`quadro ${f}/${total}\n`);
  }
  await browser.close(); ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log('OK →', OUT);
})();
