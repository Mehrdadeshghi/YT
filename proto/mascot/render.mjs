// node proto/mascot/render.mjs OUT.mp4 [t1,t2,... → PNG strip instead]  — frames of fox.html via window.seek(t), 30 fps
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const [OUT, STRIP] = process.argv.slice(2), FPS = 30, DUR = 10;
const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto('file://' + fileURLToPath(new URL('fox.html', import.meta.url)));
const shot = async (t) => { await page.evaluate((t) => window.seek(t), t); return page.locator('#c').screenshot({ type: 'jpeg', quality: 94 }); };
const ts = STRIP ? STRIP.split(',').map(Number) : Array.from({ length: FPS * DUR }, (_, i) => i / FPS);
const ff = STRIP
  ? spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-i', '-', '-vf', `scale=640:-1,tile=${Math.min(4, ts.length)}x${Math.ceil(ts.length / 4)}`, '-frames:v', '1', OUT], { stdio: ['pipe', 'inherit', 'inherit'] })
  : spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-f', 'image2pipe', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
for (const t of ts) ff.stdin.write(await shot(t));
ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close();
