# Changelog

## 0.2.24 — 2026-12-17

### Fixed

- The panel Done button keeps its click handler across a list refresh and
  runs `slate done-block` from the click.

## 0.2.23 — 2026-12-17

### Changed

- Profile names come from `~/.config/slate/<name>.toml` and the data directories.
  The sample profile is `work`. `personal` stays the fallback.

## 0.2.22 — 2026-12-17

### Changed

- A profile is chosen from `prefix` in `~/.config/slate/<name>.toml`,
  or from `root` when `prefix` is unset. Sample configs use placeholder paths.

## 0.2.21 — 2026-12-14

### Fixed

- The panel play button (and a click on the card body) runs `slate open`
  directly, with no callback, then closes the panel. Routing the click through
  the service and closing the panel in the same click never started a session.

## 0.2.20 — 2026-12-14

### Fixed

- `slate start --jira KEY --block ID` keeps that block and links the jira onto
  it. `--jira` used to win and create a second card whenever the key was not
  already on an open block. `--jira` alone still finds or creates a block.

## 0.2.19 — 2026-12-14

### Added

- `slate open` raises an existing kitty on Umbriel as well as Hyprland. Compositor
  backends live in `cli/compositors.py` (`available` + `focus_pid`); append one to
  `COMPOSITORS` for another compositor. A backend is selected only when its socket
  exists, so a leftover `XDG_CURRENT_DESKTOP` does not focus the wrong session.
  Umbriel uses `window-focus-warp` so the pointer follows the kitty onto the
  other monitor.

### Fixed

- The panel play button closes the panel after queueing `slate open`. The
  service runs the command (it outlives the panel), and the kitty is no longer
  focused underneath the panel layer.

## 0.2.18 — 2026-12-08

### Changed

- `slate ls` human-readable output redesigned as spaced cards with 256-color styling,
  colored pill tags for child nodes (`jira`, `pr`, `claude session`, `slack`, `pagerduty`),
  freshness-colored relative dates, and terminal-wrapped `next` steps (with numbered list
  formatting). Added `--color {auto,always,never}`; `slate ls --json` is unchanged.

## 0.2.17 — 2026-11-30

### Fixed

- `slate open` over SSH / headless (no `DISPLAY` / `WAYLAND_DISPLAY`) runs Claude in the
  current TTY instead of spawning kitty.
- `slate open` `fish -lc` now `cd`s into the block root inside `-c` so the work-tree tools
  PATH hook runs after hm-session-vars (kitty was flashing then exiting: `claude` missing).

## 0.2.16 — 2026-11-24

### Fixed

- `slate open` launches kitty via `uwsm app --` when available, so sessions live in
  `app-graphical.slice` and survive Noctalia/`sd-switch` restarts (bare `Popen` kept them
  in `noctalia.service`'s cgroup). Falls back to plain kitty if `uwsm` is missing.

## 0.2.15 — 2026-11-24

### Added

- Block `updated` timestamp (bumped on note / next / status / link; derived for older cards)
- `ls` / panel sort by `updated` descending; show the date on each card

## 0.2.14 — 2026-11-18

### Added

- `slate prune [block]` — one open `agent_session` per block; also runs on open/start/focus
- `ls` `sess` chip only for **open** agent_sessions

## 0.2.13 — 2026-11-18

### Changed

- Store `agent_session.kitty_pid` on launch; Open focuses that first (covers `/slate` seed chats without `--resume` on cmdline). UUID discover remains fallback. `slate start` updates the existing open session instead of always adding another.

## 0.2.12 — 2026-11-18

### Added

- Open focuses an existing Hyprland kitty already running that `claude_session` (else `--resume`)

## 0.2.11 — 2026-11-18

### Added

- `slate start --claude-session` / `$CLAUDE_CODE_SESSION_ID` → `refs.claude_session`; Open uses `claude --resume <uuid>`
- Skill: agent must record conversation id (CLI still must not invent kitty/env links)

## 0.2.10 — 2026-11-18

### Fixed

- Panel Open watches `request` immediately (was polling, looked dead)
- Card Open uses block id + continue / `claude --continue` (was re-running park+“Start working on”)

## 0.2.9 — 2026-11-18

### Fixed

- `slate open` launches via `fish -lc` so PATH tracks login fish (no hardcoded bin dirs)

## 0.2.8 — 2026-11-18

### Fixed

- `slate open` prepends `~/.local/bin` + `~/.npm-global/bin` so Noctalia-launched sessions find switchboard/twg

## 0.2.7 — 2026-11-18

### Changed

- Bar label **My Slate (N)**; panel cards use kitty dark palette fills

## 0.2.6 — 2026-11-18

### Fixed

- **`slate open` from launcher/home** uses `slate profile default` instead of
  personal/`$HOME`
- Kitty windows from `slate open` get the same random dark bg/tab tint as interactive fish
  (claude is launched directly, so `kitty-window-bg.fish` never ran)

### Added

- `slate profile default <name>` — fallback when cwd matches no profile

## 0.2.5 — 2026-11-18

### Changed

- No auto clipboard watch — paste into **`/slate`** yourself

## 0.2.4 — 2026-11-18

### Changed

- Clipboard offer opened the **`/slate` launcher** instead of notify-send (reverted in 0.2.5)

## 0.2.3 — 2026-11-18

### Added

- Launcher provider **`/slate`**: new todo, open panel, jump to open blocks;
  paste Jira/PR/Slack (or KEY) → Open session / Park only

## 0.2.2 — 2026-11-18

### Changed

- Bar pill shows **My Slate** label; sits at bar `start` (top of the right bar)
- noctalia-slate panel cards match sticky-notes style (filled `surface_container`,
  radius 8, separator, outline sm actions)

## 0.2.1 — 2026-11-17

### Changed

- Clipboard / `slate open`: **Jira, PR/MR, and Slack** all open a Claude session (primary);
  **Park only** via `slate park` or the notify action
- Slack permalinks recognized (`*.slack.com/archives/…`)

## 0.2.0 — 2026-11-17

### Added

- **noctalia-slate** bar widget + panel (block cards) + service
- Clipboard watch → `notify-send` **Add to slate** / **Open session** (opt-out `clipboard_offer`)
- `slate ls --json` for the panel

### Changed

- Phase 2 UI marked in progress on ROADMAP

## 0.1.0 — 2026-11-17

### Added

- Repo skeleton: README, ROADMAP, docs (plans/journeys/usage), examples
- Phase 1 **CLI** (`cli/slate`): profiles, block cards, start/add/link/note/next/done/done-block,
  review (URL), capture (jira), open (kitty + claude seed), show/ls
- Claude **skill** (`skill/slate`) for implement + review journeys
- **noctalia-slate** stub + `catalog.toml`
- **CLI:** `ls`/`show` search every profile (cwd no longer hides another profile); `open` accepts browse URLs;
  capture help clarifies no session
- **Wisp** sample macros (`examples/wisp-slate-commands.toml`) — launch kitty + type `slate …`
  (no Wisp `exec` action)
