'use strict';
// The whole panel is one canvas: background, characters and their labels.
(() => {
  const { sprites, background } = window.HANDY;
  const canvas = document.getElementById('scene');
  const g = canvas.getContext('2d');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || document.body.classList.contains('vscode-reduce-motion');
  const rand = (a, b) => a + Math.random() * (b - a);

  // ms per frame; loop: first frame of the repeated part
  const CLIPS = {
    walk: { ms: 120 }, sleep: { ms: 620 }, cool: { ms: 130 },
    flag: { ms: 110 }, watch: { ms: 300, loop: 4 }, banner: { ms: 600 },
    dig: { ms: 190 }, write: { ms: 330 }, laptop: { ms: 170 }, rebar: { ms: 320 }, hammer: { ms: 170 }, read: { ms: 480 }, weld: { ms: 130, loop: 6 },
    coffee: { ms: 380 }, party: { ms: 130 }, lift: { ms: 260 }, fish: { ms: 420 },
  };
  // what Handy does: at work between walks, when done, and while nobody needs him
  const ACTS = {
    working: ['dig', 'write', 'laptop', 'rebar', 'hammer', 'read', 'weld'],
    done: ['coffee', 'party', 'lift', 'fish', 'read'],
    idle: ['fish', 'coffee', 'read'],
  };
  const POSE = { done: 'cool', idle: 'sleep' };
  const LABELS = { waiting: 'waiting for you', done: 'done!' };
  const SIZE = 100;                 // width of a 240 px sprite at the front of the stage
  const SPEED = 42;                 // px per second at the front
  const HELPER = 0.62;              // helpers (subagents) are smaller

  let W = 0, H = 0, dirty = true, font = 'sans-serif';

  // ---- images ----
  const images = {};
  for (const [name, list] of Object.entries(sprites)) {
    images[name] = list.map((src) => {
      const im = new Image();
      im.onload = () => { dirty = true; };
      im.src = src;
      return im;
    });
  }
  let bg = null;
  function loadBackground(src) {
    const im = new Image();
    im.onload = () => { bg = im; layout(); };                   // the old one stays until the new one is ready
    im.src = src;
  }
  // Backgrounds are 1024 px wide, the floor starts at FLOOR; below 1536 there is only more floor for tall panels.
  const FLOOR = 860;
  function view() {
    const w = bg ? bg.naturalWidth : 1024, h = bg ? bg.naturalHeight : 1536;
    const k = Math.max(W / w, H / h);
    const room = Math.max(90, H * 0.34);                            // height left for walking
    const top = Math.max(0, Math.min(h * k - H, FLOOR * k - (H - bottom - room)));
    return { k, top, x: (W - w * k) / 2, w: w * k, h: h * k };
  }

  // ---- stage ----
  let bottom = 34;                  // free space under the feet: the name, or the connect box
  const stage = () => ({ x0: Math.min(52, W / 2), x1: Math.max(W - 52, W / 2), y0: Math.min(FLOOR * view().k - view().top, H - bottom - 20), y1: H - bottom });
  const scaleAt = (y) => {
    const s = stage();
    return 0.68 + 0.32 * Math.max(0, Math.min(1, (y - s.y0) / Math.max(1, s.y1 - s.y0)));
  };
  // >= 1: two characters and their labels do not touch
  const gap = (a, b) => Math.max(Math.abs(a.x - b.x) / 116, Math.abs(a.y - b.y) / 115) * 2 / ((a.size || 1) + (b.size || 1));

  // ---- characters ----
  const crew = new Map();           // session id -> character

  function resize() {
    const old = { W, H };
    W = innerWidth; H = innerHeight;
    const dpr = devicePixelRatio || 1;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    font = getComputedStyle(document.body).getPropertyValue('--vscode-font-family') || 'sans-serif';
    if (old.W && old.H) {
      for (const c of crew.values()) {
        for (const p of [c, c.target].filter(Boolean)) { p.x *= W / old.W; p.y *= H / old.H; }
      }
    }
    layout();
  }

  function findPlace(me, size = me ? me.size : 1) {
    const s = stage();
    const others = [...crew.values()].filter((c) => c !== me && !c.leaving);
    const busy = others.flatMap((c) => (c.target ? [0, 0.25, 0.5, 0.75, 1].map((t) => ({
      x: c.x + (c.target.x - c.x) * t, y: c.y + (c.target.y - c.y) * t, size: c.size })) : [c]));
    const here = me ? Math.min(1, ...busy.map((b) => gap(me, b))) : 1;
    const narrow = W < 360;                                         // two fit side by side only at the edges
    let best = null;
    for (let i = 0; i < 90; i++) {
      const edge = narrow && i % 2 === 0;
      const p = { size, x: edge ? (Math.random() < 0.5 ? s.x0 : s.x1) : rand(s.x0, s.x1), y: rand(s.y0, s.y1) };
      const end = Math.min(1.1, ...others.map((c) => gap(p, c.target ? { ...c.target, size: c.size } : c)));
      let way = 1;
      if (me) {
        for (let t = 0.2; t <= 1; t += 0.2) {
          const q = { size, x: me.x + (p.x - me.x) * t, y: me.y + (p.y - me.y) * t };
          way = Math.min(way, ...busy.map((b) => gap(q, b)));
        }
      }
      const far = me ? Math.min(1, Math.hypot(p.x - me.x, p.y - me.y) / 70) : 1;
      const score = end * 3 + way * 2 + far * 0.6 + (edge ? 0.3 : 0) + Math.random() * 0.2;
      // leaving a crowd is always allowed, otherwise two neighbours could get stuck
      if (!best || score > best.score) best = { ...p, score, free: way >= Math.min(0.75, here - 0.05) };
    }
    return best;
  }

  // props are drawn on the right; true: there is more room on the left
  function toolOnLeft(me) {
    const cost = (dir) => {
      let v = Math.max(0, dir > 0 ? me.x + 88 - W : 88 - me.x);
      for (const c of crew.values()) {
        const p = c.target || c, d = (p.x - me.x) * dir;
        if (c !== me && Math.abs(p.y - me.y) < 85 && d > -10) v += Math.max(0, 150 - d);
      }
      return v;
    };
    const right = cost(1), left = cost(-1);
    return left === right ? me.x > W / 2 : left < right;
  }

  function startAct(c, now, from, to) {
    const busy = new Set([...crew.values()].map((o) => o.clip));
    const all = ACTS[c.state], free = all.filter((a) => a !== c.lastAct && !busy.has(a));
    const list = free.length ? free : all;
    c.act = c.lastAct = list[Math.floor(Math.random() * list.length)];
    c.until = now + rand(from, to);
    c.flip = toolOnLeft(c);
    play(c, c.act, now);
  }

  function play(c, clip, now) { c.clip = clip; c.since = now; dirty = true; }

  function setState(c, state, now) {
    if (c.state === state) return;
    c.state = state;
    c.target = null;
    c.next = 0;
    c.act = null;
    c.until = now + 6000;
    if (state === 'waiting') play(c, 'flag', now);
    else play(c, POSE[state] || 'walk', now);
  }

  function step(c, now, dt) {
    if (c.state === 'waiting') {                                    // flag, then watch, until answered
      if (now - c.since > (c.clip === 'flag' ? 4400 : 11000)) play(c, c.clip === 'flag' ? 'watch' : 'flag', now);
      c.flip = toolOnLeft(c);
      return;
    }
    if (c.state !== 'working') {                                    // pose, act, pose
      if (now < c.until) return;
      if (!c.act) { startAct(c, now, 11000, 18000); return; }
      c.act = null;
      c.until = now + (c.state === 'done' ? rand(7000, 13000) : rand(20000, 26000));
      play(c, POSE[c.state], now);
      return;
    }
    if (c.act) {
      if (now < c.until) return;
      c.act = null;
    }
    if (c.clip !== 'walk') play(c, 'walk', now);
    if (calm) { if (now > c.until) startAct(c, now, 7000, 13000); return; }
    if (!c.target) {
      if (now < c.next) return;
      const p = findPlace(c);
      if (!p.free && crew.size > 1) { c.next = now + 700; return; }      // no free way: march on the spot
      c.target = { x: p.x, y: p.y };
      c.flip = p.x < c.x;
    }
    const dx = c.target.x - c.x, dy = c.target.y - c.y, left = Math.hypot(dx, dy);
    const move = SPEED * (c.hurry ? 2 : 1) * scaleAt(c.y) * dt;
    if (left <= move && c.leaving) { crew.delete(c.id); dirty = true; return; }
    if (left <= move) { c.hurry = false; c.x = c.target.x; c.y = c.target.y; c.target = null; startAct(c, now, 7000, 13000); }
    else { c.x += dx / left * move; c.y += dy / left * move; }
    dirty = true;
  }

  function frameOf(c, now) {
    const { ms, loop = 0 } = CLIPS[c.clip];
    const n = images[c.clip].length;
    let i = calm && c.clip !== 'watch' ? 0 : Math.max(0, Math.floor((now - c.since) / ms));
    if (i >= n) i = loop + (i - loop) % (n - loop);
    return i;
  }

  // ---- drawing ----
  function drawLabel(text, x, y, strong) {
    g.font = `${strong ? 600 : 400} 11px ${font}`;
    while (text.length > 4 && g.measureText(text).width > 104) text = text.replace(/…$/, '').slice(0, -1) + '…';
    const w = g.measureText(text).width + 12;
    const cx = Math.max(w / 2 + 2, Math.min(W - w / 2 - 2, x));
    g.fillStyle = strong ? '#ffffff' : 'rgba(10, 8, 24, 0.66)';
    g.beginPath();
    g.roundRect(cx - w / 2, y - 9, w, 17, 5);
    g.fill();
    g.fillStyle = strong ? '#241a10' : '#ffffff';
    g.fillText(text, cx, y + 0.5);
  }

  // ---- limits ----
  let rows = [], warning = null;
  function setLimits({ rows: list = [], error = '' }) {
    rows = list;
    const box = document.getElementById('limits');
    const el = (cls, text = '') => { const d = document.createElement('div'); d.className = cls; d.textContent = text; return d; };
    box.replaceChildren(...rows.map((r) => {
      const line = el('row'), track = el('track'), fill = el('fill'), p = Math.round(r.percent);
      fill.style.width = Math.min(100, p) + '%';
      fill.style.background = p >= 90 ? '#e53935' : p >= 70 ? '#fb8c00' : '#4caf50';
      track.append(fill);
      line.append(el('name', r.label), track, el('value', p + '%' + (r.reset ? ' · ' + r.reset : '')));
      return line;
    }), ...(error ? [el('error', error)] : []));
    box.hidden = !rows.length && !error;
    layout();
  }
  // from 80% Handy lifts a banner for 12 s: every 5 min, from 90% every 2 min, from 95% every minute
  function findWarning() {
    const top = rows.reduce((m, r) => (r.percent >= 80 && (!m || r.percent > m.percent) ? r : m), null);
    if (!top) return null;
    const period = (top.percent >= 95 ? 60 : top.percent >= 90 ? 120 : 300) * 1000;
    return Date.now() % period < 12000 ? top : null;
  }
  function drawWarning(c, r) {
    const k = scaleAt(c.y), h = r.word ? 33 : 24, x = c.x - 41 * k, y = c.y - (218 / 2.4 + h - 2) * k;
    g.save();
    g.translate(x, y);
    g.scale(k, k);
    g.fillStyle = r.percent >= 95 ? '#d32f2f' : r.percent >= 90 ? '#e65100' : '#f9a825';
    g.strokeStyle = '#fff';
    g.lineWidth = 2;
    g.beginPath();
    g.roundRect(1, 1, 80, h - 2, 3);
    g.fill();
    g.stroke();
    g.fillStyle = r.percent >= 90 ? '#fff' : '#241a10';
    if (r.word) { g.font = `700 9px ${font}`; g.fillText(r.word, 41, 9); }
    g.font = `800 17px ${font}`;
    g.fillText(Math.round(r.percent) + '%', 41, h - 12);
    g.restore();
  }

  // the floor ends above the connect box or the limit bars
  function layout() {
    const connect = document.getElementById('connect'), limits = document.getElementById('limits');
    const bars = limits.hidden ? 0 : limits.offsetHeight;
    connect.style.bottom = bars + 16 + 'px';
    bottom = 34 + bars + (connect.hidden ? 0 : connect.offsetHeight + 4);
    const s = stage();
    for (const c of crew.values()) {
      for (const p of [c, c.target].filter(Boolean)) p.y = Math.max(s.y0, Math.min(s.y1, p.y));
    }
    dirty = true;
  }

  function draw(now) {
    const dpr = canvas.width / W;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    g.imageSmoothingQuality = 'high';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    if (bg) {                                                       // cover the panel, keep the middle
      const v = view();
      g.drawImage(bg, v.x, -v.top, v.w, v.h);
    }
    const list = [...crew.values()].sort((a, b) => a.y - b.y);
    for (const c of list) {
      const im = warning && !c.parent ? images.banner[Math.floor(now / 600) % 2] : images[c.clip][c.frame];
      if (!im.complete || !im.naturalWidth) continue;
      const k = scaleAt(c.y) * c.size * SIZE / 240;
      const w = im.naturalWidth * k, h = im.naturalHeight * k;
      const feet = (im.naturalHeight - (im.naturalHeight > 240 ? 42 : 22)) * k;      // see the generator
      const bob = c.target ? Math.abs(Math.sin((now - c.since) / 115)) * 3 : 0;
      g.save();
      g.translate(c.x, c.y - bob);
      if (c.flip) g.scale(-1, 1);
      g.drawImage(im, -w / 2, -feet, w, h);
      g.restore();
    }
    for (const c of list) {
      if (c.parent) continue;
      if (warning) { drawWarning(c, warning); if (c.name) drawLabel(c.name, c.x, c.y + 17); continue; }
      if (c.name) drawLabel(c.name, c.x, c.y + 17);
      const text = LABELS[c.state] || (c.helpers ? `${c.helpers} helper${c.helpers > 1 ? 's' : ''}` : '');
      if (text) drawLabel(text, c.x, c.y - 96 * scaleAt(c.y), true);
    }
  }

  let before = 0;
  function tick(now) {
    requestAnimationFrame(tick);
    if (now - before < 30) return;                                  // 30 frames a second are enough
    const dt = Math.min(0.1, (now - before) / 1000);
    before = now;
    const w = findWarning();
    if (w || warning) dirty = true;
    warning = w;
    for (const c of crew.values()) {
      step(c, now, dt);
      const f = frameOf(c, now);
      if (f !== c.frame) { c.frame = f; dirty = true; }
    }
    if (dirty && W) { dirty = false; draw(now); }
  }

  // ---- helpers ----
  // They walk in from the side and leave when they are done. A small panel shows fewer of them, the label has the real number.
  function setHelpers(sessions, now) {
    const s = stage();
    const room = Math.max(1, Math.min(8, Math.floor(W * (s.y1 - s.y0 + 60) / 11000) - 2 * sessions.length));
    const wanted = new Map();
    for (let i = 0; wanted.size < room && sessions.some((x) => (x.helpers || []).length > i); i++) {
      for (const x of sessions) if ((x.helpers || []).length > i && wanted.size < room) wanted.set(`${x.id}.${x.helpers[i]}`, x.id);
    }
    for (const [id, c] of [...crew]) {
      if (!c.parent || c.leaving || wanted.has(id)) continue;
      crew.delete(id);
      if (calm) continue;
      const out = { ...c, id: `${id} left ${now}`, leaving: true, hurry: true, act: null, target: { x: c.x < W / 2 ? -40 : W + 40, y: c.y } };
      out.flip = out.target.x < out.x;
      crew.set(out.id, out);                                        // a new helper may take the same number at once
    }
    for (const [id, parent] of wanted) {
      if (crew.has(id)) continue;
      const p = findPlace(null, HELPER), left = p.x < W / 2;
      const c = { id, parent, size: HELPER, x: calm ? p.x : left ? -30 : W + 30, y: p.y, frame: 0, flip: !left, hurry: true };
      setState(c, 'working', now);
      if (!calm) c.target = { x: p.x, y: p.y };
      crew.set(id, c);
    }
  }

  // ---- messages ----
  function setSessions(list) {
    const now = performance.now();
    const shown = list.length ? list : [{ id: 'nobody', name: '', state: 'idle' }];      // no sessions: Handy naps
    const ids = new Set(shown.map((s) => s.id));
    for (const [id, c] of [...crew]) if (!c.parent && !ids.has(id)) crew.delete(id);
    const count = {};
    for (const s of shown) {
      let c = crew.get(s.id);
      if (!c) {
        const p = findPlace(null);
        c = { id: s.id, size: 1, x: p.x, y: p.y, frame: 0, flip: p.x > W / 2 };
        crew.set(s.id, c);
      }
      count[s.name] = (count[s.name] || 0) + 1;
      c.name = count[s.name] > 1 ? `${s.name} ${count[s.name]}` : s.name;
      c.helpers = (s.helpers || []).length;
      setState(c, s.state, now);
    }
    setHelpers(shown, now);
    canvas.setAttribute('aria-label', list.length
      ? list.map((s) => `${s.name || 'Session'}: ${s.state}${s.helpers && s.helpers.length ? `, helpers: ${s.helpers.length}` : ''}`).join(', ') : 'No active sessions');
    dirty = true;
  }

  const vscode = acquireVsCodeApi();
  addEventListener('resize', resize);
  addEventListener('message', ({ data }) => {
    if (data.type === 'sessions') {
      document.getElementById('connect').hidden = data.connected;
      layout();
      setSessions(data.sessions);
    } else if (data.type === 'background') loadBackground(data.uri);
    else if (data.type === 'limits') setLimits(data.data);
  });
  document.getElementById('background-button').addEventListener('click', () => vscode.postMessage({ type: 'nextBackground' }));
  document.getElementById('connect-button').addEventListener('click', () => vscode.postMessage({ type: 'connect' }));
  resize();
  loadBackground(background);
  requestAnimationFrame(tick);
  vscode.postMessage({ type: 'ready' });
  window.handyCrew = crew;                                          // used by test/
})();
