import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from anne.runtime_lab import NodeLab, Operation, Outcome
from anne.secret_lab import DummyVault


class LabRegressionTests(unittest.TestCase):
    def test_rotate_against_revoke(self):
        node = DummyVault()
        handle = node.issue()
        barrier = Barrier(2)

        def attempt(action):
            barrier.wait(timeout=5)
            return action(handle)

        with ThreadPoolExecutor(2) as pool:
            fresh, revoked = pool.map(attempt, (node.rotate, node.revoke))
        self.assertNotEqual(fresh is not None, revoked)
        self.assertFalse(node.accepts(handle))
        self.assertEqual(node.accepts(fresh), not revoked)

    def test_strict_request_types(self):
        class Resource(str):
            pass

        class Units(int):
            pass

        class Ticket:
            pass

        lab = NodeLab()
        job = lab.open_job()
        path = "fixture/sample"
        for key, target, units in ((Ticket(), path, 1), (job, Resource(path), 1), (job, path, Units(1))):
            self.assertIs(lab.step(key, Operation.COUNT, target, units), Outcome.DENIED)
        self.assertIs(lab.step(job, Operation.COUNT, path, 4), Outcome.COUNTED)
