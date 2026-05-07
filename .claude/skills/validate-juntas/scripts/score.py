"""score.py — Deterministic scoring for the /validate quality gate.

Reads junta JSON outputs and computes the weighted total score, status,
and artifact eligibility. NO LLM involved. Pure arithmetic.

Usage:
  python score.py FEATURE_NAME

Reads from:
  .claude/sdd/features/{feature}/_validate/01_SPEC_REPORT_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/02_CODE_REPORT_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/03_DELIVERY_DELTA_{FEATURE}.json

Writes to:
  .claude/sdd/features/{feature}/_validate/05_SCORING_{FEATURE}.json

Exit codes:
  0  Scoring complete and saved
  1  Missing input file
  2  JSON parse error
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

WEIGHTS: dict[str, float] = {
    "Spec Alignment": 0.30,
    "Code Quality": 0.25,
    "Architecture Fidelity": 0.20,
    "Security & DevOps": 0.15,
    "Production Readiness": 0.10,
}

PASS_THRESHOLD = 90.0
WARNING_THRESHOLD = 70.0


@dataclass(frozen=True)
class Scoring:
    feature: str
    timestamp: str
    formula: str
    dimensions: dict[str, dict[str, float]]
    total_score: float
    critical_count: int
    runbook_eligible: bool
    roadmap_eligible: bool
    status: str
    artifact_decision: str

    def to_dict(self) -> dict:
        return {
            "feature": self.feature,
            "timestamp": self.timestamp,
            "formula": self.formula,
            "dimensions": self.dimensions,
            "total_score": self.total_score,
            "critical_count": self.critical_count,
            "runbook_eligible": self.runbook_eligible,
            "roadmap_eligible": self.roadmap_eligible,
            "status": self.status,
            "artifact_decision": self.artifact_decision,
        }


def count_critical(*reports: dict) -> int:
    """Count CRITICAL findings across all junta reports."""
    total = 0
    for report in reports:
        for finding in report.get("findings", []):
            if finding.get("severity") == "CRITICAL":
                total += 1
    return total


def compute_dimensions(spec: dict, code: dict, delivery: dict) -> dict[str, dict[str, float]]:
    """Build the dimensions table from the three junta reports."""
    raw_scores = {
        "Spec Alignment": float(spec.get("alignment_score", 0.0)),
        "Code Quality": float(code.get("quality_score", 0.0)),
        "Architecture Fidelity": float(spec.get("architecture_score", 0.0)),
        "Security & DevOps": float(code.get("devops_score", 0.0)),
        "Production Readiness": float(delivery.get("delta_score", 0.0)),
    }
    dimensions = {}
    for name, raw in raw_scores.items():
        weight = WEIGHTS[name]
        dimensions[name] = {
            "raw": round(raw, 2),
            "weight": weight,
            "weighted": round(raw * weight, 2),
        }
    return dimensions


def total_from_dimensions(dimensions: dict[str, dict[str, float]]) -> float:
    return round(sum(d["weighted"] for d in dimensions.values()), 2)


def classify(total_score: float, critical_count: int) -> tuple[str, str, bool, bool]:
    """Return (status, artifact_decision, runbook_eligible, roadmap_eligible)."""
    runbook_eligible = total_score >= PASS_THRESHOLD and critical_count == 0
    roadmap_eligible = (
        WARNING_THRESHOLD <= total_score < PASS_THRESHOLD and critical_count == 0
    )

    if runbook_eligible:
        return "PASSED", "RUNBOOK", True, False
    if roadmap_eligible:
        return "WARNING", "ROADMAP", False, True
    return "FAILED", "REPORT_ONLY", False, False


def score(feature: str, spec: dict, code: dict, delivery: dict) -> Scoring:
    """Pure function: compute the full Scoring object from three junta reports."""
    dimensions = compute_dimensions(spec, code, delivery)
    total_score = total_from_dimensions(dimensions)
    critical_count = count_critical(spec, code, delivery)
    status, artifact_decision, runbook_eligible, roadmap_eligible = classify(
        total_score, critical_count
    )

    return Scoring(
        feature=feature,
        timestamp=datetime.now(timezone.utc).isoformat(),
        formula=(
            "score = spec.alignment*0.30 + code.quality*0.25 "
            "+ spec.architecture*0.20 + code.devops*0.15 + delivery.delta*0.10"
        ),
        dimensions=dimensions,
        total_score=total_score,
        critical_count=critical_count,
        runbook_eligible=runbook_eligible,
        roadmap_eligible=roadmap_eligible,
        status=status,
        artifact_decision=artifact_decision,
    )


def _find_feature_dir(feature: str, root: Path) -> Path:
    """Find the feature directory. Tries kebab-case, raw, and UPPER_SNAKE_CASE."""
    candidates = [
        root / feature.lower().replace("_", "-"),
        root / feature,
        root / feature.upper(),
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    matches = list(root.glob(f"*{feature}*"))
    if len(matches) == 1:
        return matches[0]
    raise FileNotFoundError(f"Feature directory not found for '{feature}' in {root}")


def main(feature_name: str) -> None:
    sdd_root = Path(".claude/sdd/features")
    feature_dir = _find_feature_dir(feature_name, sdd_root)
    validate_dir = feature_dir / "_validate"
    feature_upper = feature_name.upper().replace("-", "_")

    inputs = {
        "spec": validate_dir / f"01_SPEC_REPORT_{feature_upper}.json",
        "code": validate_dir / f"02_CODE_REPORT_{feature_upper}.json",
        "delivery": validate_dir / f"03_DELIVERY_DELTA_{feature_upper}.json",
    }
    for name, path in inputs.items():
        if not path.exists():
            print(f"ERROR: missing {name} junta output: {path}")
            sys.exit(1)

    try:
        spec = json.loads(inputs["spec"].read_text(encoding="utf-8"))
        code = json.loads(inputs["code"].read_text(encoding="utf-8"))
        delivery = json.loads(inputs["delivery"].read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: junta output is not valid JSON: {exc}")
        sys.exit(2)

    scoring = score(feature_upper, spec, code, delivery)
    output = validate_dir / f"05_SCORING_{feature_upper}.json"
    output.write_text(json.dumps(scoring.to_dict(), indent=2), encoding="utf-8")

    print(f"Score: {scoring.total_score:.1f}/100 | Status: {scoring.status}")
    print(f"Artifact: {scoring.artifact_decision} | CRITICAL findings: {scoring.critical_count}")
    print(f"Saved: {output}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python score.py FEATURE_NAME")
        sys.exit(1)
    main(sys.argv[1])
