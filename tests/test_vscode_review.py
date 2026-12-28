from __future__ import annotations

from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
LOADER = SourceFileLoader("vscode_review", str(ROOT / "tools/vscode-review/vscode-review"))
REVIEW = module_from_spec(spec_from_loader(LOADER.name, LOADER))
LOADER.exec_module(REVIEW)


def install_cli(extensions: Path, version: str, platform_dir: str) -> Path:
    cli = extensions / f"statiolake.vscode-review-relay-{version}-universal/bin/{platform_dir}/review-relay"
    cli.parent.mkdir(parents=True)
    cli.touch()
    return cli


class VscodeReviewTest(unittest.TestCase):
    def test_link_uses_the_published_port_of_code_server(self) -> None:
        serve = {"Web": {
            "host.ts.net:443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:1"}}},
            "host.ts.net:8443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:2"}}},
        }}
        base = REVIEW.base_url(serve, "http://127.0.0.1:2")
        self.assertEqual(REVIEW.folder_url(base, Path("/a b")), "https://host.ts.net:8443/?folder=/a%20b")
        with self.assertRaises(REVIEW.ReviewError):
            REVIEW.base_url(serve, "http://127.0.0.1:3")

    def test_reads_port_and_socket_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.yaml"
            config.write_text("bind-addr: 127.0.0.1:2\nauth: none\n")
            self.assertEqual(REVIEW.bind_target(config), "http://127.0.0.1:2")
            config.write_text("socket: /run/code.sock\n")
            self.assertEqual(REVIEW.bind_target(config), "unix:/run/code.sock")

    def test_skips_stale_and_malformed_sessions_and_prefers_the_deepest_folder(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            sessions = root / "sessions"
            sessions.mkdir()
            for port, folder, created in ((1, root, "3"), (2, root / "repo", "1"), (3, root / "repo", "2"),
                                          (4, root / "repo-other", "4")):
                (sessions / f"{port}.json").write_text(json.dumps({
                    "endpoint": f"https://host/proxy/{port}/", "workspaceFolders": [str(folder)], "createdAt": created}))
            (sessions / "broken.json").write_text("{")
            (sessions / "list.json").write_text("[]")
            (sessions / "folders.json").write_text(json.dumps({"endpoint": "https://host/proxy/5/", "workspaceFolders": 1}))

            def is_alive(endpoint: str) -> bool:
                return not endpoint.endswith(":3")

            with patch.object(REVIEW, "is_alive", is_alive):
                self.assertEqual(REVIEW.find_endpoint(root / "repo/src", sessions), "http://127.0.0.1:2")
                with self.assertRaises(REVIEW.ReviewError):
                    REVIEW.find_endpoint(Path("/elsewhere"), sessions)

    def test_finds_the_newest_cli_for_this_platform(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            extensions = Path(directory)
            install_cli(extensions, "0.4.10", "linux-arm64")
            install_cli(extensions, "0.4.3", "linux-amd64")
            newest = install_cli(extensions, "0.4.10", "linux-amd64")
            with patch.object(REVIEW.sys, "platform", "linux"), patch.object(REVIEW.platform, "machine", lambda: "x86_64"):
                self.assertEqual(REVIEW.find_cli(extensions), newest)
            with patch.object(REVIEW.sys, "platform", "darwin"), patch.object(REVIEW.platform, "machine", lambda: "arm64"):
                with self.assertRaises(REVIEW.ReviewError):
                    REVIEW.find_cli(extensions)

    def test_relay_runs_the_cli_with_the_loopback_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(REVIEW, "find_endpoint", lambda folder: "http://127.0.0.1:7"), \
                patch.object(REVIEW, "find_cli", lambda: Path("/cli/review-relay")), \
                patch.object(REVIEW.os, "execv") as execv:
            self.assertEqual(REVIEW.main(["-C", directory, "relay", "comments", "list", "--unresolved"]), 0)
        execv.assert_called_once_with("/cli/review-relay", [
            "/cli/review-relay", "--endpoint", "http://127.0.0.1:7", "comments", "list", "--unresolved"])


if __name__ == "__main__":
    unittest.main()
