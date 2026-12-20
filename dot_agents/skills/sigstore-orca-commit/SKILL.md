---
name: sigstore-orca-commit
description: >-
  Complete Git commits signed by Sigstore gitsign through Orca's embedded browser. Use when preparing a commit with gpg.format=x509 and gpg.x509.program=gitsign or orca-gitsign, or when a Sigstore authorization tab appears.
---

# Sigstore commits in Orca

Use this workflow when Git signing invokes Sigstore's interactive browser flow. The local `orca-gitsign` wrapper routes the authorization URL into an Orca tab; the model handles the page.

## Run the signing flow

1. Confirm the repository is configured for signed commits (`commit.gpgsign`, `gpg.format`, and `gpg.x509.program`) and read the repository's effective `user.email`. Use that exact address as the identity to select.
2. Start the requested `git commit` in the background, capturing its output and exit status in a private temporary directory (`umask 077`). Record the PID and temporary directory so the commit can remain waiting while you inspect the browser.
3. Find the new Orca tab with `orca tab list --json`; inspect it with `orca snapshot --page <page-id> --interactive`. Keep the page ID and use fresh refs from the snapshot. Do not copy the signed URL's query string into chat, logs, or another command.
4. Continue automatically only on `https://oauth2.sigstore.dev`'s Sigstore authorization page when its identity choices include exactly the repository's configured `user.email` and the action is the expected **Grant Access** button. Select that exact identity, then click **Grant Access**.
5. If the expected identity is absent, the origin or page differs, or the page asks for credentials, MFA, a passkey, or anything else unexpected, leave the commit waiting and alert the user. Do not guess or choose a substitute identity.
6. Wait for the browser callback and the commit process to finish. Check its exit status and verify the resulting commit with `gitsign verify` against the expected committer identity and configured OIDC connector. Close only the tab created for this signing flow, then remove the temporary output directory.

A GitHub re-authentication prompt may appear when its session expires. Ask the user to complete that step; after it returns to the expected Sigstore authorization page, resume at step 3.
