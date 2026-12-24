---
name: orca-reference-sync
description: Keep Orca worktrees linked to tracker records. Use after creating an issue or PR, linking issues as sub-issues/dependencies/blockers, or linking a PR to issues, across any SCM or issue tracker connected to Orca.
---

# Sync tracker references to Orca worktrees

After an issue or PR is created, capture its canonical full URL and register it immediately. After creating or changing issue relationships (sub-issue, dependency, blocker) or linking a PR to issues, run the sync again with the related records' full URLs. For issue relationships, the primary record is the issue being added/linked (for example, the child issue); related records are its parent, blockers, or dependency partners. For a PR, the primary record is the PR and related records are the linked issues. Pass every related issue URL; this works with tracker-specific workflows such as Matt skills without changing those skills.

Run the adjacent `scripts/sync-orca-references.py` with Python 3:

```text
python <skill-directory>/scripts/sync-orca-references.py <record-url> [--related <issue-url> ...]
```

The helper registers the record in the active Orca workspace, then adds it to worktrees that already reference any supplied related issue. It searches the current Orca host, the local host, and saved paired environments; it includes archived worktrees. It only synchronizes Orca references—it does not create, remove, or alter relationships in the tracker. Pass full URLs so the same workflow works across providers. If the tracker has no URL (for example, local Markdown files), skip the helper.

Run it after each creation/link operation, even when there are no related issues (omit `--related`). The helper is idempotent. Report any failure instead of treating the sync as complete.
