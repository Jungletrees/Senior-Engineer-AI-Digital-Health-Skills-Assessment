# Function-Structure Heuristics

Use these questions to guide inspection. Do not convert them into inflexible style laws.

## Responsibility

- Can the function be described with one precise verb phrase?
- Does it change for more than one business or technical reason?
- Does it combine validation, business policy, persistence, formatting, transport, or logging?
- Does it coordinate collaborators or implement detailed computation? Mixing both often signals an extraction boundary.

## Naming

Prefer names that reveal observable intent at the caller's abstraction level.

Review names such as `process`, `handle`, `manage`, `execute`, `run`, `doWork`, `helper`, and `util` when they conceal a more specific action. Do not reject established domain terms.

Flag mismatches such as:

- Query-like name with mutation
- Validation-like name that throws, writes, or repairs state
- Boolean predicate with expensive I/O
- Generic name implementing several business rules

## Size and shape

Treat size as a prompt to inspect responsibility. Long functions can remain coherent; short functions can remain opaque.

Look for:

- Multiple blank-line sections representing separate phases
- Repeated setup around several branches
- Deeply nested success paths
- Interleaved abstraction levels
- Large switch statements with duplicated mechanics
- Error handling that dominates the business path
- Local variables representing several unrelated conceptual groups

## Parameters

Review parameter lists for:

- Repeated groups passed together across call sites
- Boolean mode flags
- Multiple optional parameters with invalid combinations
- Values belonging to a domain concept that lacks a type
- Dependencies passed individually instead of through an appropriate collaborator
- Output parameters or mutation through arguments

Do not hide ordinary, cohesive values inside a vague options bag merely to reduce a count.

## Complicated blocks

Investigate:

- Nested conditionals with repeated predicates
- Conditions mixing authorization, state transition, and data validation
- Loops with mutation of several external variables
- Retry, timeout, and fallback behavior mixed with business rules
- Catch-all exception handling
- Callbacks or promises with nonlocal exits
- Reflection, dynamic dispatch, or configuration-driven behavior lacking tests

## Structural reasonableness

Ask whether the function's shape matches its role:

- Pure transformation: deterministic inputs and outputs, minimal side effects
- Orchestrator: readable sequence, delegated detail, explicit failure behavior
- Boundary adapter: parsing, validation, translation, and dependency invocation kept visible
- Domain rule: domain language, explicit invariants, no infrastructure leakage
- Repository or gateway: persistence details isolated from policy

## False-positive controls

Document constraints before recommending change:

- Framework callbacks and generated interfaces
- Performance-critical loops
- Parsing tables and state machines
- Mathematical algorithms
- Interop or serialization signatures
- Backward-compatible public APIs
- Code generated from schemas

Require stronger tests and documentation when legitimate complexity cannot be removed.
