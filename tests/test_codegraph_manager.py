from __future__ import annotations

import contextlib
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from registry_sync_contract import RegistrySyncContract

TOOL = ROOT / "tools/codegraph-manager/codegraph-manager"
LOADER = SourceFileLoader("codegraph_manager", str(TOOL))
MANAGER = module_from_spec(spec_from_loader(LOADER.name, LOADER))
LOADER.exec_module(MANAGER)


class AgyCodeGraphTest(unittest.TestCase):
    def test_recognizes_enabled_codegraph_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "mcp_config.json"
            config.write_text(json.dumps({"mcpServers": {
                "codegraph": {"command": "codegraph", "args": ["serve", "--mcp"]},
            }}))

            with patch.object(MANAGER, "AGY_CONFIG", config):
                self.assertTrue(MANAGER.agy_configured())

    def test_disabled_or_different_server_needs_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "mcp_config.json"
            for server in (
                {"command": "codegraph", "args": ["serve", "--mcp"], "disabled": True},
                {"command": "other", "args": ["serve", "--mcp"]},
                {"command": "codegraph", "args": ["serve"]},
            ):
                with self.subTest(server=server):
                    config.write_text(json.dumps({"mcpServers": {"codegraph": server}}))
                    with patch.object(MANAGER, "AGY_CONFIG", config):
                        self.assertFalse(MANAGER.agy_configured())

    def test_bootstrap_configures_agy_only_when_needed(self) -> None:
        for configured in (False, True):
            with self.subTest(configured=configured), contextlib.ExitStack() as stack:
                stack.enter_context(patch.object(MANAGER, "ensure_global_ignore"))
                stack.enter_context(patch.object(MANAGER, "codegraph_version", return_value="test"))
                stack.enter_context(patch.object(MANAGER, "agent_configured", return_value=False))
                stack.enter_context(patch.object(MANAGER, "opencode_configured", return_value=False))
                stack.enter_context(patch.object(MANAGER, "grok_configured", return_value=False))
                stack.enter_context(patch.object(MANAGER.shutil, "which", side_effect=lambda name: name if name == "agy" else None))
                stack.enter_context(patch.object(MANAGER, "agy_configured", side_effect=[configured, True]))
                run = stack.enter_context(patch.object(MANAGER, "run"))
                stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

                MANAGER.bootstrap()

                additions = [call.args[0] for call in run.call_args_list if call.args[0][0] == "agy"]
                expected = [] if configured else [["agy", "mcp", "add", "codegraph", "codegraph", "serve", "--mcp"]]
                self.assertEqual(additions, expected)


class BootstrapTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.commands = self.home / "bin"
        self.commands.mkdir()
        (self.commands / "git").symlink_to(shutil.which("git"))
        self.install_codegraph("#!/bin/sh\n")

    def install_codegraph(self, script: str) -> None:
        codegraph = self.commands / "codegraph"
        codegraph.write_text(script)
        codegraph.chmod(0o755)

    def bootstrap(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(TOOL), "bootstrap"],
            text=True,
            capture_output=True,
            env={"HOME": str(self.home), "PATH": str(self.commands)},
        )

    def test_adds_the_rule_to_the_configured_excludes_file(self) -> None:
        settings = self.home / ".gitconfig"
        settings.write_text("[core]\n\texcludesFile = ~/my-ignore\n")
        excludes = self.home / "my-ignore"
        excludes.write_text("*.swp\n")

        result = self.bootstrap()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(excludes.read_text(), "*.swp\n.codegraph/\n")
        self.assertEqual(settings.read_text(), "[core]\n\texcludesFile = ~/my-ignore\n")
        self.assertIn(f"Git excludes: {excludes}\n", result.stdout)

    def test_honours_an_excludes_file_from_the_secondary_git_config(self) -> None:
        (self.home / ".gitconfig").write_text("[user]\n\tname = Example\n")
        secondary = self.home / ".config/git/config"
        secondary.parent.mkdir(parents=True)
        secondary.write_text("[core]\n\texcludesFile = ~/my-ignore\n")

        result = self.bootstrap()

        self.assertIn(f"Git excludes: {self.home / 'my-ignore'}\n", result.stdout)

    def test_configures_the_default_excludes_file_when_none_is_set(self) -> None:
        result = self.bootstrap()

        excludes = self.home / ".config/git/ignore"
        self.assertEqual(excludes.read_text(), ".codegraph/\n")
        self.assertIn(f"excludesFile = {excludes}\n", (self.home / ".gitconfig").read_text())
        self.assertIn(f"Git excludes: {excludes}\n", result.stdout)

    def test_reports_a_failing_command_in_one_line(self) -> None:
        self.install_codegraph("#!/bin/sh\nexit 3\n")

        result = self.bootstrap()

        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stderr, r"\Acodegraph-manager: .*exit status 3\.\n\Z")

    def test_reports_the_captured_cause_of_a_failure(self) -> None:
        (self.home / ".gitconfig").write_text("[core\n")

        result = self.bootstrap()

        self.assertRegex(result.stderr, r"\Acodegraph-manager: .*exit status 128\. .*bad config line 1")

    def test_reports_an_unusable_excludes_file(self) -> None:
        excludes = self.home / "my-ignore"
        excludes.mkdir()
        (self.home / ".gitconfig").write_text("[core]\n\texcludesFile = ~/my-ignore\n")

        result = self.bootstrap()

        self.assertRegex(result.stderr, rf"\Acodegraph-manager: .*{excludes}.*\n\Z")


class CodeGraphRegistryTest(RegistrySyncContract, unittest.TestCase):
    section = "codegraph"
    tool_error = MANAGER.ManagerError

    def setUp(self) -> None:
        super().setUp()
        self.worktree = self.home / ".worktree/demo/app/task"
        (self.worktree / ".codegraph").mkdir(parents=True)
        self.replace_in(MANAGER, "HOME", self.home)
        self.replace_in(MANAGER, "REGISTRY_ROOT", self.registry)
        self.replace_in(MANAGER, "terminate_mcp_processes", lambda root: None)
        self.replace_in(MANAGER, "run", self.successful_run)

    def successful_run(self, args: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(args, 0, stdout="test\n")

    def mark_removed(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            MANAGER.remove(self.worktree)

    def test_grouped_repository_has_its_own_record(self) -> None:
        worktrees = self.home / ".worktree/demo"

        first = MANAGER.registry_path(worktrees / "first/app/task")
        second = MANAGER.registry_path(worktrees / "second/app/task")

        self.assertEqual(first, self.registry / "demo/first/app/task.json")
        self.assertEqual(second, self.registry / "demo/second/app/task.json")
