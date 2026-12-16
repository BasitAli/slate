# Usage

## Profiles

Auto: `$PWD` under a profile's `prefix` (or `root`, if `prefix` is unset) selects that profile, else `personal`. The sample name is `work`. Any other `~/.config/slate/<name>.toml` works the same way.

```fish
slate profile                     # show active + default
slate profile work                # pin
slate profile auto                # unpin (cwd / default again)
slate profile default work        # outside that tree (launcher, home) use work
```

Config: `~/.config/slate/<profile>.toml` (not in git — put the real path only here)

```toml
root = "/path/to/work/projects"
# prefix = "/path/to/work"   # optional; defaults to root
```

Root resolution: `--root` → profile `root` → `$PWD`.

## Blocks (cards)

```fish
slate ls                   # open blocks, newest-touched first (every profile)
slate ls --profile work    # one profile
slate ls --all             # + 20 most recently updated (incl. done)
slate show <id|KEY>        # full node JSON — notes[] is append-only history
slate prune [block]        # drop duplicate open agent_sessions (1 keeper)
slate next <block> "…"     # bumps updated
slate note <block> "…"     # appends to notes[]; bumps updated
slate done-block <id|jira:KEY>
```

## Implement

```fish
slate open PROJ-456                                      # kitty+claude (GUI) or this TTY (SSH/headless)
slate open https://…/browse/PROJ-456
slate open https://github.com/…/pull/1                   # review session
slate open 'https://….slack.com/archives/…/p…'         # slack session
slate park <same targets>                                # block only, no session
# or in an existing Claude session — skill runs (records $CLAUDE_CODE_SESSION_ID):
slate start "flaky auth · PROJ-456" --jira PROJ-456 \
  --claude-session "$CLAUDE_CODE_SESSION_ID"
# --block is the card. With both flags the jira is linked onto that block;
# start does not create a second card.
slate start "flaky auth · PROJ-456" --jira PROJ-456 --block <block-id> \
  --claude-session "$CLAUDE_CODE_SESSION_ID"
# → agent_session.refs.claude_session + kitty_pid (OS window). Open focuses kitty_pid if
#   live (Hyprland or Umbriel; see cli/compositors.py), else discovers by UUID, else
#   `claude --resume <uuid>`.
```

## Review

```fish
slate review https://gitlab.com/…/merge_requests/123
slate review 'https://github.com/…/pull/456' --jira PROJ-789
```

Prefer pasting the URL to Claude so the skill can read the PR and link Jira keys.

## Capture (clipboard / no agent)

Parks a block only — does **not** launch Claude. For a session, use `open` with the same token.

```fish
slate capture PROJ-456
slate capture https://…/browse/PROJ-456
slate open https://…/browse/PROJ-456   # session (reuses block if already captured)
```

## Wisp

Merge `examples/wisp-slate-commands.toml` into `~/.config/wisp/commands.toml`, restart `wispd`.
Phrases: *slate list* / *what's on my slate*, *slate open*, *slate capture*, *slate review*.
Each opens kitty and types the CLI (Wisp has no shell-exec). After *open* / *capture* / *review*,
finish the KEY or URL yourself.

## Noctalia panel

```sh
noctalia msg plugins source add slate path /path/to/slate
noctalia msg plugins enable basitali/noctalia-slate
# bar: widget type basitali/noctalia-slate:widget (already in flake noctalia-settings.toml)
noctalia msg panel-toggle basitali/noctalia-slate:panel
```

Copy a Jira / PR/MR / Slack permalink → **Open session** (or **Park only**).
`slate ls --json` feeds the cards.
