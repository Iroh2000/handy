'use strict';
// Adds and removes Handy's hooks in Claude Code's settings.json.
// No dependency on vscode: uninstall.js runs this file outside the editor.
const fs = require('fs');
const os = require('os');
const path = require('path');

const WIN = process.platform === 'win32';
const HOME = path.join(os.homedir(), '.handy');
const SESSIONS = path.join(HOME, 'sessions');
const SCRIPT = path.join(HOME, WIN ? 'handy.cmd' : 'handy.sh');

// event, word written by the script, matcher
const EVENTS = [
  ['SessionStart', 'idle'],
  ['UserPromptSubmit', 'working'],
  ['PreToolUse', 'working'],
  ['PostToolUse', 'after'],
  ['PostToolUseFailure', 'after'],
  ['PermissionRequest', 'waiting'],
  ['Notification', 'waiting', 'permission_prompt|elicitation_dialog'],
  ['Stop', 'done'],
  // ".+": Claude Code also reports internal agents without a type, those never started as helpers
  ['SubagentStart', 'helper', '.+'],
  ['SubagentStop', 'helper-done', '.+'],
  ['SessionEnd', 'end'],
];
// The user pressed Esc or Stop. Older versions of Claude Code warn about event names they do not know.
const INTERRUPT = ['Interrupt', 'stopped'];
const INTERRUPT_SINCE = [2, 1, 335];

// versions: every Claude Code found on this computer, e.g. ['2.1.355']
function eventsFor(versions) {
  const fresh = (v) => {
    const n = (/^(\d+)\.(\d+)\.(\d+)/.exec(v) || []).slice(1).map(Number);
    const i = n.findIndex((x, k) => x !== INTERRUPT_SINCE[k]);
    return n.length === 3 && (i < 0 || n[i] > INTERRUPT_SINCE[i]);
  };
  return versions.length && versions.every(fresh) ? [...EVENTS, INTERRUPT] : EVENTS;
}

function settingsFile() {
  const file = path.join(process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), '.claude'), 'settings.json');
  try { return fs.realpathSync(file); } catch { return file; }      // keep dotfile symlinks intact
}

function makeHook(word) {
  // "call" keeps cmd from stripping quotes when the home folder has spaces or brackets
  return WIN
    ? { type: 'command', command: 'cmd.exe', args: ['/d', '/u', '/c', 'call', SCRIPT, word], timeout: 5 }
    : { type: 'command', command: '/bin/sh', args: [SCRIPT, word], timeout: 5 };
}

const isOurs = (h) => !!h && Array.isArray(h.args)
  && h.args.some((a) => typeof a === 'string' && /[\\/]\.handy[\\/]handy\.(cmd|sh)$/.test(a));

const isObject = (v) => !!v && typeof v === 'object' && !Array.isArray(v);

function read() {
  const file = settingsFile();
  let text;
  try { text = fs.readFileSync(file, 'utf8'); } catch (e) {
    if (e.code === 'ENOENT') return { file, data: {}, text: null };
    throw e;
  }
  const bom = text.startsWith('\uFEFF');
  const body = bom ? text.slice(1) : text;
  const data = body.trim() ? JSON.parse(body) : {};
  if (!isObject(data) || (data.hooks !== undefined && !isObject(data.hooks))) throw new Error('unexpected format');
  return { file, data, text, bom, indent: (/^([ \t]+)"/m.exec(body) || [])[1] || 2, eol: body.includes('\r\n') ? '\r\n' : '\n' };
}

function write(s) {
  let out = JSON.stringify(s.data, null, s.indent || 2) + '\n';
  if (s.eol === '\r\n') out = out.replace(/\n/g, '\r\n');
  fs.mkdirSync(path.dirname(s.file), { recursive: true });
  const tmp = `${s.file}.handy-${process.pid}.tmp`;
  const mode = s.text === null ? 0o600 : fs.statSync(s.file).mode;
  fs.writeFileSync(tmp, (s.bom ? '\uFEFF' : '') + out, { mode });
  fs.renameSync(tmp, s.file);
}

// Removes only our entries; groups and events that were already empty stay as they were.
function strip(data) {
  let removed = 0;
  for (const [event, groups] of Object.entries(data.hooks || {})) {
    if (!Array.isArray(groups)) continue;
    let touched = false;
    const kept = groups.filter((g) => {
      if (!g || !Array.isArray(g.hooks) || !g.hooks.some(isOurs)) return true;
      touched = true;
      const rest = g.hooks.filter((h) => !isOurs(h));
      removed += g.hooks.length - rest.length;
      g.hooks = rest;
      return rest.length > 0;
    });
    if (!touched) continue;
    if (kept.length) data.hooks[event] = kept;
    else delete data.hooks[event];
  }
  if (removed && !Object.keys(data.hooks).length) delete data.hooks;
  return removed;
}

function installScript() {
  fs.mkdirSync(SESSIONS, { recursive: true });
  const src = fs.readFileSync(path.join(__dirname, '..', 'hooks', path.basename(SCRIPT)), 'utf8').replace(/\r\n/g, '\n');
  const text = WIN ? src.replace(/\n/g, '\r\n') : src;
  try { if (fs.readFileSync(SCRIPT, 'utf8') === text) return; } catch { /* not there yet */ }
  fs.writeFileSync(SCRIPT, text, { mode: 0o755 });
}

function connect(events = EVENTS) {
  const s = read();
  installScript();                                                  // the script must exist before hooks point to it
  if (s.text !== null) {
    const backup = path.join(HOME, 'settings.backup.json');
    if (!fs.existsSync(backup)) fs.writeFileSync(backup, s.text, { mode: 0o600 });
  }
  strip(s.data);
  s.data.hooks = s.data.hooks || {};
  for (const [event, word, matcher] of events) {
    if (s.data.hooks[event] !== undefined && !Array.isArray(s.data.hooks[event])) throw new Error('unexpected format');
    (s.data.hooks[event] = s.data.hooks[event] || []).push({ ...(matcher ? { matcher } : {}), hooks: [makeHook(word)] });
  }
  write(s);
}

function disconnect() {
  const s = read();
  if (strip(s.data)) write(s);
}

function isConnected() {
  try {
    return Object.values(read().data.hooks || {}).some((groups) => Array.isArray(groups)
      && groups.some((g) => g && Array.isArray(g.hooks) && g.hooks.some(isOurs)));
  } catch { return false; }
}

// false: an earlier version of Handy connected, some of the events are missing or changed
function isCurrent(events) {
  const { hooks = {} } = read().data;
  return events.every(([event, word]) => Array.isArray(hooks[event]) && hooks[event].some((g) => g && Array.isArray(g.hooks)
    && g.hooks.some((h) => isOurs(h) && h.args.at(-1) === word)));
}

module.exports = { connect, disconnect, isConnected, isCurrent, eventsFor, installScript, settingsFile, HOME, SESSIONS };
