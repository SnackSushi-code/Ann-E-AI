import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from anne.runtime_lab import NodeLab, Operation, Outcome


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.node = NodeLab()
        self.job = self.node.open_job()

    def step(self, units=1):
        return self.node.step(self.job, Operation.COUNT, "fixture/sample", units)

    def test_explicit_outcomes(self):
        for result in Outcome:
            with self.assertRaises(TypeError):
                bool(result)

    def test_operations(self):
        for op in (Operation.NETWORK, Operation.WRITE, Operation.SHELL, "COUNT", None):
            self.assertIs(self.node.step(self.job, op, "fixture/sample", 1), Outcome.DENIED)
        self.assertIs(self.step(), Outcome.COUNTED)

    def test_file_scope(self):
        for path in ("../sample", "fixture/../sample", "/sample", "fixture\\sample", "", None):
            self.assertIs(self.node.step(self.job, Operation.COUNT, path, 1), Outcome.DENIED)

    def test_units(self):
        for units in (True, False, -1, 0, "1", 1.0, None):
            self.assertIs(self.step(units), Outcome.DENIED)
        self.assertIs(self.step(4), Outcome.COUNTED)

    def test_unknown_and_foreign(self):
        for key in (object(), None, [], NodeLab().open_job()):
            self.assertIs(self.node.step(key, Operation.COUNT, "fixture/sample", 1), Outcome.DENIED)
            self.assertFalse(self.node.cancel(key))

    def test_cpu(self):
        for _ in range(3):
            self.assertIs(self.step(), Outcome.COUNTED)
        self.assertIs(self.step(), Outcome.EXHAUSTED)
        self.assertIs(self.step(), Outcome.DENIED)

    def test_memory(self):
        self.assertIs(self.step(3), Outcome.COUNTED)
        self.assertIs(self.step(2), Outcome.EXHAUSTED)
        self.assertIs(self.step(), Outcome.DENIED)

    def test_oversized(self):
        self.assertIs(self.step(10**30), Outcome.EXHAUSTED)

    def test_capacity(self):
        second = self.node.open_job()
        self.assertIsNotNone(second)
        self.assertIsNone(self.node.open_job())
        self.assertTrue(self.node.cancel(second))
        self.assertIsNotNone(self.node.open_job())

    def test_cancellation_is_local(self):
        second = self.node.open_job()
        self.assertTrue(self.node.cancel(self.job))
        self.assertFalse(self.node.cancel(self.job))
        self.assertIs(self.step(), Outcome.DENIED)
        self.assertIs(self.node.step(second, Operation.COUNT, "fixture/sample", 1), Outcome.COUNTED)

    def test_stop(self):
        second = self.node.open_job()
        self.node.stop()
        self.node.stop()
        self.assertIsNone(self.node.open_job())
        self.assertIs(self.step(), Outcome.DENIED)
        self.assertFalse(self.node.cancel(second))

    @patch("anne.runtime_lab.monotonic_ns")
    def test_expiry(self, clock):
        clock.return_value = 0
        self.job = self.node.open_job()
        clock.return_value = self.node.TTL_NS - 1
        self.assertIs(self.step(), Outcome.COUNTED)
        clock.return_value += 1
        self.assertIs(self.step(), Outcome.TIMED_OUT)
        self.assertIs(self.step(), Outcome.DENIED)

    @patch("anne.runtime_lab.monotonic_ns")
    def test_expired_capacity(self, clock):
        clock.return_value = 0
        node = NodeLab()
        node.open_job()
        node.open_job()
        clock.return_value = node.TTL_NS
        self.assertIsNotNone(node.open_job())

    def test_concurrent_budget(self):
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(self.step, [1] * 8))
        self.assertEqual(results.count(Outcome.COUNTED), 3)
        self.assertEqual(results.count(Outcome.EXHAUSTED), 1)
        self.assertEqual(results.count(Outcome.DENIED), 4)
