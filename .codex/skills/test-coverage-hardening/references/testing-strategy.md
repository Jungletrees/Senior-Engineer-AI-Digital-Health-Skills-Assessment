# Testing Strategy for Complexity Reduction

## Characterization versus specification

- **Characterization test:** records current behavior to make change visible.
- **Specification test:** asserts desired behavior and domain rules.

Label them clearly when current and desired behavior may differ.

## Branch-risk questions

- What happens at each conditional boundary?
- Which combinations are invalid?
- Which failure paths perform partial side effects?
- What happens on duplicate, delayed, or reordered inputs?
- What data is persisted before an error?
- Which exceptions are translated versus leaked?

## Assertion quality

Prefer assertions on:

- Returned domain value
- Persisted state
- Emitted event contract
- Observable collaborator command
- Error category and safe message
- Invariant preservation

Avoid assertions on:

- Exact private call sequence without contractual meaning
- Incidental logging text
- Internal collection ordering unless observable
- Large snapshots with unclear intent

## Test seams

Introduce a seam only when it represents a genuine boundary such as clock, random source, network, database, filesystem, or external service. Avoid interfaces created solely to mock every class.

## Mutation testing

Use selectively for stable, critical, deterministic logic. Treat surviving mutants as investigation leads rather than automatic failures when equivalent mutants or tooling limitations apply.
