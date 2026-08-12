---
name: dependency-dataflow-audit
description: This skill should be used when the user asks to "analyze dependencies", "find circular dependencies", "trace data flow", "show how data moves", "check dependency direction", "identify coupling", "inspect architecture boundaries", or explain impact paths across modules and services.
---

# Dependency and Data-Flow Audit

Interrogate implemented dependencies and data movement, then return a concise architecture report without changing source code.

## Objectives

Explain:

- Static module and package dependencies
- Runtime calls, messages, events, and persistence interactions
- Direction of dependency relative to intended architecture
- Cycles, hubs, or hidden coupling
- Data sources, transformations, trust boundaries, stores, and sinks
- Change impact for a requested module or flow

Treat dependency analysis and data-flow analysis as related but distinct. Imports show code coupling; data may move through configuration, reflection, queues, databases, events, generated clients, or runtime registration without a direct import edge.

## Workflow

### 1. Define the question

Restate the requested scope as one or more explicit questions, such as:

- What depends on module X?
- Why does domain depend on infrastructure?
- How does request data reach table Y?
- Which modules can influence field Z?
- What breaks if interface A changes?

Resolve entry points, outputs, and exclusions.

### 2. Discover architecture rules and tools

Inspect manifests, build scripts, architecture tests, lint configuration, diagrams, ADRs, and CI workflows.

Prefer existing tools. Read `references/tool-selection-matrix.md` only when no configured command exists.

### 3. Build the static dependency view

Capture:

- Nodes at an appropriate level: modules, packages, services, or components
- Directed edges and edge type
- Direct and transitive dependencies
- Cycles
- High fan-in and fan-out nodes
- Forbidden or surprising directions
- Orphaned modules and unused dependencies where tools support them

Retain file-level evidence for every important edge.

### 4. Trace data flow

Follow each selected flow through:

1. Source or entry point
2. Parsing and schema validation
3. Authentication and authorization
4. Domain transformation or policy
5. Side effects and external calls
6. Persistence or cache
7. Events, logs, and telemetry
8. Response, sink, or downstream consumer

For every transition record:

- Data shape or type
- Owning module
- Validation or invariant
- Trust boundary
- Mutation or transformation
- Error and retry behavior
- Sensitive fields
- Evidence location

### 5. Identify risks

Flag:

- Cyclic dependencies
- Lower-level modules depending on higher-level policy
- Domain logic depending directly on framework or persistence details
- Data crossing boundaries without validation or translation
- Shared database tables used as an implicit integration API
- Multiple writers for data with unclear ownership
- Hidden runtime dependencies absent from static graphs
- Event flows with no idempotency, ordering, or failure strategy
- Logging of sensitive data
- Call chains that make local changes propagate widely

### 6. Produce two diagrams

Generate only when evidence is sufficient:

- **Dependency diagram:** modules and directed dependency edges
- **Data-flow diagram:** source-to-sink path with boundaries and stores

Label inferred runtime edges as `inferred` and dynamic/configuration-driven edges as `runtime`.

### 7. Report actionable corrections

For each problem state:

- Current edge or flow
- Evidence
- Violated rule or architectural concern
- Change impact
- Smallest correction
- Tests or architecture rules needed to prevent recurrence
- Confidence and blind spots

Use `templates/dependency-dataflow-report.md`.

## Guardrails

- Do not edit source code.
- Do not treat every cycle as equally harmful; distinguish type-only, test-only, build-time, and runtime cycles.
- Do not claim runtime completeness from static imports.
- Do not recommend dependency inversion without naming the policy boundary it protects.
- Do not generate an impressive diagram unsupported by code evidence.
- Do not expose secrets or sensitive payload values in reports.

## Completion criteria

Complete the audit only after:

- Answering the original dependency or data-flow question directly
- Recording commands and evidence
- Distinguishing static, runtime, and inferred edges
- Identifying blind spots
- Providing a minimal remediation sequence
- Recommending executable architecture rules where feasible

## Resources

- `references/tool-selection-matrix.md` — Official tool options and selection guidance by ecosystem
- `references/dataflow-checklist.md` — Source-to-sink and trust-boundary review checklist
- `templates/dependency-dataflow-report.md` — Standard report and diagrams
