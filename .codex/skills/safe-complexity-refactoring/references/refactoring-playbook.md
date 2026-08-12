# Complexity Refactoring Playbook

## High CRAP due mostly to low coverage

1. Add characterization and domain tests.
2. Recalculate.
3. Refactor only if structural complexity remains costly.

## High CRAP despite strong coverage

1. Inspect responsibility and branching.
2. Extract named decisions.
3. Separate orchestration from pure policy.
4. Recalculate and review readability.

## Long function with coherent algorithm

1. Keep algorithm locality when splitting would obscure it.
2. Extract setup, validation, I/O, or result formatting around the algorithm.
3. Add examples and invariant tests.

## Too many parameters

Choose among:

- Domain value object for values forming one concept
- Request/command object for one operation
- Collaborator object for related dependencies
- Separate operation when flags select different behavior
- Preserve signature for framework/public compatibility and adapt internally

## Deep nesting

Try:

- Guard clauses
- Extracted predicates
- State transition table
- Strategy by behavior mode
- Separate error handling from happy path

## Module boundary violation

1. Define the policy-facing interface.
2. Place the interface with the policy owner when dependency inversion is intended.
3. Add translation at the boundary.
4. Move implementation detail behind the adapter.
5. Add an executable architecture rule.

## Stop conditions

Stop when:

- The next step offers only cosmetic metric improvement.
- Tests no longer explain behavior.
- Locality becomes worse than the original function.
- Public compatibility risk exceeds approved scope.
- A human architecture decision is required.
