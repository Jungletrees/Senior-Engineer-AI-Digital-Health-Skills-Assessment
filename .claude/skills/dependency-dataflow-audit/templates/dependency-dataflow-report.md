# Dependency and Data-Flow Report

## Question and scope

- Question:
- Entry point:
- Sink/output:
- Exclusions:
- Tools and commands:
- Blind spots:

## Dependency findings

| ID | Severity | From | To | Edge type | Evidence | Concern | Correction |
|---|---|---|---|---|---|---|---|

```mermaid
graph LR
  A[Source module] -->|static| B[Policy module]
  B -->|runtime| C[(Store)]
```

## Data-flow trace

| Step | Module | Data shape | Validation/invariant | Transformation | Side effect | Trust boundary | Evidence |
|---:|---|---|---|---|---|---|---|

```mermaid
flowchart LR
  S[Input] --> V{Validate}
  V --> P[Policy]
  P --> D[(Persistence)]
  D --> O[Output]
```

## Change-impact answer

- Direct dependents:
- Transitive dependents:
- Public contracts affected:
- Tests affected:
- Operational risks:

## Recommended architecture rules

- Rule:
- Enforcement tool:
- Failure message:
- Adoption plan:
