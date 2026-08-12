---
name: function-structure-audit
description: This skill should be used when the user asks to "review function structure", "find long functions", "audit function names", "check parameter counts", "identify complicated blocks", "inspect code shape", or assess function-level maintainability without changing behavior.
---

# Function Structure Audit

Inspect function-level structure and return evidence-backed findings without editing source code.

## Objectives

Evaluate:

- Function and method responsibility
- Function names and semantic precision
- Function size and internal shape
- Parameter count and parameter cohesion
- Nesting, branching, and suspiciously complicated blocks
- Repeated structural patterns and hidden control flow
- Local testability and dependency exposure

Treat thresholds as screening devices, not automatic verdicts. Prefer direct evidence from AST-aware tools, test output, and source locations.

## Workflow

### 1. Establish scope

Resolve the requested files, directories, language, generated-code boundaries, and repository policy. Read `quality-policy.json` when present; otherwise use `quality-policy.example.json` only as a documented starting profile.

Exclude vendored, generated, migration, fixture, minified, and build-output code unless explicitly requested.

### 2. Discover the existing toolchain

Inspect project manifests and scripts before choosing commands. Prefer configured linters and analyzers over introducing new dependencies.

Look for checks covering:

- Cyclomatic or cognitive complexity
- Function or method length
- Parameter count
- Nesting depth
- Duplicate branches or repeated logic
- Naming conventions

Record exact commands and tool versions when available.

### 3. Build a function inventory

For each in-scope function, capture when available:

- File and line range
- Symbol name and visibility
- Approximate responsibility
- Logical lines or statement count
- Parameter count
- Cyclomatic complexity
- Nesting depth
- Direct collaborators
- Existing tests or call sites

Do not manufacture unavailable values. Mark unmeasured fields as `not measured`.

### 4. Review structural signals

Flag a function only when evidence supports at least one concrete risk:

- Name hides intent, uses a generic verb, or conflicts with behavior
- Function performs multiple independently changeable responsibilities
- Function is long because it mixes policy, orchestration, transformation, and I/O
- Parameter list represents multiple concepts or carries repeated argument groups
- Deep nesting obscures the happy path
- Boolean flags cause multiple behavioral modes
- Exception handling or callbacks hide control flow
- Repeated conditionals encode a missing abstraction
- Branching duplicates the same setup or teardown
- Function reaches across module boundaries to manipulate foreign internals

Read `references/function-heuristics.md` for detailed review questions and false-positive controls.

### 5. Rank findings

Use the following evidence hierarchy:

1. Failing architectural or static-analysis rule
2. Measured complexity or size plus a concrete comprehension/testability problem
3. Direct source evidence of mixed responsibility or hidden control flow
4. Heuristic concern requiring human confirmation

Assign severity:

- **Critical:** Unsafe to modify confidently; highly complex and poorly protected; or contains a correctness-sensitive structural defect.
- **High:** Strong maintainability risk with clear evidence and likely change impact.
- **Medium:** Local design friction that should be addressed during nearby work.
- **Low:** Naming or shape improvement with limited current risk.

### 6. Produce the report

Use `templates/function-audit-report.md`.

For every finding include:

- Stable finding ID
- Severity
- File, symbol, and line range
- Measured evidence
- Why the structure increases change risk
- Smallest credible remediation
- Required tests before change
- Confidence and any measurement limitation

Separate observations from recommendations. Do not propose a broad rewrite when a local extraction, rename, early return, or parameter object is sufficient.

## Guardrails

- Do not edit code.
- Do not equate line count with bad design.
- Do not criticize domain vocabulary merely because it is unfamiliar.
- Do not reward tiny functions that destroy locality or create indirection without meaning.
- Do not recommend parameter objects for unrelated values.
- Do not count framework-required signatures as ordinary application design without noting the constraint.
- Do not claim testability without inspecting actual seams or tests.

## Completion criteria

Complete the audit only after:

- Covering all requested files or documenting sampling limits
- Recording executed commands
- Reporting unmeasured data explicitly
- Ranking findings by change risk
- Providing a concise top-priority list
- Identifying functions that require CRAP analysis through `crap-complexity-audit`

## Resources

- `references/function-heuristics.md` — Detailed structural smells, questions, and false-positive controls
- `templates/function-audit-report.md` — Standard evidence-oriented output format
