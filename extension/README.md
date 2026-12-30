# Handy

A tiny foreman who lives in your side bar and shows what Claude Code is doing.

One look at the panel tells you whether Claude is still working, is waiting for your answer, or is done.

![Handy walks, welds, gets helpers, waves a red flag and finishes the job](https://raw.githubusercontent.com/Iroh2000/handy/main/reklama/handy.gif)

| Claude Code | Handy |
|---|---|
| is working | walks around, digs, welds, types, reads |
| runs subagents | small helpers join him, the label shows how many |
| needs your permission | waves a red flag, then looks at his watch; the Handy icon shows a number |
| is done | puts on sunglasses, says "done!", then has a coffee or goes fishing |
| was stopped by you, or is idle | takes a nap |

Every open session gets its own foreman with the name of its project folder.

| Working | With helpers | Waiting for you | Done |
|---|---|---|---|
| ![Handy types on a laptop](https://raw.githubusercontent.com/Iroh2000/handy/main/reklama/working.webp) | ![Three small helpers around Handy](https://raw.githubusercontent.com/Iroh2000/handy/main/reklama/helpers.webp) | ![Handy waits for an answer](https://raw.githubusercontent.com/Iroh2000/handy/main/reklama/waiting.webp) | ![Handy has finished](https://raw.githubusercontent.com/Iroh2000/handy/main/reklama/done.webp) |

## Getting started

1. Open the Handy view (the hard hat icon in the activity bar).
2. Press **Connect to Claude Code** and confirm.
3. Send Claude Code a message. If Handy keeps sleeping, start a new session.

It works with Claude Code in VS Code and in the terminal. The picture button in the corner of the panel switches between the construction site, the office and the cozy home.

## What Handy reads and writes

- **Connecting adds hooks to Claude Code's `settings.json`.** They run a tiny script that comes with Handy. Your other hooks are not changed.
- **The script notes** the session number, the project folder, whether the session is working, waiting or done, and how many helpers it has. The notes are in `.handy` in your home folder.
- **A copy of `settings.json`** from before connecting is kept in the same folder on your computer.
- **Handy never reads** your prompts, Claude's answers or your code.
- **Handy sends nothing anywhere.** It has no network access code, no account and no statistics.

## Removing Handy

Run **Handy: Disconnect from Claude Code** from the Command Palette to remove the hooks. Uninstalling the extension also removes them, together with the `.handy` folder, after VS Code restarts.

## Good to know

- Noticing that you pressed Esc or Stop needs Claude Code 2.1.335 or later. With older versions Handy falls asleep after about 20 minutes.
- Handy has been tried on Windows. macOS and Linux support is included but not tested yet.
- Something wrong or unclear? [Tell us on GitHub](https://github.com/Iroh2000/handy/issues).

## License

The code is under the MIT License. The character, backgrounds and other artwork are not: all rights reserved. Details are in `LICENSE.txt`.

Handy is an independent project. It is not made or endorsed by Anthropic. Claude is a trademark of Anthropic.
