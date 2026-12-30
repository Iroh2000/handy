'use strict';
// VS Code runs this after the extension is removed.
const fs = require('fs');
const hooks = require('./hooks');

try {
  hooks.disconnect();
  fs.rmSync(hooks.HOME, { recursive: true, force: true });
} catch { /* settings.json is unreadable: leave the script in place so the hooks do not fail */ }
