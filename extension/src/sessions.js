'use strict';
// Reads what the hook script leaves in the sessions folder:
//   <session>          one line: <state> "<project folder>"
//   <session>.<n>      an empty folder for every helper (subagent) at work
//   <session>.stop     the user pressed Stop, used by the script only
const fs = require('fs');
const path = require('path');

const MIN = 60 * 1000;
const FORGET = 12 * 60 * MIN;                                       // closed without SessionEnd
const HELPER_FORGET = 45 * MIN;                                     // a helper that never reported back
const LINE = /^(idle|working|waiting|done) "(.*)"\s*$/;

function decode(buf) {
  return buf.toString(buf.length > 1 && buf[1] === 0 ? 'utf16le' : 'utf8');      // cmd /u writes UTF-16
}

function settle(state, age) {
  if (state === 'done' && age > 5 * MIN) return 'idle';
  if (state === 'working' && age > 20 * MIN) return 'idle';         // stopped in a Claude Code without the Interrupt event
  return state;
}

function readHelpers(dir, names, now) {
  const helpers = {};
  for (const name of names) {
    const m = /^([\w-]+)\.(\d+)$/.exec(name);
    if (!m) continue;
    const folder = path.join(dir, name);
    try {
      if (now - fs.statSync(folder).mtimeMs > HELPER_FORGET) fs.rmdirSync(folder);
      else (helpers[m[1]] = helpers[m[1]] || []).push(Number(m[2]));
    } catch { /* removed meanwhile */ }
  }
  return helpers;
}

function readSessions(dir, cache, now = Date.now()) {
  let names;
  try { names = fs.readdirSync(dir); } catch { return []; }
  const helpers = readHelpers(dir, names, now);
  const list = [];
  for (const id of names) {
    if (!/^[\w-]+$/.test(id)) continue;
    const file = path.join(dir, id);
    try {
      const mtime = fs.statSync(file).mtimeMs;
      if (now - mtime > FORGET) { fs.unlinkSync(file); fs.rmSync(file + '.stop', { force: true }); cache.delete(id); continue; }
      let e = cache.get(id);
      if (!e || e.mtime !== mtime) {
        const m = LINE.exec(decode(fs.readFileSync(file)));
        if (m) cache.set(id, e = { mtime, state: m[1], name: m[2].split(/[\\/]/).filter(Boolean).pop() || '' });
      }                                                             // half-written: keep the old state, retry next time
      if (e) list.push({ id, name: e.name, state: settle(e.state, now - mtime), helpers: (helpers[id] || []).sort((a, b) => a - b) });
    } catch { /* removed meanwhile */ }
  }
  for (const id of cache.keys()) if (!names.includes(id)) cache.delete(id);
  return list.sort((a, b) => (a.id < b.id ? -1 : 1));
}

module.exports = { readSessions };
