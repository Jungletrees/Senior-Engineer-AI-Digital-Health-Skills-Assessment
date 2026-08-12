# CRAP Input Schema

## JSON

```json
[
  {
    "symbol": "package.module:function_name",
    "file": "src/package/module.py",
    "line": 42,
    "complexity": 8,
    "coverage": 72.5,
    "coverage_type": "branch",
    "tool": "lizard + coverage adapter",
    "notes": "optional"
  }
]
```

A wrapper object with a `functions` array is also accepted:

```json
{
  "revision": "git-sha",
  "functions": []
}
```

## CSV

Required columns:

```text
symbol,file,line,complexity,coverage
```

Optional columns:

```text
coverage_type,tool,notes
```

## Validation rules

- `symbol`: non-empty string
- `file`: non-empty string
- `line`: integer at least 1 when supplied
- `complexity`: numeric value at least 1
- `coverage`: numeric value from 0 to 100
- `coverage_type`: document `line`, `statement`, `branch`, or `estimated`

Use file and line to disambiguate overloaded, anonymous, nested, or repeated symbol names.
