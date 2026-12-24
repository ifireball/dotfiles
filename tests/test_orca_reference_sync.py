import importlib.util
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = (
    Path(__file__).parents[1]
    / "dot_agents/skills/orca-reference-sync/scripts/executable_sync-orca-references.py"
)
spec = importlib.util.spec_from_file_location("orca_reference_sync", SCRIPT)
sync_module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(sync_module)


def response(result, ok=True, error=None):
    return json.dumps({"ok": ok, "result": result, "error": error})


class OrcaReferenceSyncTests(unittest.TestCase):
    def test_registers_primary_and_propagates_to_worktrees_on_each_host(self):
        local_workspace = "repo-local::/work/alpha"
        remote_workspace = "repo-remote::/work/beta"
        calls = []

        def run(argv, capture_output, text, check):
            calls.append(argv)
            command = argv[1:]
            environment = None
            if "--environment" in command:
                index = command.index("--environment")
                environment = command[index + 1]
                command = command[:index] + command[index + 2 :]
            if command[:2] == ["environment", "list"]:
                output = response({"environments": [{"id": "paired"}]})
            elif command[:2] == ["reference", "find"]:
                if environment == "local":
                    output = response(
                        {
                            "truncated": False,
                            "matches": [
                                {"workspace": {"kind": "worktree", "id": local_workspace}},
                                {"workspace": {"kind": "folder", "id": "folder-1"}},
                            ],
                        }
                    )
                elif environment == "paired":
                    output = response(
                        {
                            "truncated": False,
                            "matches": [
                                {"workspace": {"kind": "worktree", "id": remote_workspace}}
                            ],
                        }
                    )
                else:
                    self.fail(f"unexpected reference search target: {environment}")
            elif command[:2] == ["reference", "add"]:
                output = response({})
            else:
                self.fail(f"unexpected Orca command: {command}")
            return subprocess.CompletedProcess(argv, 0, output, "")

        with patch.dict(
            "os.environ",
            {"ORCA_CLI_COMMAND": "orca", "ORCA_ENVIRONMENT": "", "ORCA_PAIRING_CODE": ""},
            clear=False,
        ), patch.object(sync_module.subprocess, "run", side_effect=run):
            self.assertEqual(
                sync_module.sync(
                    "https://scm.example/acme/project/pull/81",
                    ["https://issues.example/acme/project/42"],
                ),
                2,
            )

        additions = [call for call in calls if call[1:3] == ["reference", "add"]]
        self.assertEqual(len(additions), 3)
        self.assertIn("active", additions[0])
        self.assertIn(f"id:{local_workspace}", additions[1])
        self.assertIn("--environment", additions[1])
        self.assertIn(f"id:{remote_workspace}", additions[2])
        self.assertIn("paired", additions[2])

    def test_fails_instead_of_claiming_a_truncated_search_succeeded(self):
        calls = []

        def run(argv, capture_output, text, check):
            calls.append(argv)
            command = argv[1:]
            if "--environment" in command:
                index = command.index("--environment")
                command = command[:index] + command[index + 2 :]
            if command[:2] == ["environment", "list"]:
                output = response({"environments": []})
            elif command[:2] == ["reference", "find"]:
                output = response({"truncated": True, "matches": []})
            elif command[:2] == ["reference", "add"]:
                output = response({})
            else:
                self.fail(f"unexpected Orca command: {command}")
            return subprocess.CompletedProcess(argv, 0, output, "")

        with patch.dict(
            "os.environ",
            {"ORCA_CLI_COMMAND": "orca", "ORCA_ENVIRONMENT": "", "ORCA_PAIRING_CODE": ""},
            clear=False,
        ), patch.object(sync_module.subprocess, "run", side_effect=run):
            with self.assertRaisesRegex(sync_module.OrcaError, "truncated"):
                sync_module.sync(
                    "https://scm.example/acme/project/pull/81",
                    ["https://issues.example/acme/project/42"],
                )

        self.assertTrue(any(call[1:3] == ["reference", "add"] for call in calls))

    def test_rejects_non_url_before_touching_orca(self):
        with patch.object(sync_module.subprocess, "run") as run:
            with self.assertRaisesRegex(sync_module.OrcaError, r"full HTTP\(S\)"):
                sync_module.sync("#42", [])
        run.assert_not_called()

    def test_no_related_records_only_registers_active_worktree(self):
        calls = []

        def run(argv, capture_output, text, check):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 0, response({}), "")

        with patch.dict("os.environ", {"ORCA_CLI_COMMAND": "orca"}, clear=False), patch.object(
            sync_module.subprocess, "run", side_effect=run
        ):
            self.assertEqual(
                sync_module.sync("https://issues.example/acme/project/42", []), 0
            )

        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][1:6], ["reference", "add", "https://issues.example/acme/project/42", "--worktree", "active"])


if __name__ == "__main__":
    unittest.main()
