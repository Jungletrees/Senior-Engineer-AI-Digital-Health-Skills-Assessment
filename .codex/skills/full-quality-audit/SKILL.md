---
name: full-quality-audit
description: This skill should be used when the user explicitly asks to "run the full Robert Martin quality audit", "perform a complete structural audit", "review functions modules dependencies data flow tests and complexity", or coordinate all specialist code-quality reviewers before an approved refactoring.
disable-model-invocation: true
argument-hint: "[path, module, or flow]"
---

# Full Structural Quality Audit

Coordinate the complete read-only audit and prepare a prioritized remediation plan. Invoke this skill manually because it may run several specialist agents and commands.

## Scope

Audit `$ARGUMENTS`. When no argument is supplied, use the repository's primary source directory and state the assumption.

## Workflow

### 1. Establish shared scope

Identify:

- Paths, languages, and build systems
- Generated and vendored exclusions
- Current revision and working-tree state
- Existing quality policy
- Test and static-analysis commands
- Architectural documents and known rules

Do not modify files during the audit.

### 2. Delegate independent audits

Run specialist agents in parallel when tool and context limits permit:

- `structural-code-reviewer` for function shape, names, size, and parameters
- `architecture-reviewer` for modules, responsibilities, and boundaries
- `dependency-dataflow-analyst` for dependency direction, cycles, impact, and data flow
- `test-complexity-analyst` for baseline tests, coverage, complexity, and CRAP ranking

Give every agent the same revision, scope, exclusions, and policy path. Require source locations, commands, and uncertainty labels.

### 3. Reconcile findings

Merge duplicate findings by root cause rather than repeating symptoms.

Examples:

- A long controller, high CRAP score, and domain-to-ORM coupling may share one root cause: mixed orchestration, policy, and persistence.
- Several cycles may originate from one misplaced shared type.
- Low coverage may be a symptom of hidden dependencies rather than an isolated testing failure.

Preserve disagreements between agents for human review.

### 4. Prioritize by change risk

Rank work using:

- Correctness and safety impact
- Untested complexity
- Breadth of dependency impact
- Frequency or likelihood of change
- Data ownership and security consequences
- Cost of obtaining protective tests

Do not rank cosmetic naming concerns above critical untested behavior.

### 5. Create a remediation sequence

Order each accepted candidate as:

1. Reproduce baseline.
2. Add missing behavior tests.
3. Recalculate coverage and CRAP.
4. Apply the smallest structural refactoring.
5. Re-run tests and metrics.
6. Re-run dependency and architecture checks.
7. Submit evidence to the human gate.

Do not invoke `implementation-agent` until a human accepts the scope or the user explicitly instructs implementation.

### 6. Prepare outputs

Return:

- Executive architecture summary
- Current module and dependency map
- Top function-structure findings
- CRAP-ranked risk table
- Data-flow or trust-boundary concerns
- Consolidated root causes
- Phased remediation backlog
- Human decisions required
- Exact follow-up prompts for specialist or implementation agents

Use `architecture-conformance-gate` to prepare a formal decision packet when implementation evidence exists.

## Guardrails

- Remain read-only.
- Do not let an agent's confident language substitute for evidence.
- Do not average away critical function-level risk.
- Do not force one architecture style across all modules.
- Do not recommend a rewrite when incremental correction is credible.
- Do not treat the human review facilitator as the decision maker.

## Completion criteria

Complete only after:

- Receiving or documenting failure of every specialist audit
- Reconciling findings and root causes
- Recording tool and coverage limitations
- Producing a prioritized, test-first remediation sequence
- Separating agent recommendations from human decisions
