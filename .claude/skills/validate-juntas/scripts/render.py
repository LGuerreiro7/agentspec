"""render.py — Template renderer for /validate junta outputs.

Reads intermediate JSON files from _validate/ and renders final markdown
artifacts using SDD templates. Pure string substitution. No LLM.

Usage:
  python render.py FEATURE_NAME

Reads from:
  .claude/sdd/features/{feature}/_validate/01_SPEC_REPORT_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/02_CODE_REPORT_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/03_DELIVERY_DELTA_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/04_COUNCIL_VERDICT_{FEATURE}.json
  .claude/sdd/features/{feature}/_validate/05_SCORING_{FEATURE}.json

Writes to:
  .claude/sdd/features/{feature}/VALIDATION_REPORT_{FEATURE}.md   (always)
  .claude/sdd/features/{feature}/RUNBOOK_{FEATURE}.md             (if PASSED)
  .claude/sdd/features/{feature}/ROADMAP_{FEATURE}.md             (if WARNING)
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

SDD_ROOT = Path(".claude/sdd")
TEMPLATES_DIR = SDD_ROOT / "templates"
FEATURES_DIR = SDD_ROOT / "features"


# --- Helpers ------------------------------------------------------------


def _find_feature_dir(feature: str) -> Path:
    """Find feature directory. Tries kebab-case, raw, then UPPER_SNAKE_CASE."""
    candidates = [
        FEATURES_DIR / feature.lower().replace("_", "-"),
        FEATURES_DIR / feature,
        FEATURES_DIR / feature.upper(),
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    matches = list(FEATURES_DIR.glob(f"*{feature}*"))
    if len(matches) == 1:
        return matches[0]
    raise FileNotFoundError(f"Feature directory not found for '{feature}' in {FEATURES_DIR}")


def _load_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _gate(score: float) -> str:
    if score >= 90.0:
        return "PASS"
    if score >= 70.0:
        return "WARNING"
    return "FAIL"


def _scoring_rows(scoring: dict) -> str:
    """Render the dimension table rows from the scoring JSON."""
    dims = scoring.get("dimensions", {})
    rows = []
    for dimension, weight_pct in [
        ("Spec Alignment", "30%"),
        ("Code Quality", "25%"),
        ("Architecture Fidelity", "20%"),
        ("Security & DevOps", "15%"),
        ("Production Readiness", "10%"),
    ]:
        dim_data = dims.get(dimension, {})
        if isinstance(dim_data, dict):
            raw = float(dim_data.get("raw", 0.0))
            weighted = float(dim_data.get("weighted", 0.0))
        else:
            raw = float(dim_data)
            weighted = 0.0
        rows.append(f"| {dimension} | {weight_pct} | {raw:.1f} | {weighted:.2f} |")
    return "\n".join(rows)


def _critical_rows(spec: dict, code: dict, delivery: dict) -> str:
    """Build a markdown table of CRITICAL findings across all juntas."""
    criticals = []
    for source_name, source in [("spec", spec), ("code", code), ("delivery", delivery)]:
        for f in source.get("findings", []):
            if f.get("severity") == "CRITICAL":
                criticals.append((source_name, f))
    if not criticals:
        return "| — | None — feature is eligible for Ship | — | — |"
    rows = []
    for i, (source, f) in enumerate(criticals, 1):
        title = str(f.get("title", "Untitled")).replace("|", "/")
        category = str(f.get("category", "General")).replace("|", "/")
        description = str(f.get("description", "")).replace("|", "/")
        rows.append(f"| CRIT-{i:02d} | {title} | {source}/{category} | {description} |")
    return "\n".join(rows)


def _gap_rows(delivery: dict, spec: dict) -> str:
    """Build a markdown table of delivery gaps."""
    gaps = []
    for gap in delivery.get("logic_gaps", []):
        gaps.append({"description": str(gap), "severity": "MEDIUM"})
    for missing in delivery.get("missing_files", []):
        gaps.append({"description": f"Missing file: {missing}", "severity": "HIGH"})
    for f in spec.get("findings", []):
        if f.get("severity") in ("CRITICAL", "HIGH"):
            gaps.append(f)
    if not gaps:
        return "| — | None | — |"
    return "\n".join(
        f"| GAP-{i:02d} | "
        f"{str(g.get('description', g.get('title', ''))).replace('|', '/')} | "
        f"{g.get('severity', 'MEDIUM')} |"
        for i, g in enumerate(gaps, 1)
    )


def _roadmap_rows(delivery: dict, spec: dict, code: dict) -> str:
    """Build remediation roadmap rows from findings and gaps."""
    items = []
    for gap in delivery.get("logic_gaps", []):
        items.append(("Delivery", str(gap), "MEDIUM"))
    for f in spec.get("findings", []):
        items.append(
            ("Spec", str(f.get("description", f.get("title", ""))), str(f.get("severity", "MEDIUM")))
        )
    for f in code.get("findings", []):
        items.append(
            ("Code", str(f.get("description", f.get("title", ""))), str(f.get("severity", "MEDIUM")))
        )
    if not items:
        return "| — | — | Re-run /validate after implementation changes | — | — |"
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    items.sort(key=lambda x: severity_order.get(x[2], 9))
    rows = []
    for i, (source, description, severity) in enumerate(items[:15], 1):
        priority = "P1" if severity in ("CRITICAL", "HIGH") else "P2" if severity == "MEDIUM" else "P3"
        clean = description.replace("|", "/")
        rows.append(f"| {priority} | GAP-{i:02d} | {clean} | {severity} | {source} |")
    return "\n".join(rows)


def _top_risks_text(council: dict) -> str:
    risks = council.get("top_risks", [])
    if not risks:
        return "No risks recorded by the council."
    return "\n".join(f"- {r}" for r in risks)


def _operational_notes_text(council: dict) -> str:
    notes = council.get("operational_notes", [])
    if not notes:
        return "No operational notes recorded by the council."
    return "\n".join(f"- {n}" for n in notes)


# --- Renderers ----------------------------------------------------------


def render_validation_report(
    feature: str, spec: dict, code: dict, delivery: dict, scoring: dict, council: dict
) -> str:
    template = _load_template("VALIDATION_REPORT_TEMPLATE.md")
    score_val = float(scoring.get("total_score", 0.0))
    critical_count = int(scoring.get("critical_count", 0))
    runbook_eligible = bool(scoring.get("runbook_eligible", False))
    roadmap_eligible = bool(scoring.get("roadmap_eligible", False))
    verdict = "Approved for Production" if runbook_eligible else "Remediation Required"
    prod_decision = (
        "Approved for production runbook generation."
        if runbook_eligible
        else "Requires remediation before production approval."
    )

    dims = scoring.get("dimensions", {})

    def _raw(name: str) -> str:
        d = dims.get(name, {})
        if isinstance(d, dict):
            return f"{float(d.get('raw', 0.0)):.1f}"
        return f"{float(d):.1f}"

    def _weighted(name: str) -> str:
        d = dims.get(name, {})
        if isinstance(d, dict):
            return f"{float(d.get('weighted', 0.0)):.2f}"
        return "0.00"

    replacements = {
        "{FEATURE_NAME}": feature,
        "{YYYY-MM-DD}": date.today().isoformat(),
        "{SCORE}": f"{score_val:.1f}",
        "{VERDICT}": verdict,
        "{RECOMMENDED_ARTIFACT}": str(scoring.get("artifact_decision", "VALIDATION_REPORT")),
        "{EXECUTIVE_SUMMARY}": str(
            council.get("executive_summary", "Validation completed. Review scoring and gaps.")
        ),
        "{PRODUCTION_READINESS_DECISION}": str(
            council.get("production_readiness_assessment", prod_decision)
        ),
        "{RUNBOOK_ELIGIBILITY}": "Eligible" if runbook_eligible else "Not eligible",
        "{ROADMAP_ELIGIBILITY}": "Eligible" if roadmap_eligible else "Not eligible",
        "{BLOCKING_ISSUE_COUNT}": str(critical_count),
        "{SPEC_ALIGNMENT_RAW}": _raw("Spec Alignment"),
        "{SPEC_ALIGNMENT_WEIGHTED}": _weighted("Spec Alignment"),
        "{CODE_QUALITY_RAW}": _raw("Code Quality"),
        "{CODE_QUALITY_WEIGHTED}": _weighted("Code Quality"),
        "{ARCH_FIDELITY_RAW}": _raw("Architecture Fidelity"),
        "{ARCH_FIDELITY_WEIGHTED}": _weighted("Architecture Fidelity"),
        "{DEVOPS_RAW}": _raw("Security & DevOps"),
        "{DEVOPS_WEIGHTED}": _weighted("Security & DevOps"),
        "{PROD_READINESS_RAW}": _raw("Production Readiness"),
        "{PROD_READINESS_WEIGHTED}": _weighted("Production Readiness"),
        "{SPEC_GATE_RESULT}": _gate(float(spec.get("alignment_score", 0.0))),
        "{ARCH_GATE_RESULT}": _gate(float(spec.get("architecture_score", 0.0))),
        "{CODE_GATE_RESULT}": _gate(float(code.get("quality_score", 0.0))),
        "{DEVOPS_GATE_RESULT}": _gate(float(code.get("devops_score", 0.0))),
        "{READINESS_GATE_RESULT}": _gate(float(delivery.get("delta_score", 0.0))),
        "{CRITICAL_ISSUE_ROWS}": _critical_rows(spec, code, delivery),
        "{GAP_ROWS}": _gap_rows(delivery, spec),
        "{TOP_RISKS}": _top_risks_text(council),
    }
    content = template
    for old, new in replacements.items():
        content = content.replace(old, new)
    return content


def render_runbook(feature: str, scoring: dict, council: dict) -> str:
    template = _load_template("RUNBOOK_TEMPLATE.md")
    replacements = {
        "{FEATURE_NAME}": feature,
        "{YYYY-MM-DD}": date.today().isoformat(),
        "{VALIDATION_SCORE}": f"{float(scoring.get('total_score', 0)):.1f}",
        "{CRITICAL_ISSUE_COUNT}": str(scoring.get("critical_count", 0)),
        "{RELEASE_SUMMARY}": str(
            council.get(
                "executive_summary",
                "Feature passed validation and is eligible for production deployment.",
            )
        ),
        "{SMOKE_TESTS}": "TBD — define smoke test commands for this feature",
        "{DEPLOYMENT_STEPS}": "TBD — define ordered deployment steps",
        "{MONITORING_NOTES}": _operational_notes_text(council),
        "{ROLLBACK_TRIGGER}": (
            "Roll back if any smoke test fails, error rate exceeds the project threshold, "
            "or data quality regression is observed in the first 30 minutes."
        ),
        "{ROLLBACK_PROCEDURE}": "TBD — define rollback procedure for this deployment",
        "{OPERATIONAL_NOTES}": _operational_notes_text(council),
        "{FEATURE_OWNER}": "TBD",
        "{ONCALL}": "TBD",
    }
    content = template
    for old, new in replacements.items():
        content = content.replace(old, new)
    return content


def render_roadmap(
    feature: str, spec: dict, code: dict, delivery: dict, scoring: dict, council: dict
) -> str:
    template = _load_template("ROADMAP_TEMPLATE.md")
    score_val = float(scoring.get("total_score", 0.0))
    dims = scoring.get("dimensions", {})

    def _raw(name: str) -> float:
        d = dims.get(name, {})
        if isinstance(d, dict):
            return float(d.get("raw", 0.0))
        return float(d)

    def _gap(name: str) -> str:
        gap = max(0.0, 85.0 - _raw(name))
        return f"{gap:.1f}"

    def _priority(name: str) -> str:
        gap = 85.0 - _raw(name)
        if gap >= 15:
            return "P1"
        if gap >= 5:
            return "P2"
        return "P3"

    replacements = {
        "{FEATURE_NAME}": feature,
        "{YYYY-MM-DD}": date.today().isoformat(),
        "{CURRENT_SCORE}": f"{score_val:.1f}",
        "{CURRENT_VERDICT}": str(scoring.get("status", "WARNING")),
        "{TOTAL_GAP}": f"{max(0.0, 90.0 - score_val):.1f}",
        "{REMEDIATION_SUMMARY}": str(
            council.get(
                "executive_summary",
                "Validation found gaps that must be addressed before Ship.",
            )
        ),
        "{ROADMAP_ROWS}": _roadmap_rows(delivery, spec, code),
        "{TOP_RISKS}": _top_risks_text(council),
        "{SPEC_ALIGNMENT_RAW}": f"{_raw('Spec Alignment'):.1f}",
        "{SPEC_GAP}": _gap("Spec Alignment"),
        "{SPEC_PRIORITY}": _priority("Spec Alignment"),
        "{CODE_QUALITY_RAW}": f"{_raw('Code Quality'):.1f}",
        "{CODE_GAP}": _gap("Code Quality"),
        "{CODE_PRIORITY}": _priority("Code Quality"),
        "{ARCH_FIDELITY_RAW}": f"{_raw('Architecture Fidelity'):.1f}",
        "{ARCH_GAP}": _gap("Architecture Fidelity"),
        "{ARCH_PRIORITY}": _priority("Architecture Fidelity"),
        "{DEVOPS_RAW}": f"{_raw('Security & DevOps'):.1f}",
        "{DEVOPS_GAP}": _gap("Security & DevOps"),
        "{DEVOPS_PRIORITY}": _priority("Security & DevOps"),
        "{PROD_READINESS_RAW}": f"{_raw('Production Readiness'):.1f}",
        "{PROD_GAP}": _gap("Production Readiness"),
        "{PROD_PRIORITY}": _priority("Production Readiness"),
        "{CRITICAL_REMEDIATION_STEPS}": _critical_rows(spec, code, delivery),
        "{HIGH_REMEDIATION_STEPS}": _roadmap_rows(delivery, spec, code),
    }
    content = template
    for old, new in replacements.items():
        content = content.replace(old, new)
    return content


# --- Main ---------------------------------------------------------------


def main(feature_name: str) -> None:
    feature_dir = _find_feature_dir(feature_name)
    validate_dir = feature_dir / "_validate"
    if not validate_dir.is_dir():
        print(f"ERROR: _validate/ directory not found in {feature_dir}")
        sys.exit(1)

    feature_upper = feature_name.upper().replace("-", "_")
    required = {
        "spec": validate_dir / f"01_SPEC_REPORT_{feature_upper}.json",
        "code": validate_dir / f"02_CODE_REPORT_{feature_upper}.json",
        "delivery": validate_dir / f"03_DELIVERY_DELTA_{feature_upper}.json",
        "council": validate_dir / f"04_COUNCIL_VERDICT_{feature_upper}.json",
        "scoring": validate_dir / f"05_SCORING_{feature_upper}.json",
    }
    for name, path in required.items():
        if not path.exists():
            print(f"ERROR: missing {name} file: {path}")
            sys.exit(1)

    spec = _load_json(required["spec"])
    code = _load_json(required["code"])
    delivery = _load_json(required["delivery"])
    council = _load_json(required["council"])
    scoring = _load_json(required["scoring"])

    # Always render validation report
    report = render_validation_report(feature_upper, spec, code, delivery, scoring, council)
    report_path = feature_dir / f"VALIDATION_REPORT_{feature_upper}.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"VALIDATION_REPORT: {report_path}")

    # Conditional artifacts
    if scoring.get("runbook_eligible"):
        runbook = render_runbook(feature_upper, scoring, council)
        runbook_path = feature_dir / f"RUNBOOK_{feature_upper}.md"
        runbook_path.write_text(runbook, encoding="utf-8")
        print(f"RUNBOOK: {runbook_path}")
    elif scoring.get("roadmap_eligible"):
        roadmap = render_roadmap(feature_upper, spec, code, delivery, scoring, council)
        roadmap_path = feature_dir / f"ROADMAP_{feature_upper}.md"
        roadmap_path.write_text(roadmap, encoding="utf-8")
        print(f"ROADMAP: {roadmap_path}")
    else:
        print("Score too low or CRITICAL issues present — report only, no RUNBOOK/ROADMAP")

    print(f"\nScore: {float(scoring.get('total_score', 0)):.1f}/100 | Status: {scoring.get('status', 'UNKNOWN')}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python render.py FEATURE_NAME")
        sys.exit(1)
    main(sys.argv[1])
