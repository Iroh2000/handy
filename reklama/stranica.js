// Пишет страницу панели для съёмки. Запускает snimki.py. Аргументы: <build/extension> <куда записать>
const fs = require('fs');
const [, , EXT, OUT] = process.argv;
const { buildPage } = require(EXT + '/src/page.js');

const head = `<head><script>
let clock = 1000, queue = [], seed = 5;
performance.now = () => clock;
Date.now = () => clock;
Math.random = () => { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; };      // каждый раз одна и та же съёмка
window.requestAnimationFrame = (f) => queue.push(f);
window.acquireVsCodeApi = () => ({ postMessage() {} });
function advance(ms) { for (const end = clock + ms; clock < end;) { clock += 33.4; const q = queue; queue = []; q.forEach((f) => f(clock)); } }
</script>`;

const film = `<script>
const canvas = document.getElementById('scene');
const say = (state, helpers = [], more = []) => dispatchEvent(new MessageEvent('message', { data: { type: 'sessions', connected: true,
  sessions: [{ id: 'a', name: 'my-project', state, helpers }, ...more] } }));
const back = (n) => dispatchEvent(new MessageEvent('message', { data: { type: 'background', uri: '/media/backgrounds/' + n + '.webp' } }));
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const post = (name, data) => fetch('/' + name, { method: 'POST', body: data });
const shot = (type = 'image/png') => canvas.toDataURL(type);
const act = (c, clip, ms) => { c.target = null; c.act = c.lastAct = c.clip = clip; c.since = clock; c.until = clock + ms; };
const go = (c, x, y) => { c.act = null; c.until = 0; c.target = { x, y }; c.clip = 'walk'; c.since = clock; c.flip = x < c.x; };

addEventListener('load', async () => {
  try {
    await wait(1500);
    const W = innerWidth, H = innerHeight, kind = new URLSearchParams(location.search).get('kind');
    document.getElementById('background-button').hidden = true;
    say('working');
    advance(70);
    const me = handyCrew.get('a');
    if (kind === 'gif') {
      const frames = [];
      const roll = (ms) => { for (let t = 0; t < ms; t += 100) { advance(100); frames.push(shot()); } };
      me.x = W * 0.22; me.y = H * 0.66;
      go(me, W * 0.62, H * 0.84);  roll(3400);                      // идёт
      act(me, 'weld', 9000);       roll(3200);                      // варит
      say('working', [1, 2]);      roll(5600);                      // пришли помощники
      say('waiting');              roll(3600);                      // ушли, ждёт ответа
      say('done');                 roll(2600);
      await post('frames', JSON.stringify(frames));
    } else {
      const still = async (name, bg, set) => { back(bg); await wait(900); set(); advance(700); await post(name, shot('image/png')); };
      await still('working', 'site', () => { me.x = W * 0.4; me.y = H * 0.8; act(me, 'laptop', 1e6); });
      await still('waiting', 'office', () => { say('waiting'); me.x = W * 0.42; me.y = H * 0.78; });
      await still('done', 'home', () => { say('done'); me.x = W * 0.5; me.y = H * 0.8; });
      say('working', [1, 2, 3]); me.x = W * 0.5; me.y = H * 0.72; act(me, 'read', 1e6); advance(9000);
      await still('helpers', 'site', () => {});
    }
    await post('finish', '');
  } catch (e) { await post('error', String(e.stack || e)); }
});
</script></body>`;

const html = buildPage({ uri: (p) => '/media/' + p, csp: '', nonce: 'x', background: '/media/backgrounds/site.webp' });
fs.writeFileSync(OUT, html.replace(/<meta http-equiv.*\n/, '').replace('<head>', head).replace('</body>', film));
