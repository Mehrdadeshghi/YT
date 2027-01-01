// node scripts/vox245/snap.mjs out/vox245 t1 t2 ... → out/vox245/snap_<t>.png ; or --video fps → frames piped to ffmpeg
import { chromium } from 'playwright';
import { spawn } from 'child_process';
const [dir, ...args] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto(`file://${process.cwd()}/${dir}/index.html?clean=1`);
await p.waitForFunction(() => window.OPENER && window.OPENER.ready, null, { timeout: 60000 });
await p.addStyleTag({ content: '#stage{transform:none!important;left:0!important;top:0!important}' });
if (args[0] === '--video') {
  const fps = +args[1], dur = await p.evaluate(() => window.OPENER.DURATION), n = Math.ceil(dur * fps);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-i', `${dir}/mix.m4a`,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', `${dir}/test246.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.OPENER.seek(t), i / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log('frame', i, '/', n);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
} else {
  for (const t of args) { await p.evaluate(t => window.OPENER.seek(t), +t); await p.screenshot({ path: `${dir}/snap_${t}.png` }); }
}
await b.close();
