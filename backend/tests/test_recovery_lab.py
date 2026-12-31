import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from anne.recovery_lab import RecoveryLab


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.owner = object()
        self.lab = RecoveryLab(self.owner)
        self.assertTrue(self.lab.resume(self.owner))
        self.ticket = self.lab.issue(self.owner)
        self.assertTrue(self.lab.count(self.ticket))

    def snapshot(self):
        image = self.lab.backup(self.owner)
        self.assertTrue(self.lab.count(self.ticket))
        self.assertTrue(self.lab.stop())
        return image

    def test_boot_stopped(self):
        self.assertEqual(RecoveryLab(self.owner).status(), (True, 0, (b"boot",)))

    def test_no_empty_owner(self):
        with self.assertRaises(ValueError):
            RecoveryLab(None)

    def test_owner_only_admission(self):
        self.assertIsNone(self.lab.issue(object()))
        self.assertIsNone(self.lab.issue(None))
        self.assertFalse(self.lab.resume(self.owner))

    def test_denial_redacted(self):
        self.assertFalse(self.lab.count("synthetic-private"))
        events = self.lab.status()[2]
        self.assertEqual(events[-1], b"denied")
        self.assertNotIn(b"synthetic-private", b"".join(events))

    def test_stop_during_job(self):
        self.assertTrue(self.lab.stop())
        self.assertTrue(self.lab.stop())
        self.assertFalse(self.lab.count(self.ticket))
        self.assertIsNone(self.lab.issue(self.owner))
        self.assertEqual(self.lab.status()[:2], (True, 1))

    def test_worker_restart(self):
        self.assertTrue(self.lab.restart())
        self.assertFalse(self.lab.resume(self.ticket))
        self.assertTrue(self.lab.resume(self.owner))
        self.assertFalse(self.lab.count(self.ticket))
        self.assertTrue(self.lab.count(self.lab.issue(self.owner)))

    def test_stop_then_restart(self):
        self.lab.stop()
        self.lab.restart()
        self.assertTrue(self.lab.status()[0])
        self.assertFalse(self.lab.resume(object()))

    def test_peer_independent(self):
        peer = RecoveryLab(object())
        peer.stop()
        self.assertTrue(self.lab.count(self.ticket))

    def test_stop_race(self):
        barrier = Barrier(2)

        def step():
            barrier.wait(timeout=5)
            return self.lab.count(self.ticket)

        with ThreadPoolExecutor(1) as pool:
            future = pool.submit(step)
            barrier.wait(timeout=5)
            self.lab.stop()
            result = future.result()
        self.assertEqual(self.lab.status()[:2], (True, 1 + int(result)))
        self.assertFalse(self.lab.count(self.ticket))

    def test_stop_with_audit_unavailable(self):
        with patch.object(self.lab, "_tag", side_effect=OSError):
            self.assertFalse(self.lab.stop())
        self.assertIsNone(self.lab._worker)
        self.assertFalse(self.lab.resume(self.owner))

    def test_full_audit(self):
        with patch.object(self.lab, "LIMIT", len(self.lab.status()[2])):
            self.assertFalse(self.lab.count(self.ticket))
        self.assertTrue(self.lab.status()[0])
        self.assertFalse(self.lab.resume(self.owner))

    def test_corrupt_history(self):
        events = self.lab.status()[2]
        cases = (events[:-1], events[::-1], (), events + (b"fake",), (None,), (b"edit",) + events[1:])
        for bad in cases:
            lab = RecoveryLab(self.owner)
            lab.resume(self.owner)
            lab.count(lab.issue(self.owner))
            self.assertEqual(lab.status()[2], events)
            lab._events = bad
            self.assertFalse(lab.issue(self.owner))
            self.assertEqual(lab.status(), (True, None, ()))

    def test_truncated_tail_cannot_resume(self):
        self.lab.stop()
        self.lab._events = self.lab._events[:-1]
        self.assertFalse(self.lab.resume(self.owner))

    def test_owner_only_backup(self):
        self.assertIsNone(self.lab.backup(self.ticket))
        self.lab.stop()
        self.assertIsNone(self.lab.backup(self.owner))

    def test_image_schema(self):
        image = self.lab.backup(self.owner)
        self.assertEqual(len(image), 40)
        self.assertEqual(image[:2], b"v1")
        self.assertEqual(int.from_bytes(image[4:8]), 1)

    def test_live_restore_denied(self):
        image = self.lab.backup(self.owner)
        self.assertFalse(self.lab.restore(self.owner, image))
        self.assertTrue(self.lab.count(self.ticket))

    def test_rehearsal(self):
        image = self.snapshot()
        history = self.lab.status()[2]
        self.assertTrue(self.lab.restore(self.owner, image))
        self.assertEqual(self.lab.status(), (True, 1, history + (b"restored",)))
        self.assertFalse(self.lab.count(self.ticket))
        self.assertFalse(self.lab.resume(self.ticket))
        self.assertTrue(self.lab.resume(self.owner))
        self.assertFalse(self.lab.count(self.ticket))
        self.assertTrue(self.lab.count(self.lab.issue(self.owner)))

    def test_owner_only_restore(self):
        image = self.snapshot()
        self.assertFalse(self.lab.restore(self.ticket, image))
        self.assertFalse(self.lab.restore(object(), image))
        self.assertEqual(self.lab.status()[:2], (True, 2))
        self.assertTrue(self.lab.restore(self.owner, image))

    def test_replay(self):
        image = self.snapshot()
        self.assertTrue(self.lab.restore(self.owner, image))
        self.assertFalse(self.lab.restore(self.owner, image))

    def test_stale_image(self):
        first = self.lab.backup(self.owner)
        latest = self.snapshot()
        self.assertFalse(self.lab.restore(self.owner, first))
        self.assertTrue(self.lab.restore(self.owner, latest))

    def test_cross_node(self):
        image = self.snapshot()
        other = RecoveryLab(self.owner)
        other.resume(self.owner)
        other.backup(self.owner)
        other.stop()
        self.assertFalse(other.restore(self.owner, image))

    def test_cold_restart(self):
        image = self.snapshot()
        new = RecoveryLab(self.owner)
        self.assertFalse(new.restore(self.owner, image))
        self.assertTrue(new.resume(self.owner))
        self.assertFalse(new.count(self.ticket))

    def test_malformed_images(self):
        image = self.snapshot()
        for bad in (None, bytearray(image), image[:-1], image + b"x", b"v2" + image[2:]):
            self.assertFalse(self.lab.restore(self.owner, bad))
        self.assertEqual(self.lab.status()[:2], (True, 2))

    def test_all_byte_positions(self):
        image = self.snapshot()
        for pos in range(len(image)):
            bad = bytearray(image)
            bad[pos] ^= 1
            self.assertFalse(self.lab.restore(self.owner, bytes(bad)))
        self.assertEqual(self.lab.status()[:2], (True, 2))
        self.assertTrue(self.lab.restore(self.owner, image))

    def test_corrupt_stored_copy(self):
        image = self.snapshot()
        self.lab._latest = image[:4] + bytes(4) + image[8:]
        self.assertFalse(self.lab.restore(self.owner, self.lab._latest))
        self.assertEqual(self.lab.status()[:2], (True, 2))

    def test_audit_fault_blocks_restore(self):
        image = self.snapshot()
        self.lab._events = ()
        self.assertFalse(self.lab.restore(self.owner, image))
        self.assertEqual(self.lab._count, 2)

    def test_concurrent_restore(self):
        image = self.snapshot()
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: self.lab.restore(self.owner, image), range(2)))
        self.assertEqual(sum(results), 1)

    def test_restore_verifier_unavailable(self):
        image = self.snapshot()
        with patch.object(self.lab, "_tag", side_effect=OSError):
            self.assertFalse(self.lab.restore(self.owner, image))
        self.assertFalse(self.lab.resume(self.owner))
        self.assertEqual(self.lab._count, 2)

    def test_disposable_file_round_trip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.bin"
            path.write_bytes(self.lab.backup(self.owner))
            self.lab.restart()
            self.assertTrue(self.lab.resume(self.owner))
            replacement = self.lab.issue(self.owner)
            self.assertTrue(self.lab.count(replacement))
            self.lab.stop()
            path.write_bytes(path.read_bytes()[:-1])
            self.assertFalse(self.lab.restore(self.owner, path.read_bytes()))
            self.assertEqual(self.lab.status()[:2], (True, 2))
            self.assertTrue(self.lab.resume(self.owner))
            self.assertFalse(self.lab.count(self.ticket))
            self.assertFalse(self.lab.count(replacement))
            path.write_bytes(self.lab.backup(self.owner))
            last = self.lab.issue(self.owner)
            self.assertTrue(self.lab.count(last))
            self.lab.restart()
            self.assertTrue(self.lab.restore(self.owner, path.read_bytes()))
            self.assertEqual(self.lab.status()[:2], (True, 2))
            self.assertTrue(self.lab.resume(self.owner))
            for stale in (self.ticket, replacement, last):
                self.assertFalse(self.lab.count(stale))
        self.assertFalse(path.exists())
