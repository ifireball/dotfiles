# Personal development environment preferences

## Repository location and Git remotes

- Keep long-lived repository clones under `$HOME/src/<host>/<owner>/<repo>` using `ghq` (for example, `https://github.com/org/repo` lives at `~/src/github.com/org/repo`).
- Before cloning, resolve the repository and check whether it already exists locally. Use the `src-mirror-layout` skill and its bundled `scripts/resolve-repo.sh`; do not reimplement its URL/path logic or clone blindly.
- Clone or sync via `ghq get` using the canonical upstream HTTPS URL. Do not use `git clone`, SSH URLs, or `ghq get -p` for this workflow.
- Treat forks as remotes in the canonical upstream clone, not as separate fork-shaped directories under `~/src`. When a fork exists, use `upstream` for the authoritative repository and `origin` for the user's fork. Do not create or alter remotes without a task need.
- For bare `owner/repo`, assume GitHub. Preserve an explicit host for other services. Use `$HOME/.agents/skills/src-mirror-layout/scripts/resolve-repo.sh` to resolve repository references.
- Work in the resolved clone path. Keep temporary or isolated worktrees separate from long-lived clones.

## CLI tools and mise

- When looking for a CLI tool, always check whether it is already available through `mise` first. Inspect repository tool configuration (such as `mise.toml` or `.tool-versions`) and prefer its pinned versions; otherwise check the current/global mise environment before choosing another source.
- Prefer `mise` for installing or invoking managed tools when appropriate. Do not modify tool configuration or install tools unless the task calls for it; ask before making a user-wide change.
- See the `mise-cli-tools` skill for the CLI-tool discovery workflow.

## Commits and attribution

- Every commit must include a DCO `Signed-off-by: Barak Korren <bkorren@redhat.com>` trailer. Prefer `git commit -s`; never use `--no-signoff`.
- Keep trailer order: commit subject/body, then the single `Signed-off-by:` line, then any agent attribution trailer. Do not duplicate the sign-off or attribution lines in the commit message.
- For commits made with Pi, include an attribution trailer such as `Assisted-by: Pi (<model>)`, after the sign-off.
- After committing, verify the commit message contains exactly one `Signed-off-by:` and that it precedes any attribution trailers. Do not use `git commit --no-verify` unless explicitly requested.

## Prefer direct data access

- Prefer a suitable CLI, API, or other direct tool over a browser for obtaining or manipulating data. For example, use `gh` for GitHub tasks when it supports the needed operation.

## Cloudflare

- When interacting with Cloudflare, use the `cf` CLI unless the project has a Wrangler configuration file.
