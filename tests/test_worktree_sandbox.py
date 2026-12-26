from __future__ import annotations

from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/worktree-sandbox/worktree-sandbox"
LOADER = SourceFileLoader("worktree_sandbox", str(TOOL))
SANDBOX = module_from_spec(spec_from_loader(LOADER.name, LOADER))
LOADER.exec_module(SANDBOX)
sys.path.insert(0, str(ROOT / "tests"))
from registry_sync_contract import RegistrySyncContract


def run_plan(home: Path, worktree: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(TOOL), "plan", str(worktree)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "HOME": str(home)},
    )


class WorktreeSandboxPlanTest(unittest.TestCase):
    def test_plan_reads_local_profile(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory).resolve()
            worktree = home / ".worktree/demo/app/task"
            worktree.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(worktree)], check=True)
            profile = home / ".worktree/.profiles/demo/app/sandbox.toml"
            profile.parent.mkdir(parents=True)
            profile.write_text('[commands]\nverify = "make verify"\n')

            result = run_plan(home, worktree)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"Profile: {profile}", result.stdout)
        self.assertIn("Verify: make verify", result.stdout)


class SandboxProfileTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "application"
        self.root.mkdir()
        (self.root / ".nvmrc").write_text("14\n")
        (self.root / "package.json").write_text(json.dumps({
            "scripts": {"build": "nest build", "start": "nest start"},
            "dependencies": {"@prisma/client": "^3.15.2"},
        }))
        self.profile = Path(self.directory.name) / "sandbox.toml"

    def plan(self, profile):
        with patch.object(SANDBOX, "load_profile", return_value=(self.profile, profile)):
            return SANDBOX.infer_plan(self.root)

    def test_npm_lock_keeps_locked_install_and_npm_commands(self):
        (self.root / "package-lock.json").write_text("{}")
        plan = self.plan({})
        self.assertEqual(plan["commands"]["setup"], ["npm ci"])
        self.assertEqual(plan["commands"]["build"], ["npm run build"])
        self.assertEqual(plan["commands"]["start"], "npm run start")
        self.assertEqual(plan["runtime"]["packageManager"], "npm")

    def test_explicit_pnpm_declaration_takes_precedence_over_legacy_lock(self):
        (self.root / "package-lock.json").write_text("{}")
        (self.root / "package.json").write_text(json.dumps({"packageManager": "pnpm@10.17.1"}))
        plan = self.plan({})
        self.assertEqual(plan["commands"]["setup"], ["pnpm install --frozen-lockfile"])
        self.assertEqual(plan["runtime"]["packageManagerVersion"], "10.17.1")

    def test_profile_selects_the_package_manager(self):
        plan = self.plan({"runtime": {"npm": "10.9.0"}})
        self.assertEqual(plan["runtime"]["packageManager"], "npm")
        self.assertEqual(plan["runtime"]["packageManagerVersion"], "10.9.0")

    def test_pnpm_lock_takes_precedence_over_a_stale_npm_lock(self):
        (self.root / "package-lock.json").write_text("{}")
        (self.root / "pnpm-lock.yaml").write_text("")
        self.assertEqual(self.plan({})["runtime"]["packageManager"], "pnpm")

    def test_unsupported_package_manager_still_yields_a_plan(self):
        (self.root / "package.json").write_text(json.dumps({"packageManager": "yarn@4.0.0"}))
        self.assertEqual(self.plan({})["runtime"]["packageManager"], "pnpm")

    def test_start_is_refused_while_the_previous_application_is_alive(self):
        failed = subprocess.CompletedProcess([], 1)
        with patch.object(SANDBOX, "sandbox_exec", return_value=failed), \
                patch.object(SANDBOX.subprocess, "Popen") as popen:
            with self.assertRaises(SANDBOX.SandboxError):
                SANDBOX.start_application(self.plan({}))
        popen.assert_not_called()

    def test_readiness_wait_uses_the_configured_timeout(self):
        plan = self.plan({"application": {"readinessTimeout": 180}})
        plan["state_dir"] = self.directory.name
        clock = iter([0, 179, 181])
        with patch.object(SANDBOX, "stop_application"), \
                patch.object(SANDBOX.subprocess, "Popen"), \
                patch.object(SANDBOX.time, "monotonic", side_effect=lambda: next(clock)), \
                patch.object(SANDBOX.time, "sleep"), \
                patch.object(SANDBOX, "host_port", return_value=None) as probe:
            with self.assertRaisesRegex(SANDBOX.SandboxError, "Readiness timed out"):
                SANDBOX.start_application(plan)
        self.assertEqual(probe.call_count, 1)

    def test_start_script_waits_for_the_application_to_exit(self):
        done = Path(self.directory.name) / "done"
        ready = Path(self.directory.name) / "ready"
        server = Path(self.directory.name) / "server.sh"
        server.write_text(
            f"trap 'sleep 0.5; touch {done}; exit 0' TERM\ntouch {ready}\nwhile :; do sleep 0.1; done\n"
        )
        # The wrapper exits on TERM without forwarding it, as package managers can.
        app = f"bash -c 'bash {server} & wait'"
        plan = self.plan({"commands": {"start": app}})
        plan["state_dir"] = str(Path(self.directory.name) / "state")
        with patch.object(SANDBOX, "observed_status", return_value="unknown"):
            SANDBOX.write_generated_files(plan)
        process = subprocess.Popen(["bash", str(SANDBOX.state_paths(plan)["start"])])
        self.addCleanup(process.kill)
        deadline = time.monotonic() + 10
        while not ready.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        process.terminate()
        process.wait(timeout=10)
        self.assertTrue(done.exists())

    def test_legacy_runtime_is_pinned_by_external_profile(self):
        (self.root / "package-lock.json").write_text("{}")
        plan = self.plan({"runtime": {"node": "14.20.1", "npm": "6.14.17"},
                          "application": {"port": 4000, "readiness": "/graphql", "readinessTimeout": 180}})
        self.assertEqual(plan["runtime"]["node"], "14.20.1")
        self.assertEqual(plan["runtime"]["packageManagerVersion"], "6.14.17")
        self.assertIn("node14.20.1-npm6.14.17", plan["template"])
        self.assertEqual(plan["application"]["readinessTimeout"], 180)

    def test_postgres_locale_comes_from_the_profile(self):
        plan = self.plan({"services": {"postgres": {"image": "postgres:17-alpine", "locale": "C"}}})
        plan["state_dir"] = str(Path(self.directory.name) / "state")
        with patch.object(SANDBOX, "observed_status", return_value="unknown"):
            SANDBOX.write_generated_files(plan)
        compose = (Path(plan["state_dir"]) / "compose.yml").read_text()
        self.assertIn('POSTGRES_INITDB_ARGS: "--encoding=UTF8 --locale=C"', compose)

    def test_postgres_image_is_external_and_state_is_private(self):
        (self.root / "package-lock.json").write_text("{}")
        plan = self.plan({"services": {"postgres": {"image": "postgres:12.11-alpine"}}})
        plan["state_dir"] = str(Path(self.directory.name) / "state")
        with patch.object(SANDBOX, "observed_status", return_value="unknown"):
            SANDBOX.write_generated_files(plan)
        compose = (Path(plan["state_dir"]) / "compose.yml").read_text()
        self.assertIn("image: postgres:12.11-alpine", compose)
        self.assertNotIn("POSTGRES_INITDB_ARGS", compose)
        self.assertEqual((Path(plan["state_dir"]) / "state.json").stat().st_mode & 0o777, 0o600)
        self.assertEqual((Path(plan["state_dir"]) / "sandbox.env").stat().st_mode & 0o777, 0o600)

    def test_stop_preserves_generated_connection_settings(self):
        plan = self.plan({})
        plan["state_dir"] = str(Path(self.directory.name) / "state")
        plan["env"]["GRAPHQL_ENDPOINT"] = "http://host.docker.internal:32949/graphql"
        with patch.object(SANDBOX, "observed_status", return_value="running"):
            SANDBOX.write_generated_files(plan)
        env_path = Path(plan["state_dir"]) / "sandbox.env"
        before = env_path.read_bytes()
        plan["env"].pop("GRAPHQL_ENDPOINT")

        with patch.object(SANDBOX, "sandbox_exists", return_value=False), \
                patch.object(SANDBOX, "sync_registry"), \
                patch.object(SANDBOX, "stop_process_group"), \
                patch.object(SANDBOX, "observed_status", return_value="stopped"):
            SANDBOX.stop(plan)

        self.assertEqual(env_path.read_bytes(), before)
        state = json.loads((Path(plan["state_dir"]) / "state.json").read_text())
        self.assertEqual(state["status"], "stopped")
        self.assertEqual(state["env"]["GRAPHQL_ENDPOINT"], "http://host.docker.internal:32949/graphql")


class SandboxRegistryTest(RegistrySyncContract, unittest.TestCase):
    section = "sandbox"
    tool_error = SANDBOX.SandboxError

    def setUp(self) -> None:
        super().setUp()
        self.replace_in(SANDBOX, "REGISTRY_ROOT", self.registry)
        self.replace_in(SANDBOX, "observed_status", lambda plan: "absent")

    def mark_removed(self) -> None:
        SANDBOX.sync_registry({
            "project": "demo", "repo": "app", "task": "task",
            "sandbox": "demo-app-task", "template": "test",
        })


if __name__ == "__main__":
    unittest.main()
