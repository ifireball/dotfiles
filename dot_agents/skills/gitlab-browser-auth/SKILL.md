---
name: gitlab-browser-auth
description: >-
  Recover GitLab HTTPS authentication when fetch, pull, or push fails because
  credentials are missing or browser login does not start. Use when the
  GitLab credential helper has no token or a non-interactive Git command
  cannot prompt for credentials.
---

# GitLab browser authentication

## Workflow

1. Identify the GitLab host from the failing remote URL without printing any embedded credentials. Keep the existing remote URL and credential-helper configuration unless the user asks to change them.
2. Check `glab auth status --hostname <host>`. If authentication is already valid, retry the original Git operation once.
3. If `glab` has no valid token, start the OAuth flow in a user-visible Orca terminal, not a non-interactive shell. Load and follow the `orca-cli` skill for terminal creation and interaction. Prefer Orca's internal browser by setting `BROWSER` to the resolved Orca CLI executable. First ensure the same worktree has an Orca browser tab; if none exists, create one with `orca browser tab create --url https://<host> --json`. Run:

   ```sh
   BROWSER=<resolved Orca CLI executable> glab auth login --hostname <host> --api-host <host> --api-protocol https --web --git-protocol https
   ```

   Include other known host settings as flags to avoid prompts. If a prompt already shows a default, press Enter to accept it rather than typing the displayed value again. If the browser launcher reports no paired desktop but the login process prints an authorization URL, keep that process alive and navigate the existing Orca tab to the printed URL; do not start another login while its callback listener is running. Let the user complete authorization in the browser. Never ask the user to paste a password, token, or authorization code into chat.
4. Wait for the login command to finish, then verify `glab auth status --hostname <host>`. Retry the original Git operation only after authentication succeeds.
5. If the browser flow fails or needs an administrator-configured OAuth application, stop and report the sanitized error and required next step. Do not weaken authentication, alter remotes, or replace credential helpers without the user's request.
