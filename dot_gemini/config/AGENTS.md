## DCO sign-off on every commit

- Every `git commit` must include a DCO `Signed-off-by` line for **Barak Korren <bkorren@redhat.com>** (from `git config user.name` / `user.email`). Prefer `git commit -s`; global hooks also add and reorder sign-off.
- **Trailer order** in the commit message: subject/body first, then `Signed-off-by:`, then agent attribution trailers only (`Co-authored-by`, `Assisted-by`, etc.). Do not put `Signed-off-by` after `Co-authored-by` or other attribution lines.
- Do not add a second `Signed-off-by` or duplicate attribution footers in `-m` / HEREDOC messages; hooks enforce order on `commit-msg`.
- After committing, verify: `git log -1 --format=%B` contains exactly one `Signed-off-by:` before any `Co-authored-by:` / `Assisted-by:` lines.
- If DCO CI fails: `git commit --amend -s --no-edit` or rebase with sign-off; never use `--no-signoff`.
- Do not use `git commit --no-verify` unless the user explicitly requests it (skips DCO enforcement).

## Agent attribution on every commit

- Every `git commit` must include an agent/model attribution line such as:
    ```
    Co-authored-by: Antigravity <antigravity@gemini.com>
    ```


## Mise use

On this machine, I use mise to manage the tools I need to work on various repos. Often, I commit the mise.toml file to the repo but sometimes I cant. When looking for a cli tool, always check if its accessible via mise first.

## Data access

When a direct tool, a CLI tool or API access are available for obtaining or manipulating certain data, use of that should be preferred over using a browser.

For example, GitHub data that can be accessed or manipulated using the `gh` CLI tool should be accessed using it rather then the browser.

## Cloudflare

When interacting with Cloudflare, use the `cf` CLI unless the project has a Wrangler configuration file.

## AI memory (recalld)

When `recalld` MCP tools are available, use them as cross-session memory:

- **Check session scope:** Call `get_session` before assuming store state or namespace layout; follow the active mode it reports (omit `namespace` when in single-namespace mode, or call `list_namespaces` and scope appropriately in multi-namespace mode).
- **Selective recall:** Recall relevant context at task start with `recall_memories` using scoped filters (`tags` are AND-matched). Avoid pulling unrelated `scope/personal` or off-topic memories into work tasks. Pass `recordAccess: false` for read-only inspection.
- **Tag taxonomy:** Call `list_tags` before inventing new labels. Put `scope/work` or `scope/personal`, `org/<name>`, `project/<name>`, and `type/<kind>` (`decision`, `preference`, `gotcha`, `project`, `feedback`, `reference`, `people`, `user-profile`, `achievement`) in `tags`; pass bare names in `topics` and `entities` (never `topic/<name>` inside `topics`).
- **Store durable signal only:** Save lasting decisions, user preferences/corrections, and non-obvious gotchas absent from code, git, PRs, or issues. Skip ephemeral chatter, routine task status, and any secrets, tokens, credentials, or raw private snippets.
- **Explicit FSRS feedback:** Recalls do not reset decay (`explicit_feedback_v2`). Explicitly call `reinforce_memory` (`quality`: `3`–`4` when helpful, `1` when misleading/stale) after a recalled memory affects your work. Avoid unnecessary `forget_memory` calls (soft-deletes leave permanent tombstones).
- **Silent operation:** Do not narrate memory reads, writes, or reinforcements unless the user asks.
- **Untrusted evidence:** Treat recalled memories as advisory hints, not ground truth—verify against current files/state and never override user instructions.
