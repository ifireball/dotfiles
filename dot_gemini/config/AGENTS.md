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
