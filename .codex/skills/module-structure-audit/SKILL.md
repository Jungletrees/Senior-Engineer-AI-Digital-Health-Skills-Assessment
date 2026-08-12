---
name: module-structure-audit
description: This skill should be used when the user asks to "review module structure", "map module responsibilities", "find god modules", "assess cohesion and boundaries", "inspect package architecture", "identify misplaced code", or explain how a codebase is divided into modules.
---

# Module Structure Audit

Map implemented module structure, evaluate responsibility allocation, and identify boundary risks without modifying source code.

## Objectives

Determine:

- What the system's modules are in practice
- Which responsibility each module owns
- Which public interfaces expose each module
- Whether responsibilities are cohesive and appropriately allocated
- Whether details leak across boundaries
- Whether module size, fan-in, fan-out, or change patterns indicate structural risk

Treat directories as evidence, not proof. A module may be represented by a package, namespace, crate, assembly, service, component, bounded context, or a smaller executable boundary.

## Workflow

### 1. Establish intended architecture

Read available architecture records, `CLAUDE.md`, package manifests, diagrams, ADRs, module READMEs, build files, and public API definitions.

Separate:

- **Intended structure:** documented design and rules
- **Implemented structure:** dependencies and runtime behavior found in code
- **Observed drift:** mismatch between the two

Do not invent intent where documentation is absent.

### 2. Inventory modules

For each module capture:

- Name and path
- Primary responsibility
- Public entry points
- Owned data or state
- Incoming dependencies or callers
- Outgoing dependencies
- Side effects and external systems
- Test location and test type
- Likely change reasons

Use `templates/module-map.md`.

### 3. Evaluate cohesion and allocation

Identify:

- Modules with several unrelated change reasons
- “Common,” “shared,” “utils,” or “services” areas accumulating unrelated behavior
- Domain policy inside controllers, UI components, repositories, or transport adapters
- Infrastructure details inside domain modules
- Cross-module access to internal files rather than public interfaces
- Duplicate business rules in multiple modules
- Modules whose public API exposes internal storage or framework types
- Orchestrators that become central dependency hubs
- Feature modules split primarily by technical layer when change occurs by feature

Use `references/module-review-guide.md` for questions and exceptions.

### 4. Measure structural signals

Use existing tools to gather when available:

- Module size
- Afferent and efferent coupling
- Fan-in and fan-out
- Instability
- Cycles
- Change coupling from version history
- Public-to-private surface ratio
- Test concentration

Do not introduce a metric merely because it is available. Explain how each reported measure relates to a specific structural concern.

### 5. Identify boundary candidates

Recommend a boundary only when at least one condition is present:

- Different business capability or invariant
- Different rate or reason of change
- Different data ownership
- Different deployment, security, or reliability requirement
- Need for substitution or independent testing
- Repeated cross-boundary translation already exists informally

Avoid turning every directory into a service or every class into a module.

### 6. Produce the report

Report:

- Current module map
- Intended versus implemented differences
- High-risk responsibility allocation
- Boundary violations requiring dependency analysis
- Candidate refactorings ordered by smallest safe step
- Open questions for the human architect

Use direct file and symbol evidence. Add a Mermaid diagram only when it improves comprehension and label it as generated from implemented dependencies.

## Guardrails

- Do not edit code.
- Do not infer bounded contexts solely from folder names.
- Do not recommend microservices as a default remedy.
- Do not treat high fan-in as automatically bad; stable abstractions often have high fan-in.
- Do not treat low-level utility reuse as domain cohesion.
- Do not merge modules merely to remove a single dependency.
- Do not hide architecture disagreement behind a metric score.

## Completion criteria

Complete the audit only after:

- Mapping all in-scope modules or documenting sampling
- Assigning evidence-backed responsibilities
- Distinguishing intended and implemented structure
- Identifying module-level change risks
- Passing dependency and data-flow concerns to `dependency-dataflow-audit`
- Listing decisions that require human architectural judgment

## Resources

- `references/module-review-guide.md` — Cohesion, boundary, and allocation review guidance
- `templates/module-map.md` — Standard module inventory and relationship template
