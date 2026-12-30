'use strict';
// HTML of the panel. uri(path) turns a path inside media/ into an address the page can load.
const SPRITES = { walk: 6, sleep: 4, cool: 6, banner: 2, flag: 8, watch: 20, dig: 8, write: 8, laptop: 8, rebar: 14, hammer: 6, read: 10, weld: 20, coffee: 10, party: 10, lift: 8, fish: 12 };

function buildPage({ uri, csp, nonce, background }) {
  const sprites = {};
  for (const [name, n] of Object.entries(SPRITES)) {
    sprites[name] = Array.from({ length: n }, (_, i) => uri(`sprites/${name}_${i}.webp`));
  }
  const data = JSON.stringify({ sprites, background }).replace(/</g, '\\u003c');
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src ${csp}; style-src ${csp}; script-src 'nonce-${nonce}';">
<link rel="stylesheet" href="${uri('scene.css')}">
</head>
<body>
<canvas id="scene" role="img" aria-label="Handy"></canvas>
<button id="background-button" title="Next background" aria-label="Next background">
  <svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round" aria-hidden="true"><rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><circle cx="5.2" cy="6" r="1.3"/><path d="M2 12.500l4-3.800 2.500 2.300 2.700-3.500 3.300 4"/></svg>
</button>
<div id="limits" hidden></div>
<div id="connect" hidden>
  <p>Handy can show what Claude Code is doing.</p>
  <button id="connect-button">Connect to Claude Code</button>
</div>
<script nonce="${nonce}">window.HANDY = ${data};</script>
<script nonce="${nonce}" src="${uri('scene.js')}"></script>
</body>
</html>`;
}

module.exports = { buildPage, SPRITES };
