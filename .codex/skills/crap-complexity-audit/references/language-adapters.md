# Complexity and Coverage Adapters

Use repository-native commands first. The following options are starting points, not mandatory dependencies.

## Multi-language complexity

### Lizard

Official project: https://github.com/terryyin/lizard

Lizard supports many languages and can warn on cyclomatic complexity thresholds. Confirm parser support for the project's language features.

```bash
lizard -C 6 -w src
lizard --csv src > lizard.csv
```

## Python

- Complexity: Radon or Lizard
- Coverage: coverage.py or pytest-cov
- Prefer branch coverage where configured

Example discovery:

```bash
pytest --cov=src --cov-branch --cov-report=json
radon cc src -j
```

A custom adapter may be required to map coverage regions to exact functions.

## JavaScript and TypeScript

- Complexity: ESLint `complexity`, `max-lines-per-function`, and `max-params`, or Lizard
- Coverage: Istanbul-compatible output from c8, Jest, or Vitest

Prefer `coverage-final.json` when function mapping is available.

## Java and Kotlin

- Complexity: existing PMD, Checkstyle, Sonar, or build analyzer
- Coverage: JaCoCo XML
- Architecture: ArchUnit for persistent boundary rules

Map methods by class, method descriptor, source file, and line where possible.

## .NET

- Coverage: coverlet or dotnet-coverage
- Complexity: existing Roslyn analyzer or code-metrics tool

Avoid assuming that assembly-level metrics can be converted to function CRAP.

## Go

- Complexity: gocyclo or Lizard
- Coverage: `go test -coverprofile`

Function-level coverage may require parsing profile ranges against AST function boundaries.

## Rust

- Coverage: cargo-llvm-cov
- Complexity: repository-approved analyzer

Treat macro-generated code and monomorphized paths carefully.

## Adapter acceptance criteria

- Match coverage and complexity from the same revision.
- Produce one record per function.
- Preserve file and line identity.
- Record coverage type and tool version.
- Fail loudly on ambiguous matches.
- Report unmatched complexity and coverage records.
