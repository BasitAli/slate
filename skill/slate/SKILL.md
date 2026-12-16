---
name: slate
description: >
  Track work on the user's slate ledger (block cards linked to Jira, agent sessions, PRs).
  Use when starting work on a Jira id, pasting a PR/MR review URL, updating next steps/notes,
  or finishing a block of work, and first thing in any session whose prompt asks to link it to a
  slate block. Runs the `slate` CLI.
---

# slate skill

`slate` is on PATH. Profiles: `work` (cwd under that profile's `prefix` or `root`) vs `personal`. Any other name in `~/.config/slate/<name>.toml` works the same way.
Cards are **blocks**; children (jira, sessions, PRs) link to the block.

## Session launched by `slate open` — link first, always

The seed prompt ends with “link this session to slate block <BID> and its Jira issue”.
Do this before any other work, in this conversation’s Bash:

1. Find the Jira key: in the seed itself (“Start working on KEY”), or for a PR/MR seed from the
   PR title → body → branch (`[A-Z][A-Z0-9]+-\d+`).
2. ```bash
   SID=$(slate start "short title · KEY" --jira KEY --block BID \
     --claude-session "$CLAUDE_CODE_SESSION_ID")
   ```
   `--block` is the card. `--jira` links the key onto that card; it does not create another block.
   No key found: drop `--jira`, and `slate note BID "no jira key in PR"`.
3. `slate show BID`: its neighbors must list the `jira` and this `agent_session`.

## Implement — user says they’re working on a Jira

1. Resolve root: path they named, else omit `--root` (CLI uses profile config / `$PWD`).
2. From **this** conversation’s Bash (so `CLAUDE_CODE_SESSION_ID` is set), run:
   ```bash
   SID=$(slate start "short title · KEY" --jira KEY [--root DIR] \
     --claude-session "$CLAUDE_CODE_SESSION_ID")
   ```
   (`--jira` ensures block + jira child and links the session. `--claude-session` stores
   this chat’s UUID on the `agent_session` as `refs.claude_session` so later `slate open`
   can `claude --resume` the same conversation. If the env var is already set, `slate start`
   records it even without the flag — still pass the flag when you can.)
3. Print/remember the slate session id (stdout) and block id (stderr `block=`). Confirm with
   `slate show "$SID"` that `refs.claude_session` is present; if missing, re-run start with
   the flag or set it via `slate start` only after the env is visible in Bash.
4. Progress: `slate note <block-id> "…"`, `slate next <block-id> "…"`.
5. Finish the effort: `slate done-block <block-id>` or `slate done-block jira:KEY`.
   Session-only: `slate done <session-id>` (does not close the whole card).

## User says “mark the slate done” / “mark the session done”

Either phrasing means **close the card**: run `slate done-block <block-id>` (or
`slate done-block jira:KEY`), not just `slate done <session-id>`. Use the block this
conversation linked to; if unsure, find it with `slate ls` / `slate show`. Confirm with
`slate show <block-id>` that the block is done.

**Linking the Claude conversation id is the agent’s job** (this skill). `slate open` already
stores `kitty_pid` on the `agent_session` for the window it launched; `slate start` **updates
that same open session** with `refs.claude_session` (+ refreshes `kitty_pid`) — do not expect
a second session node. The CLI must not invent links by guessing random kitty windows.

## Review — user pastes a PR/MR URL

1. Fetch PR metadata (`gh` / `glab` / page): title, body, branch.
2. Extract Jira keys with `[A-Z][A-Z0-9]+-\d+` (title → body → branch).
3. ```bash
   BID=$(slate review 'https://…' [--jira KEY])
   ```
4. For each extra key not passed as `--jira`:
   ```bash
   J=$(slate add jira KEY)
   slate link "$BID" "$J"
   ```
5. If no key found: leave a note `slate note "$BID" "no jira key in PR"`.
6. Only `slate start … --block "$BID"` if they want agent help on the review.

## Linking more artifacts

`slate add slack|pagerduty REF` then `slate link <block> <id>`.
