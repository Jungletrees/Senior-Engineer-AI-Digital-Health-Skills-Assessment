---
name: safe-complexity-refactoring
description: This skill should be used when the user asks to "simplify complex code", "split a long function", "reduce cyclomatic complexity", "rename and reorganize functions", "reduce parameter count", "refactor after adding tests", or remediate approved structural findings while preserving behavior.
---

# Safe Complexity Refactoring

Implement an approved, behavior-preserving structural change in small verified steps.

## Preconditions

Require:

- Explicit target and scope
- Baseline test result
- Relevant structural or CRAP finding
- Agreed behavior to preserve or intentionally change
- Human-approved remediation when public architecture or behavior is affected

When protection is insufficient, invoke `test-coverage-hardening` before refactoring.

## Workflow

### 1. Restate the change contract

Document:

- Current problem
- Intended structural improvement
- Behavior preserved
- Behavior intentionally changed
- Public API constraints
- Metrics to compare
- Rollback boundary

### 2. Select the smallest refactoring

Prefer one coherent technique:

- Extract function with a precise name
- Replace nested conditional with guard clauses
- Extract domain decision from orchestration
- Separate pure transformation from I/O
- Replace boolean mode flag with separate operations
- Introduce a cohesive parameter object
- Move behavior to the module owning the invariant
- Introduce a boundary interface and adapter
- Split a module internally before considering deployment separation

Read `references/refactoring-playbook.md` for decision rules.

### 3. Preserve observability

Avoid mixing cleanup with unrelated feature changes. Preserve:

- Public inputs and outputs
- Error categories and transactional behavior
- Event and persistence contracts
- Logging and telemetry needed for operations
- Performance characteristics when they are contractual

Record any unavoidable observable change.

### 4. Refactor incrementally

For each step:

1. Make one structural change.
2. Run focused tests.
3. Inspect the diff.
4. Run static checks.
5. Continue only when the step is understood and green.

Do not perform a repository-wide rename, module move, and behavior change in one unreviewable step.

### 5. Improve names and boundaries

Rename extracted elements to describe responsibility at the caller's level. Avoid names such as `helper`, `manager`, `processor`, or `utils` unless they are established and precise domain terms.

Keep data translation at boundaries. Prevent a refactoring from moving infrastructure types deeper into policy code.

### 6. Re-run quality evidence

Run:

- Focused tests
- Relevant full suite
- Linter and type checker
- Complexity measurement
- Coverage collection
- CRAP calculation
- Dependency or architecture checks when boundaries changed

Compare against baseline. A lower metric is not sufficient if readability, behavior, or dependency direction worsened.

### 7. Produce the change report

Use `templates/refactoring-report.md`.

Include:

- Approved finding IDs
- Files changed
- Refactoring steps
- Behavior evidence
- Metrics before and after
- Architecture impact
- Remaining exceptions
- Rollback notes

## Guardrails

- Do not edit outside approved scope without reporting the expansion.
- Do not change behavior silently.
- Do not split functions into meaningless fragments.
- Do not hide complexity behind polymorphism, metaprogramming, macros, or configuration without a net design improvement.
- Do not introduce an interface without a real boundary or substitution need.
- Do not reduce parameter count with an untyped options bag.
- Do not claim completion while baseline or post-change tests fail.
- Do not self-approve architecture changes.

## Completion criteria

Complete only after:

- Implementing the smallest approved change
- Preserving or explicitly updating behavior
- Passing focused and relevant full tests
- Re-running metrics
- Demonstrating no new dependency violations
- Preparing evidence for `architecture-conformance-gate`

## Resources

- `references/refactoring-playbook.md` — Selection and sequencing guidance
- `templates/refactoring-report.md` — Before/after implementation evidence
