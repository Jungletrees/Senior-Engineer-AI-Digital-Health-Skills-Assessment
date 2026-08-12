---
name: architecture-conformance-gate
description: This skill should be used when the user asks to "verify architecture after refactoring", "prepare a human architecture review", "compare before and after metrics", "check conformance gates", "approve structural changes", "review architecture evidence", or determine whether a complexity remediation is ready for human acceptance.
---

# Architecture Conformance Gate

Assemble independent evidence for a human architectural decision. Never approve or reject architecture on a person's behalf.

## Objectives

Verify whether a proposed change:

- Preserves intended behavior
- Improves or justifiably retains function and module structure
- Respects dependency direction and data ownership
- Meets test and complexity policy
- Avoids new cycles or boundary violations
- Documents exceptions and trade-offs

## Workflow

### 1. Collect evidence

Gather:

- Approved finding or remediation plan
- Baseline reports
- Implementation diff
- Post-change test results
- Coverage and CRAP results
- Dependency and architecture checks
- Data-flow changes
- Public API and migration notes

Reject unsupported claims. Mark missing evidence as a blocking gap or explicit uncertainty.

### 2. Validate independence

Prefer post-change checks run by a reviewer other than the implementation agent. Identify which agent or person produced each artifact.

Do not accept “tests pass” without command, scope, and result.

### 3. Compare before and after

Evaluate:

- Function names, size, parameters, and complexity
- Module responsibility and public surface
- Dependency edges and cycles
- Data flow and trust boundaries
- Test behavior and coverage type
- CRAP scores for targeted functions
- Operational and compatibility effects

Use repository policy rather than silently applying template defaults.

### 4. Classify gate status

Use only these statuses:

- **READY FOR HUMAN APPROVAL:** Evidence is complete and no unaccepted critical violation remains.
- **REVISION REQUIRED:** A specific correctable defect or missing test remains.
- **ARCHITECTURAL DECISION REQUIRED:** Valid alternatives exist and the choice depends on business or system trade-offs.
- **INSUFFICIENT EVIDENCE:** Required measurements, tests, or intent are missing.

Never use `APPROVED` unless quoting an actual human decision already provided.

### 5. Prepare the decision packet

Use `templates/human-review-packet.md` and include:

- Decision requested
- Concise change summary
- Accepted requirements
- Evidence table
- Before/after metrics
- Architecture diagrams when relevant
- Remaining risks
- Alternatives and trade-offs
- Recommendation with confidence
- Explicit human decision fields

### 6. Record exceptions

Require every exception to include:

- Violated threshold or rule
- Technical and business reason
- Owner
- Compensating control
- Review or expiry date

## Guardrails

- Do not self-approve.
- Do not hide a failed check in narrative prose.
- Do not compare metrics collected with incompatible tools or revisions without warning.
- Do not treat a reduced CRAP score as proof of improved architecture.
- Do not treat an architecture test as proof that the architecture rule itself is correct.
- Do not omit operational, security, or data-migration effects.

## Completion criteria

Complete only after:

- Tracing every approved finding to evidence
- Comparing compatible baseline and post-change results
- Listing all failed or missing checks
- Assigning one gate status
- Providing explicit human decision fields
- Preserving a record of exceptions

## Resources

- `references/quality-gates.md` — Required evidence and decision rules
- `templates/human-review-packet.md` — Human architecture review format
