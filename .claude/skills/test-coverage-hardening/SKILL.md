---
name: test-coverage-hardening
description: This skill should be used when the user asks to "add tests before refactoring", "improve meaningful coverage", "cover complex functions", "create characterization tests", "close test gaps", "strengthen branch coverage", or protect behavior before simplifying code.
---

# Test Coverage Hardening

Design or implement tests that protect observable behavior before complexity reduction. Distinguish execution coverage from assertion quality.

## Objectives

- Establish a trustworthy baseline
- Identify unprotected behavior and branches
- Add characterization tests for legacy behavior
- Add focused tests for domain invariants and failure modes
- Improve coverage without coupling tests to implementation details
- Enable safe refactoring and meaningful CRAP recalculation

## Workflow

### 1. Run the existing suite

Record:

- Exact command
- Passed, failed, skipped, and flaky tests
- Test duration and environment dependencies
- Existing coverage type and scope

Stop and report when the baseline cannot be reproduced. Do not conceal unrelated failures.

### 2. Identify behavior at risk

Use findings from `function-structure-audit`, `dependency-dataflow-audit`, and `crap-complexity-audit`.

For each target function identify:

- Publicly observable outcomes
- Domain invariants
- State transitions
- Boundary inputs and outputs
- Error behavior
- Side effects
- Branches and path combinations
- Concurrency, retry, timeout, and idempotency behavior where relevant

### 3. Choose the test level

Prefer the lowest test level that protects the intended behavior without duplicating implementation:

- Pure unit test for deterministic policy or transformation
- Component/module test for collaborator interaction
- Contract test for boundary schemas and external APIs
- Integration test for persistence or infrastructure behavior
- End-to-end test only for essential cross-system journeys

Do not mock the subject's own logic. Mock or fake unstable external boundaries deliberately.

### 4. Add characterization tests first

When behavior is legacy or uncertain:

- Capture current externally visible behavior.
- Label questionable behavior for human review rather than silently “correcting” it.
- Avoid snapshotting large incidental structures.
- Make assertions specific enough to detect meaningful change.

### 5. Cover risk, not lines

Prioritize:

- High-complexity untested branches
- Boundary and invalid inputs
- State transitions and invariants
- Error translation and rollback
- Security and authorization decisions
- Numeric, date, timezone, and unit edge cases
- Retry and duplicate-delivery behavior

Use branch coverage when possible. Consider mutation testing for critical pure logic when the repository supports it.

### 6. Re-run and assess

After each coherent test addition:

- Run focused tests.
- Run the full relevant suite.
- Recollect coverage.
- Inspect whether the new tests would fail under a plausible defect.
- Recalculate CRAP for targeted functions.

### 7. Produce the gap plan or implementation report

Use `templates/test-hardening-report.md`.

Classify each gap as:

- Missing behavior test
- Missing branch or boundary case
- Weak assertion
- Over-mocked test
- Flaky or nondeterministic protection
- Integration gap
- Coverage mapping limitation

## Guardrails

- Do not chase 100% coverage mechanically.
- Do not add assertions that merely repeat the implementation.
- Do not make private methods public for testing.
- Do not freeze accidental behavior without identifying it as characterization.
- Do not replace integration evidence with mocks when infrastructure behavior is the risk.
- Do not weaken production design solely to simplify test setup.
- Do not delete or rewrite failing tests without explaining the behavior decision.

## Completion criteria

Complete the work only after:

- Preserving or explicitly updating baseline behavior
- Testing important success, failure, and boundary paths
- Demonstrating assertion value
- Running focused and relevant full suites
- Reporting new coverage and its type
- Recalculating CRAP when requested
- Listing remaining untested risks

## Resources

- `references/testing-strategy.md` — Test-level selection, characterization, and assertion guidance
- `templates/test-hardening-report.md` — Gap plan and implementation evidence format
