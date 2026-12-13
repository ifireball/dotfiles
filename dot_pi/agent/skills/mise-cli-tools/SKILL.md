---
name: mise-cli-tools
description: >-
  Find, select, install, or invoke command-line tools while respecting the user's
  preference for mise. Use whenever a task needs an unfamiliar CLI, a CLI is
  missing, or the user asks how to obtain or manage a CLI tool.
---

# CLI tools with mise

1. Identify the executable needed and check whether it is already on `PATH`.
2. Inspect the repository's tool declarations (`mise.toml`, `.mise.toml`, `.tool-versions`, or documented setup) and prefer its pinned version.
3. Check whether the needed tool is managed or available through mise before considering another installation method. Use `mise which <tool>` to locate the active executable; use `mise exec -- <tool> ...` when a mise-managed tool needs to be run in the current project environment.
4. If the tool is absent, inspect the project's setup/CI documentation and consult mise's own help/registry for the correct tool identifier and supported source. Do not guess a package name or installation command.
5. Do not install a tool or change project/global mise configuration unless the user requested setup or the task clearly requires it. Ask before making a user-wide change; prefer a project-scoped declaration when that is what the repo expects.
6. After setup, verify the executable and version using the project's expected command.
