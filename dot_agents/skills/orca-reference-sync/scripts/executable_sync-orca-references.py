#!/usr/bin/env python3
"""Register a tracker record in Orca and propagate it to related worktrees."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from typing import Any
from urllib.parse import urlparse

FIND_LIMIT = 10_000


class OrcaError(RuntimeError):
    pass


def orca_command() -> list[str]:
    configured = os.environ.get("ORCA_CLI_COMMAND")
    if configured:
        command = shlex.split(configured, posix=os.name != "nt")
    elif os.environ.get("ORCA_DEV_REPO_ROOT"):
        command = ["orca-dev"]
    elif sys.platform.startswith("linux"):
        command = ["orca-ide"]
    else:
        command = ["orca"]

    if not command or shutil.which(command[0]) is None:
        raise OrcaError(
            f"Orca CLI not found: {command[0] if command else 'empty command'}. "
            "Run this helper from an Orca agent session or set ORCA_CLI_COMMAND."
        )
    return command


def call_orca(
    command: list[str], arguments: list[str], environment: str | None = None
) -> dict[str, Any]:
    argv = [*command, *arguments]
    if environment is not None:
        argv.extend(["--environment", environment])
    argv.append("--json")

    completed = subprocess.run(argv, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise OrcaError(f"Orca command failed ({completed.returncode}): {detail}")
    try:
        response = json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise OrcaError(f"Orca returned invalid JSON: {error}") from error
    if not response.get("ok"):
        error = response.get("error", {})
        raise OrcaError(
            f"Orca command failed ({error.get('code', 'unknown')}): "
            f"{error.get('message', 'no error message')}"
        )
    result = response.get("result")
    if not isinstance(result, dict):
        raise OrcaError("Orca returned a response without a result object")
    return result


def target_scopes(command: list[str]) -> list[str | None]:
    """Return the current host, local Orca, and each saved paired environment."""
    selected = os.environ.get("ORCA_ENVIRONMENT")
    if selected:
        scopes: list[str | None] = [selected, "local"]
    elif os.environ.get("ORCA_PAIRING_CODE"):
        # The pairing code is the current route; the CLI applies it when no
        # --environment override is supplied.
        scopes = [None, "local"]
    else:
        scopes = ["local"]

    result = call_orca(command, ["environment", "list"])
    for entry in result.get("environments", []):
        if not isinstance(entry, dict):
            continue
        selector = entry.get("id") or entry.get("name")
        if isinstance(selector, str) and selector:
            scopes.append(selector)

    unique: list[str | None] = []
    seen: set[str] = set()
    for scope in scopes:
        key = "<default>" if scope is None else scope
        if key not in seen:
            seen.add(key)
            unique.append(scope)
    return unique


def worktree_links(
    command: list[str], related_urls: list[str]
) -> set[tuple[str | None, str]]:
    links: set[tuple[str | None, str]] = set()
    related_urls = list(dict.fromkeys(related_urls))
    if not related_urls:
        return links

    for scope in target_scopes(command):
        for url in related_urls:
            result = call_orca(
                command,
                [
                    "reference",
                    "find",
                    url,
                    "--include-archived",
                    "--limit",
                    str(FIND_LIMIT),
                ],
                scope,
            )
            if result.get("truncated"):
                raise OrcaError(
                    f"Reference search was truncated for {url} in "
                    f"{scope or 'the current Orca environment'}; refusing an incomplete sync."
                )
            for match in result.get("matches", []):
                workspace = match.get("workspace", {})
                workspace_id = workspace.get("id")
                if workspace.get("kind") == "worktree" and isinstance(
                    workspace_id, str
                ):
                    links.add((scope, f"id:{workspace_id}"))
    return links


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise OrcaError(f"Expected a full HTTP(S) tracker URL: {url}")


def sync(record_url: str, related_urls: list[str]) -> int:
    for url in [record_url, *related_urls]:
        validate_url(url)
    command = orca_command()
    # The default route is intentional: it is the Orca runtime hosting this
    # agent, so `active` resolves to the worktree the agent is operating in.
    call_orca(command, ["reference", "add", record_url, "--worktree", "active"])

    links = worktree_links(command, related_urls)
    for scope, selector in sorted(
        links, key=lambda link: (link[0] or "", link[1])
    ):
        call_orca(
            command,
            ["reference", "add", record_url, "--worktree", selector],
            scope,
        )
    return len(links)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record_url", help="Full URL of the created/linked issue or PR")
    parser.add_argument(
        "--related",
        action="append",
        default=[],
        metavar="ISSUE_URL",
        help="Related issue URL; repeat for each parent, blocker, dependency, or linked issue",
    )
    args = parser.parse_args(argv)

    try:
        count = sync(args.record_url, args.related)
    except OrcaError as error:
        print(f"Orca reference sync failed: {error}", file=sys.stderr)
        return 1

    print(
        f"Registered {args.record_url} in the active Orca workspace and "
        f"{count} related worktree(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
