# Architecture Quality Gates

Adapt these gates to repository policy.

## Behavior gate

- Baseline behavior identified
- Focused tests pass
- Relevant full suite passes
- Intentional behavior changes documented

## Function gate

- Targeted functions have evidence-backed names and responsibilities
- Complexity and parameter changes reported
- No metric manipulation through meaningless extraction

## CRAP gate

- Function-level complexity and coverage aligned
- Target functions meet policy or have approved exceptions
- Coverage type and assertion limitations recorded

## Module gate

- Responsibility remains cohesive or improves
- Public surface changes are documented
- Data ownership is clear

## Dependency gate

- No new unapproved cycles
- Dependency direction matches intended policy
- Architecture tests added for durable rules where feasible

## Data-flow gate

- Validation and trust boundaries remain explicit
- Persistence and event ordering remain correct
- Sensitive-data handling remains safe

## Human decision gate

The packet must contain:

- `Decision owner`
- `Decision date`
- `Decision: approve | reject | revise`
- `Conditions or follow-up`

Leave these blank until an actual person supplies them.
