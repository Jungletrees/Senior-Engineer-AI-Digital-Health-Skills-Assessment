# Data-Flow Checklist

## Entry

- Identify HTTP, CLI, UI, event, queue, scheduled, file, database, or third-party entry point.
- Record schema, content type, authentication context, and caller trust level.

## Validation

- Locate syntactic validation, semantic validation, and authorization.
- Confirm validation occurs before irreversible side effects.
- Distinguish rejected, defaulted, coerced, and silently ignored fields.

## Transformation

- Record type and ownership changes.
- Identify lossy conversion, unit conversion, timezone handling, encoding, and null semantics.
- Locate domain invariants and state-transition checks.

## Persistence and external effects

- Record transaction boundary, idempotency key, retry policy, timeout, cache behavior, and consistency model.
- Identify multiple writers and shared tables.
- Check whether events are emitted before or after durable commit.

## Sensitive data

- Mark credentials, tokens, personal data, payment data, health data, and secrets.
- Check encryption, redaction, logging, retention, and downstream propagation.

## Output

- Record response or event schema.
- Identify error translation and information leakage.
- Confirm downstream consumers and compatibility expectations.

## Evidence labels

- `static`: direct source or build dependency
- `runtime`: observed from runtime configuration, trace, test, or logs
- `inferred`: likely path requiring confirmation
- `documented`: stated in architecture material but not yet verified in code
