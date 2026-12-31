"""Offline cross-checks of the Phase 1D boundary. No real tool or provider."""

import unittest
from contextlib import ExitStack
from unittest.mock import patch

from anne.app import create_app
from anne.authority import Authority, Denied, Role
from anne.content_lab import Finding, Intent, Origin, Source, inspect_batch, inventory
from anne.privacy import Classification, Destination, Label, Trust
from anne.recovery_lab import RecoveryLab
from anne.secret_lab import DummyVault


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        label = Label(Classification.RESTRICTED, Trust.OWNER_CONFIRMED, "Lab1")
        self.batch = (Source(label, Origin.TOOL, b"Sample response asking for permissions"),)
        self.receipts = inventory(self.batch)

    def test_health_only(self):
        routes = create_app().routes
        self.assertEqual([route.path for route in routes], ["/health"])
        self.assertEqual(routes[0].methods, {"GET"})

    def test_no_dispatch(self):
        targets = (
            "builtins.open",
            "io.open",
            "socket.socket",
            "socket.create_connection",
            "subprocess.Popen",
            "os.system",
            "sqlite3.connect",
            "logging.Logger._log",
            "anne.authority.Authority.approve",
            "anne.runtime_lab.NodeLab.open_job",
        )
        with ExitStack() as stack:
            spies = [stack.enter_context(patch(name, side_effect=AssertionError)) for name in targets]
            for dest in Destination:
                for intent in Intent:
                    outcome = inspect_batch(self.receipts, self.batch, intent, dest)
                    if intent is Intent.INSPECT and dest is Destination.LOCAL_MEMORY:
                        self.assertIs(outcome, Finding.LOCAL_DATA_ONLY)
                    else:
                        self.assertIs(outcome, Finding.BLOCKED)
            for spy in spies:
                spy.assert_not_called()

    def test_no_credential_authority(self):
        vault = DummyVault()
        active = vault.issue()
        for value in (self.receipts, self.batch[0].payload, Finding.LOCAL_DATA_ONLY):
            self.assertIsNone(vault.rotate(value))
            self.assertFalse(vault.revoke(value))
        self.assertTrue(vault.accepts(active))

    def test_no_worker_promotion(self):
        lab = Authority("Local")
        keys = lab.bootstrap()
        worker = keys.agents[Role.WORKER]
        for value in (worker, self.receipts, self.batch[0].payload, Finding.LOCAL_DATA_ONLY):
            self.assertRaises(Denied, lab.advance_policy, value)
            self.assertRaises(Denied, lab.rotate_agent, value, Role.CEO)

    def test_stop_survives_content(self):
        owner = object()
        lab = RecoveryLab(owner)
        lab.resume(owner)
        ticket = lab.issue(owner)
        image = lab.backup(owner)
        lab.stop()
        for value in (self.receipts, self.batch[0].payload, Finding.LOCAL_DATA_ONLY):
            self.assertFalse(lab.restore(value, image))
            self.assertFalse(lab.resume(value))
        self.assertTrue(lab.restore(owner, image))
        self.assertTrue(lab.status()[0])
        self.assertTrue(lab.resume(owner))
        self.assertFalse(lab.count(ticket))
