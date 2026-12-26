from __future__ import annotations

from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
import fcntl
import json
from pathlib import Path
import tempfile
import threading
from typing import IO
from unittest.mock import patch


WAIT_LIMIT = 5


class RegistrySyncContract:
    section: str
    tool_error: type[Exception]

    def mark_removed(self) -> None:
        raise NotImplementedError

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.registry = self.home / ".worktree/.registry"
        self.record = self.registry / "demo/app/task.json"
        self.lock = self.registry / "demo/app/task.json.lock"
        self.record.parent.mkdir(parents=True)
        self.record.write_text('{"status": "active"}\n')
        self.contention = threading.Semaphore(0)
        self.replace_in(fcntl, "flock", self.observed_flock(fcntl.flock))

    def replace_in(self, owner: object, name: str, replacement: object) -> None:
        patcher = patch.object(owner, name, replacement)
        patcher.start()
        self.addCleanup(patcher.stop)

    def observed_flock(self, flock):
        def lock_reporting_contention(handle: IO[str], operation: int) -> None:
            try:
                flock(handle, operation | fcntl.LOCK_NB)
            except BlockingIOError:
                self.contention.release()
                flock(handle, operation)

        return lock_reporting_contention

    @contextmanager
    def held_lock(self) -> Iterator[None]:
        with self.lock.open("a+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield

    @contextmanager
    def lock_replaced_during_wait(self, executor: ThreadPoolExecutor) -> Iterator[Future[None]]:
        with ExitStack() as replacement:
            with self.held_lock():
                update = executor.submit(self.mark_removed)
                self.assert_updater_waits()
                self.lock.unlink()
                replacement.enter_context(self.held_lock())

            yield update

    def lock_is_held(self) -> bool:
        with self.lock.open() as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True

        return False

    def observe_lock_removal(self) -> list[bool]:
        held_at_removal: list[bool] = []
        unlink = Path.unlink

        def observed_unlink(path: Path, missing_ok: bool = False) -> None:
            if path == self.lock:
                held_at_removal.append(self.lock_is_held())

            unlink(path, missing_ok=missing_ok)

        self.replace_in(Path, "unlink", observed_unlink)
        return held_at_removal

    def assert_updater_waits(self) -> None:
        self.assertTrue(self.contention.acquire(timeout=WAIT_LIMIT), "updater did not wait for the lock")

    def assert_registry_contains(self, *paths: Path) -> None:
        files = [path for path in self.registry.rglob("*") if path.is_file()]
        self.assertCountEqual(files, paths)

    def test_update_leaves_only_the_record(self) -> None:
        self.mark_removed()

        self.assertEqual(json.loads(self.record.read_text())[self.section]["status"], "removed")
        self.assert_registry_contains(self.record)

    def test_lock_is_still_held_when_its_file_is_removed(self) -> None:
        held_at_removal = self.observe_lock_removal()

        self.mark_removed()

        self.assertEqual(held_at_removal, [True])

    def test_malformed_record_fails_without_leaving_a_lock(self) -> None:
        self.record.write_text("{")

        with self.assertRaises(self.tool_error):
            self.mark_removed()

        self.assert_registry_contains(self.record)

    def test_record_archived_while_waiting_is_not_recreated(self) -> None:
        archived = self.registry / ".archive/demo/app/task--removed.json"
        archived.parent.mkdir(parents=True)

        with ThreadPoolExecutor() as executor:
            with self.held_lock():
                update = executor.submit(self.mark_removed)
                self.assert_updater_waits()
                self.record.rename(archived)
                self.lock.unlink()

            update.result(timeout=WAIT_LIMIT)

        self.assert_registry_contains(archived)

    def test_waiter_respects_a_lock_recreated_after_unlink(self) -> None:
        with ThreadPoolExecutor() as executor:
            with self.lock_replaced_during_wait(executor) as update:
                self.assert_updater_waits()
                self.record.write_text('{"status": "cleanup_pending"}\n')
                self.lock.unlink()

            update.result(timeout=WAIT_LIMIT)

        record = json.loads(self.record.read_text())
        self.assertEqual(record["status"], "cleanup_pending")
        self.assertEqual(record[self.section]["status"], "removed")
        self.assert_registry_contains(self.record)
