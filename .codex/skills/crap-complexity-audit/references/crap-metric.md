# CRAP Metric Reference

## Formula

```text
CRAP = CC² × (1 - coverage/100)³ + CC
```

- `CC`: cyclomatic complexity for one function or method
- `coverage`: automated test coverage for that same function from 0 to 100

## Interpretation examples

| CC | Coverage | CRAP | Interpretation |
|---:|---:|---:|---|
| 2 | 100 | 2.00 | Low inherent complexity and fully executed by tests |
| 6 | 100 | 6.00 | At strict target because coverage removes the penalty term |
| 6 | 50 | 10.50 | Moderate complexity with material untested risk |
| 10 | 80 | 10.80 | Complexity remains visible despite strong coverage |
| 15 | 50 | 43.13 | Critical untested complexity |
| 15 | 100 | 15.00 | Well-covered but still structurally complex |

## Correct use

Use CRAP to prioritize maintenance work, not to prove design quality. A score identifies the interaction between branching and test execution. Inspect assertion quality, mutation resistance, coupling, naming, and domain complexity separately.

## Coverage caveat

The original formula assumes a coverage value, but tools differ:

- Line or statement coverage may miss branch alternatives.
- Branch coverage better reflects conditional paths but still does not prove assertions.
- Function coverage is too coarse for the formula.
- Estimated reachability is not canonical coverage.

Record the coverage type in every report.

## Threshold caveat

Historical documentation commonly treats scores above 30 as unacceptable. The supplied Robert Martin interview describes an operational practice of driving scores below six. Preserve both:

- `<= 6`: strict target for code actively maintained by agents
- `> 30`: critical risk indicator

Use local policy to decide treatment of the middle band.

## Sources

- https://testing.googleblog.com/2011/02/this-code-is-crap.html
- https://dx42.github.io/gmetrics/metrics/CrapMetric.html
