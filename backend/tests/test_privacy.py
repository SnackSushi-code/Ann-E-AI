import unittest
from dataclasses import FrozenInstanceError, replace
from itertools import product

from anne.privacy import Classification, Decision, Destination, Label, Trust, evaluate, preview


class PrivacyTests(unittest.TestCase):
    def setUp(self):
        self.public = Label(Classification.PUBLIC, Trust.OWNER_CONFIRMED, "Doc1")
        self.private = Label(Classification.RESTRICTED, Trust.UNTRUSTED, "Doc2")

    def test_all_classes_and_trust_levels(self):
        for category, trust, target in product(Classification, Trust, Destination):
            with self.subTest(category=category, trust=trust, target=target):
                item = Label(category, trust, "Doc3")
                expected = Decision.DENY_DISABLED
                if target is Destination.LOCAL_MEMORY:
                    expected = Decision.LOCAL_ONLY
                self.assertIs(evaluate((item,), target), expected)

    def test_no_external_sink_receives_restricted_fixture(self):
        fixture = b"synthetic restricted input"
        batch = (self.public, self.private)
        self.assertEqual(preview(batch, Destination.LOCAL_MEMORY, fixture), fixture)
        for target in (Destination.CLOUD, Destination.PEER, Destination.PUBLIC_ARTIFACT):
            self.assertIsNone(preview(batch, target, fixture))
        self.assertIsNone(preview(batch, Destination.STORAGE, fixture))
        self.assertIsNone(preview(batch, Destination.LOG, fixture))
        self.assertIsNone(preview((), Destination.LOCAL_MEMORY, fixture))

    def test_denials_cannot_be_mistaken_for_truthy_permission(self):
        for decision in Decision:
            with self.assertRaises(TypeError):
                bool(decision)

    def test_mixed_batches_preserve_inputs(self):
        for batch in ((self.public, self.private), (self.private, self.public)):
            for target in Destination:
                if target is not Destination.LOCAL_MEMORY:
                    self.assertIs(evaluate(batch, target), Decision.DENY_DISABLED)
            self.assertEqual({label.source_id for label in batch}, {"Doc1", "Doc2"})

    def test_invalid_class_trust_or_provenance_blocks_entire_batch(self):
        invalid = [
            None,
            Label("PUBLIC", Trust.VERIFIED, "Doc1"),
            Label(Classification.PUBLIC, "OWNER_CONFIRMED", "Doc1"),
            Label("UNKNOWN", Trust.UNTRUSTED, "Doc1"),
        ]
        for source in (None, "", " ", "a" * 65, "line\nbreak", "é", 1, "../path"):
            invalid.append(Label(Classification.INTERNAL, Trust.OBSERVED, source))
        for item in invalid:
            for target in Destination:
                self.assertIs(evaluate((self.public, item), target), Decision.DENY_INVALID)

    def test_missing_batch_and_untyped_destination(self):
        for batch in ((), [], None, "PUBLIC", [self.public]):
            self.assertIs(evaluate(batch, Destination.LOCAL_MEMORY), Decision.DENY_INVALID)
        for target in ("LOCAL_MEMORY", "UNKNOWN", None, True):
            self.assertIs(evaluate((self.public,), target), Decision.DENY_INVALID)

    def test_decisions_do_not_echo_source_metadata(self):
        marker = "SYNTHETICMARKER"
        label = Label(Classification.FINANCIAL, Trust.VERIFIED, marker)
        for target in Destination:
            self.assertNotIn(marker, str(evaluate((label,), target)))
        self.assertNotIn(marker, repr(label))

    def test_decisions_are_not_strings(self):
        for decision in Decision:
            self.assertNotEqual(decision, decision.value)
            self.assertNotIsInstance(decision, str)
            with self.assertRaises(TypeError):
                _ = "LOCAL" in decision

    def test_repeated_source_is_invalid_even_if_metadata_matches(self):
        for other in (
            self.public,
            replace(self.public, classification=Classification.RESTRICTED),
            replace(self.public, trust=Trust.UNTRUSTED),
        ):
            for batch in ((self.public, other), (other, self.public)):
                for target in Destination:
                    self.assertIs(evaluate(batch, target), Decision.DENY_INVALID)
                    self.assertIsNone(preview(batch, target, b"fixture"))

    def test_id_boundaries_and_immutability(self):
        for length in (1, 64):
            label = replace(self.private, source_id="A" * length)
            self.assertIs(evaluate((label,), Destination.LOCAL_MEMORY), Decision.LOCAL_ONLY)
            with self.assertRaises(FrozenInstanceError):
                label.trust = Trust.OWNER_CONFIRMED

    def test_subclasses_are_rejected(self):
        class Batch(tuple):
            pass

        class Record(Label):
            pass

        class Source(str):
            pass

        for batch in (
            Batch((self.public,)),
            (Record(Classification.PUBLIC, Trust.VERIFIED, "Doc"),),
            (replace(self.public, source_id=Source("Doc")),),
        ):
            self.assertIs(evaluate(batch, Destination.LOCAL_MEMORY), Decision.DENY_INVALID)

    def test_exact_bytes_only(self):
        class Data(bytes):
            pass

        for payload in (bytearray(b"demo"), Data(b"demo"), "demo", None):
            self.assertIsNone(preview((self.private,), Destination.LOCAL_MEMORY, payload))

    def test_disabled_and_invalid_previews_both_withhold_payload(self):
        for target in Destination:
            if target is Destination.LOCAL_MEMORY:
                continue
            self.assertIs(evaluate((), target), Decision.DENY_INVALID)
            self.assertIs(evaluate((self.public,), target), Decision.DENY_DISABLED)
            self.assertIsNone(preview((), target, b"fixture"))
            self.assertIsNone(preview((self.public,), target, b"fixture"))
