# Ann-E

Ann-E is an experimental, modular personal AI assistant project focused on privacy, user control, and operation across multiple computing environments.

The project is being developed incrementally. Architecture, technology choices, and implementation details remain subject to testing and explicit project-owner approval.

## Project goals

- **Privacy-conscious by design:** keep personal data under the owner's control and minimize unnecessary data exposure.
- **Modular architecture:** separate capabilities behind clear interfaces so components can be tested and replaced independently.
- **Multi-environment support:** explore independent operation on Windows and Linux systems.
- **User-directed autonomy:** require clear authorization for consequential actions.
- **Reliability and transparency:** make system behavior observable, testable, and understandable.

## Current status

Ann-E is in its planning and foundation stage. This repository is the public development workspace for sanitized documentation and non-sensitive source code. It does not represent an approved or complete production architecture.

No credentials, private planning documents, personal conversation data, or secrets belong in this repository.

## Repository map

- `docs/` — public development and high-level architecture notes.
- [Backend](backend/README.md) — local health service, tests and initial schema.
- [Workforce demo](workforce3d/index.html) — offline simulation of task assignment and questions.

## Development principles

1. Prefer small, reviewable changes.
2. Document assumptions and distinguish proposals from approved decisions.
3. Add tests alongside implementation.
4. Keep secrets and local user data out of version control.
5. Do not enable consequential external actions without explicit authorization and appropriate safeguards.

## Getting started

Follow the [backend setup](backend/README.md) to test a local node on Windows or Ubuntu. The health service needs no credentials. To explore the simulated hierarchy, open `workforce3d/index.html` locally. See [Development Notes](docs/DEVELOPMENT.md) before contributing.

## License

No license has been selected. All rights are reserved by default; do not assume this repository grants permission to reuse or distribute its contents.
