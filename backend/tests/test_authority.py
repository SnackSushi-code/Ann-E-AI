import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from anne.authority import APPROVAL, SESSION, Action, Authority, Denied, Request, Result, Role


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.now = 1
        self.lab = Authority("Local", clock=lambda: self.now)
        self.keys = self.lab.bootstrap()
        self.session = self.login()
        self.agents = self.keys.agents
        self.worker = self.agents[Role.WORKER]
        self.req = Request(
            "Local",
            "Task1",
            Action.SIMULATE_CHANGE,
            "Sample",
            (("mode", "test"),),
            "Lab",
            "consequential",
            1,
        )

    def login(self):
        return self.lab.login(self.keys.owner, self.keys.device)

    def route(self, req):
        self.lab.assign(self.session, req)
        for current, recipient in zip(Role, list(Role)[1:]):
            self.lab.delegate(self.agents[current], req, recipient)

    def approved(self):
        self.route(self.req)
        return self.lab.approve(self.session, self.req)

    def test_no_default_identity(self):
        lab = Authority("Test")
        self.assertRaises(Denied, lab.login, None, None)
        self.assertRaises(Denied, lab.recover, None)
        self.assertRaises(Denied, self.lab.bootstrap)
        self.assertRaises(Denied, Authority, "")

    def test_owner_and_device_required(self):
        other = Authority("Peer").bootstrap()
        self.assertRaises(Denied, self.lab.login, other.owner, self.keys.device)
        self.assertRaises(Denied, self.lab.login, self.keys.owner, other.device)
        self.assertRaises(Denied, self.lab.login, self.worker, self.keys.device)
        self.assertRaises(Denied, self.lab.login, bytearray(self.keys.owner), self.keys.device)

    def test_exact_session_expiry(self):
        self.now += SESSION - 1
        self.lab.assign(self.session, self.req)
        self.now += 1
        self.assertRaises(Denied, self.lab.cancel, self.session, self.req.task)

    def test_logout_stops_delegates(self):
        grant = self.approved()
        self.lab.logout(self.session)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_session_expiry_caps_approval(self):
        self.now += SESSION - 1
        grant = self.approved()
        self.now += 1
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_revocation_and_recovery(self):
        grant = self.approved()
        second = self.login()
        self.lab.revoke_device(second)
        self.assertRaises(Denied, self.login)
        self.assertRaises(Denied, self.lab.assign, second, self.req)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)
        self.assertRaises(Denied, self.lab.recover, self.worker)
        fresh = self.lab.recover(self.keys.recovery)
        self.assertRaises(Denied, self.lab.recover, self.keys.recovery)
        self.assertRaises(Denied, self.login)
        session = self.lab.login(fresh.owner, fresh.device)
        request = self.req._replace(task="Fresh")
        self.lab.assign(session, request)
        self.assertRaises(Denied, self.lab.delegate, self.agents[Role.ANNE], request, Role.CEO)

    def test_active_recovery_invalidates_everything(self):
        grant = self.approved()
        self.lab.recover(self.keys.recovery)
        self.assertRaises(Denied, self.lab.advance_policy, self.session)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_restart_discards_authority(self):
        grant = self.approved()
        restarted = Authority("Local")
        fresh = restarted.bootstrap()
        self.assertRaises(Denied, restarted.login, self.keys.owner, self.keys.device)
        self.assertRaises(Denied, restarted.recover, self.keys.recovery)
        self.assertRaises(Denied, restarted.assign, self.session, self.req)
        self.assertRaises(Denied, restarted.simulate, fresh.agents[Role.WORKER], self.req, grant)

    def test_clock_regression(self):
        grant = self.approved()
        self.now = 0
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_owner_alone_assigns_and_controls(self):
        for key in self.agents.values():
            self.assertRaises(Denied, self.lab.assign, key, self.req)
            self.assertRaises(Denied, self.lab.revoke_device, key)
            self.assertRaises(Denied, self.lab.advance_policy, key)

    def test_no_skipping_or_backward_delegation(self):
        self.lab.assign(self.session, self.req)
        anne = self.agents[Role.ANNE]
        self.assertRaises(Denied, self.lab.approve, self.session, self.req)
        self.assertRaises(Denied, self.lab.delegate, anne, self.req, Role.WORKER)
        self.assertRaises(Denied, self.lab.delegate, self.worker, self.req, Role.CEO)
        self.lab.delegate(anne, self.req, Role.CEO)
        self.assertRaises(Denied, self.lab.delegate, anne, self.req, Role.MANAGER)
        self.assertRaises(Denied, self.lab.delegate, self.agents[Role.CEO], self.req, Role.ANNE)

    def test_worker_cannot_delegate_further(self):
        self.route(self.req)
        for recipient in (*Role, None):
            self.assertRaises(Denied, self.lab.delegate, self.worker, self.req, recipient)

    def test_scope_cannot_expand_in_transit(self):
        self.lab.assign(self.session, self.req)
        changed = self.req._replace(target="Other")
        self.assertRaises(Denied, self.lab.delegate, self.agents[Role.ANNE], changed, Role.CEO)

    def test_clarification_and_agent_claims_are_not_approval(self):
        self.route(self.req)
        for key in self.agents.values():
            self.assertRaises(Denied, self.lab.approve, key, self.req)
        for value in (None, True, "yes", self.worker, self.session):
            self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, value)

    def test_approval_and_worker_identity(self):
        self.route(self.req)
        self.assertRaises(Denied, self.lab.approve, self.login(), self.req)
        grant = self.lab.approve(self.session, self.req)
        self.assertRaises(Denied, self.lab.approve, self.session, self.req)
        self.assertRaises(Denied, self.lab.simulate, self.agents[Role.CEO], self.req, grant)
        self.assertIs(self.lab.simulate(self.worker, self.req, grant), Result.SIMULATED)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_every_field_bound(self):
        grant = self.approved()
        replacements = ("Peer", "New", Action.PREVIEW_SAMPLE, "X", (), "Y", "Z", 2)
        for field, value in zip(Request._fields, replacements):
            changed = self.req._replace(**{field: value})
            self.assertRaises(Denied, self.lab.simulate, self.worker, changed, grant)

    def test_invalid_shapes_and_risk(self):
        for req in (
            self.req._replace(parameters=(("x", "a"), ("x", "b"))),
            self.req._replace(parameters=(("z", "a"), ("a", "b"))),
            self.req._replace(parameters=[]),
            self.req._replace(task=""),
            self.req._replace(policy=True),
            self.req._replace(risk="routine"),
            self.req._replace(action="SIMULATE_CHANGE"),
            self.req._replace(node="Peer"),
            tuple(self.req),
        ):
            self.assertRaises(Denied, self.lab.assign, self.session, req)

    def test_expired_approval(self):
        grant = self.approved()
        self.now += APPROVAL
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)

    def test_policy_change_invalidates_old_tasks(self):
        grant = self.approved()
        self.assertEqual(self.lab.advance_policy(self.session), 2)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)
        self.assertRaises(Denied, self.lab.assign, self.session, self.req._replace(task="New"))

    def test_interleaved_tasks_and_cancellation(self):
        grant = self.approved()
        other = self.req._replace(task="Other")
        self.route(other)
        self.assertRaises(Denied, self.lab.simulate, self.worker, other, grant)
        self.assertRaises(Denied, self.lab.cancel, self.worker, self.req.task)
        self.lab.cancel(self.session, self.req.task)
        self.assertRaises(Denied, self.lab.assign, self.session, self.req)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)
        proof = self.lab.approve(self.session, other)
        self.assertIs(self.lab.simulate(self.worker, other, proof), Result.SIMULATED)

    def test_routine_preview_still_requires_assignment(self):
        routine = self.req._replace(action=Action.PREVIEW_SAMPLE, risk="routine")
        self.assertRaises(Denied, self.lab.simulate, self.worker, routine)
        self.route(routine)
        self.assertRaises(Denied, self.lab.approve, self.session, routine)
        self.assertIs(self.lab.simulate(self.worker, routine), Result.PREVIEWED)

    def test_concurrent_single_use(self):
        grant = self.approved()
        barrier = Barrier(2, timeout=10)

        def attempt():
            barrier.wait()
            try:
                return self.lab.simulate(self.worker, self.req, grant)
            except Denied:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            attempts = [pool.submit(attempt) for _ in range(2)]
            self.assertCountEqual([f.result() for f in attempts], [None, Result.SIMULATED])

    def test_minimal_evidence(self):
        grant = self.approved()
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, None)
        self.lab.simulate(self.worker, self.req, grant)
        events = self.lab.events()
        self.assertEqual(events[-2:], (("simulate", "denied"), ("simulate", "accepted")))
        for marker in (repr(grant), repr(self.session), self.req.task, self.req.target):
            self.assertNotIn(marker, repr(events))
        self.assertNotIn(repr(self.keys.owner), repr(self.keys))

    def test_device_rotation(self):
        grant = self.approved()
        self.assertRaises(Denied, self.lab.rotate_device, self.worker)
        fresh = self.lab.rotate_device(self.session)
        self.assertRaises(Denied, self.login)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)
        self.assertRaises(Denied, self.lab.advance_policy, self.session)
        session = self.lab.login(self.keys.owner, fresh)
        self.lab.assign(session, self.req._replace(task="AfterRotation"))

    def test_agent_rotation_invalidates_delegation(self):
        grant = self.approved()
        self.assertRaises(Denied, self.lab.rotate_agent, self.worker, Role.ANNE)
        fresh = self.lab.rotate_agent(self.session, Role.ANNE)
        self.assertRaises(Denied, self.lab.simulate, self.worker, self.req, grant)
        new = self.req._replace(task="AfterRotation")
        self.lab.assign(self.session, new)
        self.assertRaises(Denied, self.lab.delegate, self.agents[Role.ANNE], new, Role.CEO)
        self.lab.delegate(fresh, new, Role.CEO)
