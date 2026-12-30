# Handy

A tiny foreman who lives in the VS Code side bar and shows what Claude Code is doing. One look tells you whether Claude is still working, is waiting for your answer, or is done.

<img src="reklama/handy.gif" width="320" alt="Handy walks, welds, gets helpers, waves a red flag and finishes the job">

| Working | With helpers | Waiting for you | Done |
|---|---|---|---|
| <img src="reklama/working.webp" width="200" alt="Handy types on a laptop"> | <img src="reklama/helpers.webp" width="200" alt="Three small helpers around Handy"> | <img src="reklama/waiting.webp" width="200" alt="Handy waits for an answer"> | <img src="reklama/done.webp" width="200" alt="Handy has finished"> |

## Install

**[Get Handy from the VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=Iroh2000.handy)**

You need VS Code and Claude Code, nothing else.

1. Press **Install** on the Marketplace page, or search for `Iroh2000.handy` in the **Extensions** view of VS Code.
2. Open the Handy view (the hard hat icon), press **Connect to Claude Code** and confirm.
3. Send Claude Code a message. If Handy keeps sleeping, start a new session.

Without the Marketplace: download the `.vsix` file from the [latest release](https://github.com/Iroh2000/handy/releases/latest), then in **Extensions** press **…** and choose **Install from VSIX…**.

Tried on Windows. macOS and Linux support is included but not tested yet: [reports are welcome](https://github.com/Iroh2000/handy/issues).

## Privacy

Connecting adds hooks to Claude Code's `settings.json`. Handy never reads your prompts, Claude's answers or your code, and sends nothing anywhere. See [what Handy reads and writes](extension/README.md#what-handy-reads-and-writes) and [how to remove it](extension/README.md#removing-handy).

## Usage limits

Handy does not show your Claude usage limits and never touches your Claude login.

The panel can draw limit bars, but no data source is included. If you want them, you can add one in your own build, at your own responsibility:

- **Where the numbers come from:** Claude Code passes `rate_limits` to your own [status line script](https://code.claude.com/docs/en/statusline), for Pro, Max and Ultra plans, after the first reply in a session. Let that script save the numbers to a file.
- **Where to plug them in:** create `extension/src/limits.js` that exports `start(send)`, reads that file and calls `send({ rows: [{ label: '5h', percent: 42, reset: '18:00' }] })`. `start` returns a function that stops it. Then build Handy as described below.

This has not been tried with Handy yet, and the status line may not run in the VS Code chat panel, only in the terminal.

Please do not read the Claude login token for this. Anthropic's [terms](https://code.claude.com/docs/en/legal-and-compliance) do not let third-party tools collect or use it, even if you agree, so changes that do this will not be accepted here.

## Build it yourself

You need Python 3.12 with Pillow. Node is not needed.

```
pip install pillow
python sborka.py
```

The package appears in `build/`. The extension is in `extension/`, the scripts that draw the character and the backgrounds are in `generator/`. Comments in the scripts are mostly in Russian.

## License

The code is under the MIT License. The character, backgrounds and other artwork are not: all rights reserved. Details are in [LICENSE](LICENSE).

Handy is an independent project. It is not made or endorsed by Anthropic. Claude is a trademark of Anthropic.
