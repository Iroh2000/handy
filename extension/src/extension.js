'use strict';
const vscode = require('vscode');
const crypto = require('crypto');
const { execFile } = require('child_process');
const hooks = require('./hooks');
const { readSessions } = require('./sessions');
const { buildPage } = require('./page');

// Optional source of usage limits: start(send) -> stop. Not part of the public package.
let limits;
try { limits = require('./limits'); } catch { /* no limit bars */ }

const POLL_MS = 500;
const BACKGROUNDS = ['site', 'office', 'home'];      // same list as in package.json

class Panel {
  constructor(context) {
    this.media = vscode.Uri.joinPath(context.extensionUri, 'media');
    this.cache = new Map();
    this.connected = hooks.isConnected();
    this.last = '';
    this.timer = setInterval(() => this.update(), POLL_MS);
  }

  dispose() { clearInterval(this.timer); }

  background() {
    const name = vscode.workspace.getConfiguration('handy').get('background');
    return BACKGROUNDS.includes(name) ? name : 'site';
  }

  backgroundUri(webview) {
    const file = this.background();
    return webview.asWebviewUri(vscode.Uri.joinPath(this.media, 'backgrounds', `${file}.webp`)).toString();
  }

  resolveWebviewView(view) {
    this.view = view;
    const { webview } = view;
    webview.options = { enableScripts: true, localResourceRoots: [this.media] };
    webview.onDidReceiveMessage((m) => {
      if (m.type === 'ready') { this.update(true); this.sendLimits(); }
      if (m.type === 'connect') vscode.commands.executeCommand('handy.connect');
      if (m.type === 'nextBackground') vscode.commands.executeCommand('handy.nextBackground');
    });
    const stop = limits && limits.start((data) => { this.limits = data; this.sendLimits(); });
    view.onDidDispose(() => { if (stop) stop(); if (this.view === view) this.view = undefined; });
    webview.html = buildPage({
      uri: (p) => webview.asWebviewUri(vscode.Uri.joinPath(this.media, ...p.split('/'))).toString(),
      csp: webview.cspSource,
      nonce: crypto.randomBytes(16).toString('hex'),
      background: this.backgroundUri(webview),
    });
  }

  update(force) {
    if (!this.view) return;
    const sessions = this.connected ? readSessions(hooks.SESSIONS, this.cache) : [];
    const key = JSON.stringify([this.connected, sessions]);
    if (!force && key === this.last) return;
    this.last = key;
    this.view.webview.postMessage({ type: 'sessions', connected: this.connected, sessions });
    const waiting = sessions.filter((s) => s.state === 'waiting').length;
    this.view.badge = waiting ? { value: waiting, tooltip: 'Claude Code is waiting for you' } : undefined;
  }

  sendLimits() {
    if (this.view && this.limits) this.view.webview.postMessage({ type: 'limits', data: this.limits });
  }

  setConnected(value) { this.connected = value; this.update(true); }

  refreshBackground() {
    if (this.view) this.view.webview.postMessage({ type: 'background', uri: this.backgroundUri(this.view.webview) });
  }
}

const problem = (e) => vscode.window.showErrorMessage(
  `Handy could not change ${hooks.settingsFile()}: ${e.message}. The file was left as it was.`);

// Versions of the Claude Code extension and of the "claude" command, those that are installed.
async function claudeVersions() {
  const extension = vscode.extensions.getExtension('anthropic.claude-code');
  const cli = await new Promise((resolve) => {
    execFile('claude', ['--version'], { timeout: 5000, windowsHide: true }, (e, out) => resolve(e ? '' : String(out).trim()));
  });
  return [extension && extension.packageJSON.version, cli].filter(Boolean);
}

// Connected by an earlier Handy: ask once per version before touching the settings again.
async function offerUpdate(panel, context) {
  if (!panel.connected) return;
  try {
    const { version } = context.extension.packageJSON;
    if (context.globalState.get('offeredUpdate') === version) return;
    const events = hooks.eventsFor(await claudeVersions());
    if (hooks.isCurrent(events)) return;
    const answer = await vscode.window.showInformationMessage(
      `Handy can now show Claude Code's helpers and notice when you stop it. Update his hooks in ${hooks.settingsFile()}? Your other hooks stay untouched.`, 'Update', 'Not now');
    if (!answer) return;
    await context.globalState.update('offeredUpdate', version);
    if (answer !== 'Update') return;
    hooks.connect(events);
    vscode.window.showInformationMessage('Handy\'s hooks are updated.');
  } catch (e) { problem(e); }
}

async function connect(panel) {
  const events = hooks.eventsFor(await claudeVersions());
  const answer = await vscode.window.showInformationMessage('Connect Handy to Claude Code?', {
    modal: true,
    detail: `Handy will add ${events.length} hooks to ${hooks.settingsFile()}. `
      + 'They run a tiny script that notes whether a session is working, waiting or done, how many helpers it has, and its project folder. '
      + 'It never reads your prompts or code and sends nothing anywhere.\n\n'
      + 'Your other hooks stay untouched. To undo: "Handy: Disconnect from Claude Code".',
  }, 'Connect');
  if (answer !== 'Connect') return;
  try {
    hooks.connect(events);
    panel.setConnected(true);
    vscode.window.showInformationMessage('Handy is ready. He will show up with your next message to Claude Code; if not, start a new session.');
  } catch (e) { problem(e); }
}

function disconnect(panel) {
  try {
    hooks.disconnect();
    panel.setConnected(false);
    vscode.window.showInformationMessage('Handy is disconnected: his hooks are removed.');
  } catch (e) { problem(e); }
}

// The panel follows the setting, see onDidChangeConfiguration below.
async function nextBackground(panel) {
  const config = vscode.workspace.getConfiguration('handy');
  const next = BACKGROUNDS[(BACKGROUNDS.indexOf(panel.background()) + 1) % BACKGROUNDS.length];
  const own = (config.inspect('background') || {}).workspaceValue !== undefined;      // a project setting would win over the user's
  try { await config.update('background', next, own ? vscode.ConfigurationTarget.Workspace : vscode.ConfigurationTarget.Global); } catch (e) {
    vscode.window.showErrorMessage(`Handy could not save the background: ${e.message}`);
  }
}

function activate(context) {
  const panel = new Panel(context);
  if (panel.connected) {
    try { hooks.installScript(); } catch { /* the previous copy keeps working */ }
  }
  context.subscriptions.push(
    panel,
    vscode.window.registerWebviewViewProvider('handy.view', panel),
    vscode.commands.registerCommand('handy.connect', () => connect(panel)),
    vscode.commands.registerCommand('handy.disconnect', () => disconnect(panel)),
    vscode.commands.registerCommand('handy.nextBackground', () => nextBackground(panel)),
    vscode.workspace.onDidChangeConfiguration((e) => { if (e.affectsConfiguration('handy.background')) panel.refreshBackground(); }),
    vscode.window.onDidChangeWindowState((s) => {                   // connected or disconnected in another window
      if (s.focused && hooks.isConnected() !== panel.connected) panel.setConnected(!panel.connected);
    }),
  );
  offerUpdate(panel, context);
}

module.exports = { activate };
