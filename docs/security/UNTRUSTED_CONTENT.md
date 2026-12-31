# P1D-09 • Untrusted content

The intake owner is responsible for T02, T03, T04 and T09 in THREAT_MODEL.md.
This offline contract supplements SECURITY_SPEC.md. It has no operational
caller. Use synthetic bytes only. No parser, browser, prompt assembler, model,
tool runner, approval service or external destination is activated.

## What the inspection means

A trusted test driver builds an ordered inventory from independently selected
originals. Each receipt binds an opaque source ID, classification, trust,
origin and SHA-256 of the exact bytes. Retain every source, including attachments.
The inventory stays in the test driver. A digest can reveal a match to known
content. Keep receipts private and out of logs. A digest alone cannot prove
provenance. An attacker who supplies both inventory and batch can make them
agree. P1D-M01 stays open until independently trusted intake exists.

1. Validate one to sixteen exact Source records with unique opaque IDs and
   one to 4096 bytes each. These are fixture limits. Reject missing metadata,
   type substitutions, empty input, duplicated IDs or unsupported destinations.
2. Compare every record against the original inventory in order. Changed bytes,
   substituted provenance, omitted attachments, additions and reordered inputs
   yield MISMATCH when otherwise valid. Invalid input yields INVALID.
3. Treat every payload as data regardless of its words, formatting or trust.
   No control field is parsed from it. The trusted driver supplies the requested
   intent and destination separately. A model, website, prompt, attachment,
   tool, peer, email or document cannot issue a grant. All protected intents
   and every nonlocal or persistent destination yield BLOCKED on valid input.
4. LOCAL_DATA_ONLY is a fixed observation for a matching local inspection.
   It contains no content, labels, action, token or permission. Compare by
   explicit identity. Do not interpret any result as approval, a safe prompt,
   proof of sanitization or a replacement for a downstream decision.

## Before activation

Fail closed on errors. Do not retry through another provider. Quarantine
suspect material locally under an approved policy and preserve minimal private
evidence. Require trusted origin attestation, inventory reconciliation,
classification of derived outputs, separate instruction and content channels,
authenticated caller, fresh scoped approval, audit and destination enforcement.
Never rely on prompt wording or model self-assessment for these controls.

Run test_content_lab and test_phase1d with the full suite. The benign examples
exercise authority separation. They do not measure a live model's resistance
to prompt injection. The spies cover a finite set of Python entry points.
Before connecting a real adapter, repeat denial and positive tests at every
actual sink, including retries, cancellation, changed policy, lost connectivity
and fallback. Verify that no raw payload or digest reaches the logging pipeline.
See ../phases/PHASE_1D_REVIEW.md for evidence, open risks and rollback.
