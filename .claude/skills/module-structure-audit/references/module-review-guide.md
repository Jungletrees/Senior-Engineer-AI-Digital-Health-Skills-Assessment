# Module Review Guide

## Responsibility allocation

Ask:

- What invariant or business capability does this module protect?
- Which changes should remain local here?
- What data does it own versus merely pass through?
- What is the smallest public surface callers need?
- Which framework or persistence details escape the boundary?

## Cohesion signals

Positive signals:

- Functions collaborate around one capability
- Data and behavior enforcing the same invariants remain together
- Public API uses domain-relevant types
- Internal changes do not force unrelated callers to change

Risk signals:

- Unrelated classes share only a directory
- Module name is generic and responsibility description contains “and” repeatedly
- One module imports most of the system
- Tests require constructing many unrelated collaborators
- Changes in one feature repeatedly modify several technical-layer modules

## Boundary leakage

Look for:

- Controllers returning database entities directly
- Domain logic importing web, ORM, messaging, or UI frameworks
- Callers reaching into another module's internal directories
- Shared mutable state across module boundaries
- Public interfaces exposing transport or persistence schemas
- Error types that reveal infrastructure implementation

## Legitimate exceptions

Document rather than automatically refactor:

- Application composition roots
- Generated client and schema modules
- Stable shared kernels with explicit ownership
- Performance-sensitive in-process boundaries
- Compatibility façades
- Framework-mandated module organization

## Recommended remediation scale

Prefer this order:

1. Clarify ownership and public API.
2. Move one misplaced behavior.
3. Introduce a translation boundary.
4. Add an architecture test.
5. Split a module internally.
6. Create a separate deployable only when operational independence is required.
