// Проверка своего расширения без VS Code. Запуск: bash test/karkas.sh
// Аргументы: <build/extension> <папка для результата>. Домашняя папка подменяется, настоящие настройки не трогаются.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawn, spawnSync } = require('child_process');
const [, , EXT, OUT] = process.argv;

// папка с пробелом, скобками и кириллицей: самый трудный случай для cmd
const home = path.join(OUT, 'Дом (тест) 1');
fs.rmSync(home, { recursive: true, force: true });
fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
os.homedir = () => home;
delete process.env.CLAUDE_CONFIG_DIR;
const hooks = require(EXT + '/src/hooks.js');
const { readSessions } = require(EXT + '/src/sessions.js');
const file = path.join(home, '.claude', 'settings.json');
assert(hooks.HOME.startsWith(home) && hooks.settingsFile().startsWith(home), 'проверка не должна видеть настоящую папку');

// 1. чужие хуки и настройки остаются байт в байт
const alien = {
  model: 'x',
  hooks: {
    Stop: [{ matcher: '', hooks: [{ type: 'command', command: 'bash "c:\\a b\\x.sh" complete', timeout: 5 }] }],
    PreToolUse: [{ matcher: 'Bash', hooks: [{ type: 'command', command: 'python', args: ['c:\\q.py'] }] }],
    PreCompact: [],
  },
};
const before = JSON.stringify(alien, null, 2) + '\n';
fs.writeFileSync(file, before);
// Interrupt только если все найденные Claude Code его знают
const knows = (...v) => hooks.eventsFor(v).some(([e]) => e === 'Interrupt');
assert(knows('2.1.335') && knows('2.1.355', '2.1.336 (Claude Code)') && knows('2.2.0') && knows('3.0.1'));
assert(!knows() && !knows('2.1.334') && !knows('2.1.355', '2.0.999') && !knows('1.9.400') && !knows('unknown'));
const events = hooks.eventsFor(['2.1.355']);
hooks.connect();                                                    // подключали старой версией
assert(hooks.isConnected() && !hooks.isCurrent(events));
hooks.connect(events);                                              // повторно: без дублей
assert(hooks.isCurrent(events));
const on = JSON.parse(fs.readFileSync(file, 'utf8'));
assert.equal(on.hooks.Stop.length, 2);
assert.deepEqual(on.hooks.Stop[0], alien.hooks.Stop[0]);

// 2. каждый хук запускается так, как его запускает Claude Code (без оболочки)
const cache = new Map();
const project = path.join(home, 'Проект & Ко 100%');
const env = { ...process.env, CLAUDE_CODE_SESSION_ID: 'abc-123', CLAUDE_PROJECT_DIR: project };
delete env.ELECTRON_RUN_AS_NODE;
const run = (event) => {
  const h = on.hooks[event].at(-1).hooks[0];
  const t = Date.now();
  const r = spawnSync(h.command, h.args, { env, input: '{"session_id":"abc-123"}', cwd: OUT });
  assert.equal(r.status, 0, event + ': ' + r.stderr);
  assert.equal(String(r.stdout) + r.stderr, '', event + ' должен молчать');
  return Date.now() - t;
};
const times = [];
for (const [event, state] of [['SessionStart', 'idle'], ['UserPromptSubmit', 'working'], ['PermissionRequest', 'waiting'],
  ['PostToolUse', 'working'], ['Notification', 'waiting'],
  ['PreToolUse', 'working'], ['Interrupt', 'idle'], ['PostToolUse', 'idle'], ['PostToolUseFailure', 'idle'],      // Esc: опоздавшая команда не будит
  ['UserPromptSubmit', 'working'], ['PostToolUse', 'working'], ['Interrupt', 'idle'], ['PreToolUse', 'working'], ['Stop', 'done']]) {
  times.push(run(event));
  assert.deepEqual(readSessions(hooks.SESSIONS, cache), [{ id: 'abc-123', name: 'Проект & Ко 100%', state, helpers: [] }], event);
}
// помощники: пятеро стартуют разом, двое разом заканчивают, внутренние агенты без типа не считаются
const together = (event, n) => Promise.all(Array.from({ length: n }, () => new Promise((ok, no) => {
  const h = on.hooks[event].at(-1).hooks[0];
  spawn(h.command, h.args, { env, cwd: OUT, stdio: ['ignore', 'pipe', 'pipe'] }).on('error', no)
    .on('close', (code) => (code ? no(new Error(event + ' ' + code)) : ok()));
})));
const helpers = () => readSessions(hooks.SESSIONS, cache)[0].helpers;
for (const e of ['SubagentStart', 'SubagentStop']) assert(!new RegExp(on.hooks[e].at(-1).matcher).test('') && new RegExp(on.hooks[e].at(-1).matcher).test('Explore'));

(async () => {
await together('SubagentStart', 5);
assert.deepEqual(helpers(), [1, 2, 3, 4, 5]);
await together('SubagentStop', 2);
assert.equal(helpers().length, 3);
await together('SubagentStop', 5);                                  // лишние «закончил» ничего не ломают
assert.deepEqual(helpers(), []);
await together('SubagentStart', 2);
assert.deepEqual(readSessions(hooks.SESSIONS, new Map(), Date.now() + 46 * 60000)[0].helpers, []);
await together('SubagentStart', 2);
run('Interrupt');
assert.deepEqual(helpers(), []);
run('Stop');
await together('SubagentStart', 1);

const later = (min) => readSessions(hooks.SESSIONS, cache, Date.now() + min * 60000);
assert.equal(later(6)[0].state, 'idle');
run('Interrupt');
run('SessionEnd');
assert.deepEqual(readSessions(hooks.SESSIONS, cache), []);
assert.deepEqual(fs.readdirSync(hooks.SESSIONS), []);

// 3. отключение возвращает файл как был
hooks.disconnect();
assert.equal(fs.readFileSync(file, 'utf8'), before);
assert(!hooks.isConnected());

// 4. битый файл не трогаем
fs.writeFileSync(file, '{ "hooks": ');
assert.throws(() => hooks.connect());
assert.equal(fs.readFileSync(file, 'utf8'), '{ "hooks": ');

// 5. файла нет: создаётся, при отключении остаётся пустым объектом
fs.rmSync(file);
hooks.connect();
assert(hooks.isConnected());
hooks.disconnect();
assert.deepEqual(JSON.parse(fs.readFileSync(file, 'utf8')), {});
console.log('хуки: ok, мс на запуск: ' + times.join(' '));

// 6. кнопка фона: перебирает все по кругу, настройку проекта меняет в проекте
  const Module = require('module');
  const load = Module._load, commands = {}, posted = [];
  let value = 'site', own, target, changed, asked = 0, answer;
  const none = () => ({ dispose() {} });
  Module._load = function (name, ...rest) {
    if (name !== 'vscode') return load.call(this, name, ...rest);
    return {
      Uri: { joinPath: (u, ...p) => u + '/' + p.join('/') }, ConfigurationTarget: { Global: 1, Workspace: 2 },
      window: { registerWebviewViewProvider: (id, p) => { commands.panel = p; return none(); }, onDidChangeWindowState: none, showErrorMessage: (m) => { throw new Error(m); },
        showInformationMessage: async (m, ...buttons) => { if (!buttons.length) return undefined; asked++; return answer; } },
      extensions: { getExtension: () => ({ packageJSON: { version: '2.1.355' } }) },
      commands: { registerCommand: (id, f) => { commands[id] = f; return none(); }, executeCommand: (id) => commands[id]() },
      workspace: {
        onDidChangeConfiguration: (f) => { changed = f; return none(); },
        getConfiguration: () => ({ get: () => value, inspect: () => ({ workspaceValue: own }), update: async (k, v, t) => { value = v; target = t; changed({ affectsConfiguration: () => true }); } }),
      },
    };
  };
  require(EXT + '/src/extension.js').activate({ extensionUri: 'ext', subscriptions: [] });
  commands.panel.view = { webview: { asWebviewUri: (u) => u, postMessage: (m) => posted.push(m.uri) } };
  for (let i = 0; i < 3; i++) await commands['handy.nextBackground']();
  assert.deepEqual(posted, ['office', 'home', 'site'].map((n) => `ext/media/backgrounds/${n}.webp`));
  assert.equal(target, 1);
  own = 'site';
  await commands['handy.nextBackground']();
  assert.equal(target, 2);
  commands.panel.dispose();
  console.log('кнопка фона: ok');

  // 7. подключённым раньше предлагаем обновить хуки, один раз и только с согласия
  fs.writeFileSync(file, before);
  hooks.connect();
  const state = {};
  const start = async (reply) => {
    asked = 0; answer = reply;
    require(EXT + '/src/extension.js').activate({ extensionUri: 'ext', subscriptions: [], extension: { packageJSON: { version: '9' } },
      globalState: { get: (k) => state[k], update: async (k, v) => { state[k] = v; } } });
    for (let i = 0; i < 100 && !asked; i++) await new Promise((r) => setTimeout(r, 30));
    await new Promise((r) => setTimeout(r, 50));
    commands.panel.dispose();
  };
  await start(undefined);                                           // закрыли крестиком: спросим ещё раз
  assert(asked === 1 && !hooks.isCurrent(events));
  await start('Update');
  assert(hooks.isCurrent(events));
  hooks.connect();
  await start('Update');
  assert(asked === 0 && !hooks.isCurrent(events), 'второй раз не спрашивать');
  hooks.disconnect();
  assert.equal(fs.readFileSync(file, 'utf8'), before);
  console.log('обновление хуков: ok');
})().catch((e) => { console.error(e); process.exit(1); });

// страницы для снимка
const { buildPage } = require(EXT + '/src/page.js');
const bg = ['site', 'office', 'home'].filter((n) => fs.existsSync(`${EXT}/media/backgrounds/${n}.webp`));
assert.equal(fs.existsSync(EXT + '/src/limits.js'), process.argv[4] === 'lichnaya', 'лимит только в личной сборке');
const uri = (p) => 'file:///' + encodeURI(`${EXT}/media/${p}`);
// Невидимый браузер почти не шлёт кадры, поэтому время в странице своё: advance(мс) прокручивает его кадр за кадром
const stub = `<head><script>
window.__err = [];
window.__sent = [];
window.onerror = (m, s, line) => __err.push(m + ' line ' + line);
window.acquireVsCodeApi = () => ({ postMessage(m) { __sent.push(m.type); } });
let clock = 1000, queue = [];
performance.now = () => clock;
window.requestAnimationFrame = (f) => queue.push(f);
function advance(ms, each) {
  for (const end = clock + ms; clock < end;) { clock += 33; const q = queue; queue = []; q.forEach((f) => f(clock)); if (each) each(); }
}
</script>`;
function page(name, sessions, connected, i, limits, size = [i === 3 ? 420 : 240, 450]) {
  let html = buildPage({ uri, csp: 'file:', nonce: 'x', background: uri(`backgrounds/${bg[i % (bg.length || 1)] || 'site'}.webp`) });
  html = html.replace(/<meta http-equiv.*\n/, '').replace('<head>', stub);
  html = html.replace('</body>', `<script>
const send = (data) => dispatchEvent(new MessageEvent('message', { data }));
const list = ${JSON.stringify(sessions)};
const sessions = (helpers) => send({ type: 'sessions', connected: ${connected}, sessions: helpers ? list : list.map((s) => ({ ...s, helpers: [] })) });
let cnt = 0, bad = 0, tight = 0, walk = 0, ticks = 0, still = 0;
const since = new Map();
function measure() {
  const all = [...handyCrew.values()].filter((c) => !c.hurry);                  // кто ещё входит или уходит, не считается
  const k = (a, b) => (a.size + b.size) / 2;
  for (let i = 0; i < all.length; i++) for (let j = 0; j < i; j++) {
    const dx = Math.abs(all[i].x - all[j].x), dy = Math.abs(all[i].y - all[j].y), q = k(all[i], all[j]);
    cnt++;
    if (dx < 62 * q && dy < 62 * q) bad++;
    if (dx < 90 * q && dy < 105 * q) tight++;                                   // подпись задевает соседа
  }
  for (const c of all) if (c.state === 'working') {
    ticks++;
    if (c.target) walk++;
    if (c.target || c.act) since.set(c.id, clock);
    still = Math.max(still, clock - (since.get(c.id) || clock));                // сколько простоял без дела и дороги
  }
}
addEventListener('load', () => setTimeout(() => {
  const paint = CanvasRenderingContext2D.prototype.drawImage;
  sessions(true);
  ${limits ? `send(${JSON.stringify({ type: 'limits', data: limits })});` : ''}
  advance(100);
  CanvasRenderingContext2D.prototype.drawImage = () => {};
  advance(300000, measure);
  const helpers = () => [...handyCrew.values()].filter((c) => c.parent);
  const came = helpers().length;
  sessions(false);
  advance(30000);
  const left = helpers().length;
  sessions(true);
  advance(9000);
  CanvasRenderingContext2D.prototype.drawImage = paint;
  advance(3000);
  document.getElementById('background-button').click();
  const pc = (n, of) => (100 * n / (of || 1)).toFixed(1) + '%';
  parent.postMessage(${JSON.stringify(name)} + ': ' + ['button ' + __sent.includes('nextBackground'), 'overlap ' + pc(bad, cnt), 'labels ' + pc(tight, cnt),
    'walking ' + pc(walk, ticks), 'stood ' + (still / 1000).toFixed(0) + 's', 'helpers ' + came + ' -> ' + left, 'errors ' + JSON.stringify(__err)].join(', '), '*');
}, 300));
</script></body>`);
  fs.writeFileSync(`${OUT}/${name}.html`, html);
  return `<iframe src="${name}.html" style="width:${size[0]}px;height:${size[1]}px;vertical-align:top;border:0;margin:4px"></iframe>`;
}
const S = (id, state, name = 'Handy', helpers = []) => ({ id, state, name, helpers });
const L = (a, b) => ({ rows: [{ label: '5ч', word: '', percent: a, reset: '18:00' }, { label: '7д', word: 'неделя', percent: b, reset: 'пт 09:00' }] });
const frames = [
  page('p0', [], false, 0),
  page('p1', [S('a', 'working'), S('b', 'waiting', 'Очень длинное название проекта')], true, 1),
  page('p2', [S('a', 'working'), S('b', 'working'), S('c', 'done', 'Site')], true, 2, L(42, 71)),
  page('p3', [S('a', 'waiting'), S('b', 'working', 'Handy', [2, 5]), S('c', 'idle', 'Site')], true, 3),
  page('p4', [S('a', 'working', 'Handy', [1, 2, 3]), S('b', 'done')], true, 0, L(12, 96), [240, 735]),
  page('p5', [S('a', 'working', 'Handy', [1, 2, 3, 4, 5, 6])], true, 1, L(83, 40), [170, 735]),
];
fs.writeFileSync(`${OUT}/karkas.html`, `<meta charset="utf-8"><body style="margin:0;background:gray;white-space:nowrap">${frames.join('')}
<pre id="log" style="margin:4px"></pre><script>const s = {}; addEventListener('message', (e) => { s[e.data.slice(0, 2)] = e.data; log.textContent = Object.values(s).sort().join('\\n'); });</script>`);
