# Dependency and Architecture Tool Selection

Prefer tools already installed and configured. Add a dependency only after explaining installation cost, language coverage, CI integration, and expected signal.

## JavaScript and TypeScript

### dependency-cruiser

Use for dependency rules, cycle detection, orphans, missing package declarations, and graph output.

Official project: https://github.com/sverweij/dependency-cruiser

Typical discovery commands:

```bash
npx depcruise --init
npx depcruise src --output-type err
npx depcruise src --output-type dot | dot -Tsvg > dependency-graph.svg
```

Review repository scripts before running initialization because it writes configuration.

## Python

### Import Linter

Use for layered, forbidden, independence, and contract-based import rules.

Official documentation: https://import-linter.readthedocs.io/

Typical command:

```bash
lint-imports
```

### pydeps

Use when a dependency visualization already exists in the project or lightweight package graphs are needed. Verify dynamic-import limitations.

## Java and JVM

### ArchUnit

Use for executable package, class, layer, slice, and cycle rules in the test suite.

Official project: https://www.archunit.org/

### jdeps

Use for compiled Java dependency inspection when available in the JDK. Confirm module-path and generated-code implications.

## .NET

Use existing architecture-test libraries or Roslyn analyzers configured by the repository. Evaluate package and namespace rules at test time. Avoid introducing a proprietary analyzer without user approval.

## Multi-language repositories

Use build-system metadata, package manifests, service catalogs, and language-native tools. Normalize results at the module level instead of forcing a single analyzer across unsupported languages.

## Selection questions

- Does the tool understand the language and module system?
- Does it distinguish type-only, test, dev, and runtime dependencies?
- Can rules run in CI and fail deterministically?
- Can findings link back to source edges?
- Does it handle monorepo path aliases and generated code?
- Does it produce machine-readable output?
- What dynamic behavior will it miss?
