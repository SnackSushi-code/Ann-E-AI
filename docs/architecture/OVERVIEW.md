# High-Level Architecture Overview

## Status

This document is an intentionally high-level public overview. It is not a final architecture specification and does not approve implementation choices.

## Architectural direction under evaluation

Ann-E is exploring a modular design that can operate across independently running computing environments, including Windows and Linux. Each environment should be able to perform its local responsibilities without depending on the other environment being online.

The project is also evaluating an owner-controlled approach to sharing selected information between environments. Any synchronization design must define what information is eligible, how conflicts are handled, and how local-only information is protected.

## Design principles

- **Independent operation:** a node should remain useful when another node or a network connection is unavailable.
- **Explicit boundaries:** components should communicate through documented interfaces.
- **Data minimization:** collect, retain, and transmit only what a feature needs.
- **Owner control:** consequential actions require clear authorization.
- **Testability:** security and reliability properties must be verified, not assumed.
- **Replaceable components:** model providers and supporting services should not be unnecessarily coupled to core application logic.

## Not specified here

This overview intentionally excludes private operational details, credentials, personal data, detailed security controls, and unresolved implementation decisions. Those belong in the private planning process and should only be published after review and approval.

## Implementation status

The launcher binds a local FastAPI service to loopback. GET `/health` reports process liveness. The service has no model connection, persistent memory, agent execution or cross-node synchronization. The initial migration runs separately from startup.

The [workforce display](WORKFORCE_3D_SPEC.md) currently uses synthetic events. The planned runtime will keep owner conversations available while scoped tasks proceed independently.
