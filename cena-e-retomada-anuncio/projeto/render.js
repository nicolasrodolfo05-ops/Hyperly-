// Renderiza index.html quadro a quadro (30 fps, 24 s) e gera o MP4 final com o áudio.
// Requisitos: Node + Playwright (Chromium) + ffmpeg.   Uso: node render.js
const { chromium } = require('playwright');
const { spawn, execSync } = require('child_process');
const path = require('path');

const FPS = 30, DUR = 24, W = 1080, H = 1920;
const dir = __dirname;
const OUT = path.join(dir, '..', 'Cena_e_Retomada_Reels_24s_1080x1920.mp4');

(async () => {
  // 1) áudio: normalização em duas passagens (−14 LUFS, pico −1,5 dBTP)
  const m = execSync(`ffmpeg -hide_banner -i "${dir}/audio/mix_pre.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1`).toString();
  const j = JSON.parse(m.slice(m.lastIndexOf('{'), m.lastIndexOf('}') + 1));
  const ln = `loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`;

  // 2) vídeo
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-i', `${dir}/audio/mix_pre.wav`,
    '-af', `${ln},aresample=48000`,
    '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'slow', '-crf', '16',
    '-pix_fmt', 'yuv420p', '-r', String(FPS), '-g', '60',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
    '-t', String(DUR), '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'index.html'));
  await page.evaluate(() => document.fonts.ready);
  const total = FPS * DUR;
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => renderAt(t), f / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 90 === 0) process.stdout.write(`quadro ${f}/${total}\n`);
  }
  await browser.close();
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log('OK →', OUT);
})();
