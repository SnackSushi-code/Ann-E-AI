import unittest
from concurrent.futures import ThreadPoolExecutor

from anne.secret_lab import DummyVault


class SecretTests(unittest.TestCase):
    def setUp(self):
        self.node = DummyVault()
        self.key = self.node.issue()

    def test_issue_once(self):
        self.assertIsNone(self.node.issue())
        self.assertTrue(self.node.accepts(self.key))

    def test_rotation(self):
        fresh = self.node.rotate(self.key)
        self.assertFalse(self.node.accepts(self.key))
        self.assertIsNone(self.node.rotate(self.key))
        self.assertFalse(self.node.revoke(self.key))
        self.assertTrue(self.node.accepts(fresh))

    def test_revocation(self):
        self.assertTrue(self.node.revoke(self.key))
        self.assertFalse(self.node.revoke(self.key))
        self.assertFalse(self.node.accepts(self.key))
        self.assertIsNone(self.node.rotate(self.key))
        self.assertIsNone(self.node.issue())

    def test_empty(self):
        empty = DummyVault()
        self.assertFalse(empty.accepts(None))
        self.assertIsNone(empty.rotate(None))
        self.assertFalse(empty.revoke(None))

    def test_other_node_and_restart(self):
        other = DummyVault()
        self.assertFalse(other.accepts(self.key))
        self.assertFalse(self.node.accepts(other.issue()))
        self.assertIsNone(other.rotate(self.key))

    def test_racing_rotation(self):
        with ThreadPoolExecutor(2) as pool:
            keys = list(pool.map(self.node.rotate, [self.key, self.key]))
        self.assertEqual(sum(k is not None for k in keys), 1)
        self.assertEqual(sum(self.node.accepts(k) for k in keys), 1)

    def test_log_allowlist(self):
        marker = "fixture-only\nextra"
        with self.assertLogs("anne.secret_lab", level="INFO") as capture:
            node = DummyVault()
            key = node.issue()
            node.issue()
            node.accepts(key)
            node.accepts(marker)
            node.rotate(marker)
            node.revoke(marker)
            fresh = node.rotate(key)
            node.revoke(fresh)
        expected = [
            "issued",
            "issue_denied",
            "accepted",
            "denied",
            "rotation_denied",
            "revocation_denied",
            "rotated",
            "revoked",
        ]
        self.assertEqual([r.getMessage() for r in capture.records], expected)
        self.assertTrue(all(not r.args and not r.exc_info for r in capture.records))
        for value in (marker, repr(key), repr(fresh)):
            self.assertNotIn(value, str(capture.output))
