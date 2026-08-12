#!/usr/bin/env python3
"""Calculate function-level CRAP scores from JSON or CSV input.

The canonical formula is:
    CRAP = complexity^2 * (1 - coverage / 100)^3 + complexity

Input schemas are documented in ../references/crap-input-schema.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class FunctionMetric:
    symbol: str
    file: str
    line: int | None
    complexity: float
    coverage: float
    coverage_type: str = "unspecified"
    tool: str = "unspecified"
    notes: str = ""


@dataclass(frozen=True)
class CrapResult:
    symbol: str
    file: str
    line: int | None
    complexity: float
    coverage: float
    crap: float
    band: str
    dominant_cause: str
    coverage_type: str
    tool: str
    notes: str


def calculate_crap(complexity: float, coverage: float) -> float:
    """Return the canonical CRAP score after validating inputs."""
    if not math.isfinite(complexity) or complexity < 1:
        raise ValueError(f"complexity must be a finite number >= 1; got {complexity!r}")
    if not math.isfinite(coverage) or not 0 <= coverage <= 100:
        raise ValueError(f"coverage must be a finite percentage from 0 to 100; got {coverage!r}")
    return complexity ** 2 * (1 - coverage / 100) ** 3 + complexity


def classify_band(score: float, target: float, critical: float) -> str:
    if score <= target:
        return "target"
    if score > critical:
        return "critical"
    return "warning"


def classify_cause(complexity: float, coverage: float, complexity_target: float = 6) -> str:
    complex_code = complexity > complexity_target
    low_coverage = coverage < 80
    if complex_code and low_coverage:
        return "high complexity and low coverage"
    if complex_code:
        return "structural complexity"
    if low_coverage:
        return "insufficient coverage"
    return "policy threshold interaction"


def _number(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric; got {value!r}") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite; got {value!r}")
    return result


def _line_number(value: Any) -> int | None:
    if value in (None, ""):
        return None
    try:
        line = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"line must be an integer >= 1; got {value!r}") from exc
    if line < 1:
        raise ValueError(f"line must be >= 1; got {line}")
    return line


def normalize_record(raw: dict[str, Any], index: int) -> FunctionMetric:
    symbol = str(raw.get("symbol", "")).strip()
    file_name = str(raw.get("file", "")).strip()
    if not symbol:
        raise ValueError(f"record {index}: symbol is required")
    if not file_name:
        raise ValueError(f"record {index}: file is required")

    metric = FunctionMetric(
        symbol=symbol,
        file=file_name,
        line=_line_number(raw.get("line")),
        complexity=_number(raw.get("complexity"), "complexity"),
        coverage=_number(raw.get("coverage"), "coverage"),
        coverage_type=str(raw.get("coverage_type", "unspecified")).strip() or "unspecified",
        tool=str(raw.get("tool", "unspecified")).strip() or "unspecified",
        notes=str(raw.get("notes", "")).strip(),
    )
    calculate_crap(metric.complexity, metric.coverage)
    return metric


def load_metrics(path: Path) -> list[FunctionMetric]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("functions")
        if not isinstance(data, list):
            raise ValueError("JSON input must be an array or an object with a 'functions' array")
        records = data
    elif suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as handle:
            records = list(csv.DictReader(handle))
    else:
        raise ValueError("input must use .json or .csv extension")

    metrics: list[FunctionMetric] = []
    errors: list[str] = []
    for index, raw in enumerate(records, start=1):
        if not isinstance(raw, dict):
            errors.append(f"record {index}: expected object, got {type(raw).__name__}")
            continue
        try:
            metrics.append(normalize_record(raw, index))
        except ValueError as exc:
            errors.append(str(exc))
    if errors:
        raise ValueError("invalid input:\n- " + "\n- ".join(errors))
    if not metrics:
        raise ValueError("input contains no function metrics")
    return metrics


def build_results(metrics: Iterable[FunctionMetric], target: float, critical: float) -> list[CrapResult]:
    if target < 1:
        raise ValueError("target must be >= 1")
    if critical <= target:
        raise ValueError("critical threshold must be greater than target")

    results = []
    for metric in metrics:
        score = calculate_crap(metric.complexity, metric.coverage)
        results.append(
            CrapResult(
                symbol=metric.symbol,
                file=metric.file,
                line=metric.line,
                complexity=metric.complexity,
                coverage=metric.coverage,
                crap=round(score, 4),
                band=classify_band(score, target, critical),
                dominant_cause=classify_cause(metric.complexity, metric.coverage, target),
                coverage_type=metric.coverage_type,
                tool=metric.tool,
                notes=metric.notes,
            )
        )
    return sorted(results, key=lambda row: (-row.crap, row.file, row.line or 0, row.symbol))


def markdown_report(results: list[CrapResult], target: float, critical: float) -> str:
    lines = [
        "# CRAP Complexity Report",
        "",
        f"- Target maximum: `{target:g}`",
        f"- Critical above: `{critical:g}`",
        f"- Functions analyzed: `{len(results)}`",
        "",
        "| Rank | Function | Location | CC | Coverage | CRAP | Band | Dominant cause |",
        "|---:|---|---|---:|---:|---:|---|---|",
    ]
    for rank, row in enumerate(results, start=1):
        location = row.file if row.line is None else f"{row.file}:{row.line}"
        symbol = row.symbol.replace("|", "\\|")
        cause = row.dominant_cause.replace("|", "\\|")
        lines.append(
            f"| {rank} | `{symbol}` | `{location}` | {row.complexity:g} | "
            f"{row.coverage:.2f}% | {row.crap:.2f} | {row.band} | {cause} |"
        )
    lines.extend(["", "## Summary", ""])
    for band in ("critical", "warning", "target"):
        count = sum(1 for result in results if result.band == band)
        lines.append(f"- {band.title()}: {count}")
    return "\n".join(lines) + "\n"


def csv_report(results: list[CrapResult]) -> str:
    import io
    buffer = io.StringIO()
    fieldnames = list(asdict(results[0]).keys())
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for result in results:
        writer.writerow(asdict(result))
    return buffer.getvalue()


def render(results: list[CrapResult], output_format: str, target: float, critical: float) -> str:
    if output_format == "markdown":
        return markdown_report(results, target, critical)
    if output_format == "json":
        return json.dumps([asdict(result) for result in results], indent=2) + "\n"
    if output_format == "csv":
        return csv_report(results)
    raise ValueError(f"unsupported format: {output_format}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calculate function-level CRAP scores")
    parser.add_argument("input", type=Path, help="JSON or CSV input file")
    parser.add_argument("--format", choices=("markdown", "json", "csv"), default="markdown")
    parser.add_argument("--output", type=Path, help="Write report to this path instead of stdout")
    parser.add_argument("--target", type=float, default=6.0, help="Target maximum score")
    parser.add_argument("--critical", type=float, default=30.0, help="Scores above this are critical")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        metrics = load_metrics(args.input)
        results = build_results(metrics, args.target, args.critical)
        report = render(results, args.format, args.target, args.critical)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report, encoding="utf-8")
        else:
            sys.stdout.write(report)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
