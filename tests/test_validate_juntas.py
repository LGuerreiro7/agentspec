"""Tests for the /validate quality gate scripts (score.py and render.py).

These tests verify the deterministic contract that the validate-agent depends on:
- Scoring math is pure arithmetic (no LLM)
- Status and artifact eligibility follow the documented thresholds
- Rendering produces complete markdown without leftover placeholders
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

# Load score.py and render.py as modules without requiring a package install.
_REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS_DIR = _REPO_ROOT / ".claude" / "skills" / "validate-juntas" / "scripts"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec for {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def score_module():
    return _load_module("validate_score", _SCRIPTS_DIR / "score.py")


@pytest.fixture(scope="module")
def render_module():
    return _load_module("validate_render", _SCRIPTS_DIR / "render.py")


# --- Fixtures -----------------------------------------------------------


@pytest.fixture
def passing_reports():
    """Junta reports that should produce a PASSED verdict."""
    spec = {
        "feature": "TEST_FEATURE",
        "alignment_score": 95.0,
        "architecture_score": 92.0,
        "requirement_coverage": 95.0,
        "findings": [],
        "status": "PASSED",
    }
    code = {
        "feature": "TEST_FEATURE",
        "quality_score": 91.0,
        "devops_score": 90.0,
        "test_coverage": 88.0,
        "lint_issues": 0,
        "type_errors": 0,
        "findings": [],
        "status": "PASSED",
    }
    delivery = {
        "feature": "TEST_FEATURE",
        "missing_files": [],
        "unexpected_files": [],
        "logic_gaps": [],
        "requirement_map": {"req_1": "DELIVERED"},
        "delta_score": 95.0,
        "status": "PASSED",
        "findings": [],
    }
    return spec, code, delivery


@pytest.fixture
def warning_reports():
    """Junta reports producing 70 <= score < 90 with no CRITICAL findings."""
    spec = {
        "feature": "TEST_FEATURE",
        "alignment_score": 80.0,
        "architecture_score": 75.0,
        "requirement_coverage": 80.0,
        "findings": [
            {
                "title": "Partial spec coverage",
                "description": "Two SHOULD goals not delivered",
                "severity": "MEDIUM",
                "category": "Requirements",
            }
        ],
        "status": "WARNING",
    }
    code = {
        "feature": "TEST_FEATURE",
        "quality_score": 78.0,
        "devops_score": 72.0,
        "test_coverage": None,
        "lint_issues": 5,
        "type_errors": 2,
        "findings": [
            {
                "title": "Missing test coverage",
                "description": "No tests for transformation module",
                "severity": "HIGH",
                "category": "Testing",
            }
        ],
        "status": "WARNING",
    }
    delivery = {
        "feature": "TEST_FEATURE",
        "missing_files": ["projects/test_feature/optional_module.py"],
        "unexpected_files": [],
        "logic_gaps": ["Retry logic mentioned in DESIGN but not implemented"],
        "requirement_map": {"req_1": "DELIVERED", "req_2": "PARTIAL"},
        "delta_score": 75.0,
        "status": "WARNING",
        "findings": [],
    }
    return spec, code, delivery


@pytest.fixture
def critical_reports():
    """Reports with a CRITICAL finding — must FAIL regardless of score."""
    spec = {
        "feature": "TEST_FEATURE",
        "alignment_score": 95.0,
        "architecture_score": 95.0,
        "requirement_coverage": 95.0,
        "findings": [],
        "status": "PASSED",
    }
    code = {
        "feature": "TEST_FEATURE",
        "quality_score": 95.0,
        "devops_score": 95.0,
        "test_coverage": 95.0,
        "lint_issues": 0,
        "type_errors": 0,
        "findings": [
            {
                "title": "Hardcoded API key",
                "description": "AWS access key found in src/config.py:42",
                "severity": "CRITICAL",
                "category": "Security",
                "file_path": "src/config.py",
                "line_number": 42,
            }
        ],
        "status": "FAILED",
    }
    delivery = {
        "feature": "TEST_FEATURE",
        "missing_files": [],
        "unexpected_files": [],
        "logic_gaps": [],
        "requirement_map": {},
        "delta_score": 95.0,
        "status": "PASSED",
        "findings": [],
    }
    return spec, code, delivery


# --- Scoring Tests ------------------------------------------------------


class TestScoring:
    def test_passing_score_produces_runbook_eligible(self, score_module, passing_reports):
        spec, code, delivery = passing_reports
        result = score_module.score("TEST_FEATURE", spec, code, delivery)

        assert result.total_score >= 90.0
        assert result.critical_count == 0
        assert result.runbook_eligible is True
        assert result.roadmap_eligible is False
        assert result.status == "PASSED"
        assert result.artifact_decision == "RUNBOOK"

    def test_warning_score_produces_roadmap_eligible(self, score_module, warning_reports):
        spec, code, delivery = warning_reports
        result = score_module.score("TEST_FEATURE", spec, code, delivery)

        assert 70.0 <= result.total_score < 90.0
        assert result.critical_count == 0
        assert result.runbook_eligible is False
        assert result.roadmap_eligible is True
        assert result.status == "WARNING"
        assert result.artifact_decision == "ROADMAP"

    def test_critical_finding_blocks_regardless_of_score(self, score_module, critical_reports):
        spec, code, delivery = critical_reports
        result = score_module.score("TEST_FEATURE", spec, code, delivery)

        # Score is high but CRITICAL forces FAILED
        assert result.total_score >= 90.0
        assert result.critical_count == 1
        assert result.runbook_eligible is False
        assert result.roadmap_eligible is False
        assert result.status == "FAILED"
        assert result.artifact_decision == "REPORT_ONLY"

    def test_weights_sum_to_one(self, score_module):
        assert sum(score_module.WEIGHTS.values()) == pytest.approx(1.0)

    def test_formula_matches_documented_weights(self, score_module):
        # Verify the exact weight assignment documented in the contract
        assert score_module.WEIGHTS["Spec Alignment"] == 0.30
        assert score_module.WEIGHTS["Code Quality"] == 0.25
        assert score_module.WEIGHTS["Architecture Fidelity"] == 0.20
        assert score_module.WEIGHTS["Security & DevOps"] == 0.15
        assert score_module.WEIGHTS["Production Readiness"] == 0.10

    def test_dimensions_table_has_all_five(self, score_module, passing_reports):
        spec, code, delivery = passing_reports
        result = score_module.score("TEST_FEATURE", spec, code, delivery)

        expected = {
            "Spec Alignment",
            "Code Quality",
            "Architecture Fidelity",
            "Security & DevOps",
            "Production Readiness",
        }
        assert set(result.dimensions.keys()) == expected
        for dim in result.dimensions.values():
            assert {"raw", "weight", "weighted"} <= set(dim.keys())

    def test_count_critical_aggregates_across_juntas(self, score_module):
        spec = {"findings": [{"severity": "CRITICAL"}, {"severity": "HIGH"}]}
        code = {"findings": [{"severity": "CRITICAL"}]}
        delivery = {"findings": [{"severity": "MEDIUM"}]}
        assert score_module.count_critical(spec, code, delivery) == 2

    def test_classify_threshold_boundaries(self, score_module):
        # Exactly 90.0 with 0 criticals → PASSED
        assert score_module.classify(90.0, 0)[0] == "PASSED"
        # 89.99 → WARNING
        assert score_module.classify(89.99, 0)[0] == "WARNING"
        # Exactly 70.0 → WARNING
        assert score_module.classify(70.0, 0)[0] == "WARNING"
        # 69.99 → FAILED
        assert score_module.classify(69.99, 0)[0] == "FAILED"
        # Any critical → FAILED
        assert score_module.classify(99.0, 1)[0] == "FAILED"


# --- Rendering Tests ----------------------------------------------------


class TestRender:
    def test_gate_thresholds(self, render_module):
        assert render_module._gate(95.0) == "PASS"
        assert render_module._gate(90.0) == "PASS"
        assert render_module._gate(89.99) == "WARNING"
        assert render_module._gate(70.0) == "WARNING"
        assert render_module._gate(69.99) == "FAIL"

    def test_critical_rows_empty_when_no_findings(self, render_module):
        rows = render_module._critical_rows({"findings": []}, {"findings": []}, {"findings": []})
        assert "None" in rows

    def test_critical_rows_collects_from_all_juntas(self, render_module, critical_reports):
        spec, code, delivery = critical_reports
        rows = render_module._critical_rows(spec, code, delivery)
        assert "Hardcoded API key" in rows
        assert "code/Security" in rows  # source/category format

    def test_gap_rows_includes_missing_files(self, render_module, warning_reports):
        spec, code, delivery = warning_reports
        rows = render_module._gap_rows(delivery, spec)
        assert "Missing file" in rows
        assert "Retry logic" in rows  # logic gap

    def test_validation_report_renders_without_placeholder_residue(
        self, render_module, score_module, passing_reports
    ):
        spec, code, delivery = passing_reports
        scoring_obj = score_module.score("TEST_FEATURE", spec, code, delivery)
        scoring = scoring_obj.to_dict()
        council = {
            "feature": "TEST_FEATURE",
            "executive_summary": "Feature is production-ready with strong scores across the board.",
            "operational_notes": ["Monitor error rate", "Watch latency p95"],
            "top_risks": ["Risk: traffic spike if no autoscaling"],
            "production_readiness_assessment": "Ready to ship.",
        }

        rendered = render_module.render_validation_report(
            "TEST_FEATURE", spec, code, delivery, scoring, council
        )

        # No leftover placeholders
        assert "{FEATURE_NAME}" not in rendered
        assert "{SCORE}" not in rendered
        assert "{EXECUTIVE_SUMMARY}" not in rendered

        # Content is present
        assert "TEST_FEATURE" in rendered
        assert "Feature is production-ready" in rendered
        assert "Approved for Production" in rendered

    def test_runbook_renders_for_passing_feature(
        self, render_module, score_module, passing_reports
    ):
        spec, code, delivery = passing_reports
        scoring_obj = score_module.score("TEST_FEATURE", spec, code, delivery)
        scoring = scoring_obj.to_dict()
        council = {
            "feature": "TEST_FEATURE",
            "executive_summary": "All checks passed.",
            "operational_notes": ["Monitor error rate after deploy"],
            "top_risks": [],
            "production_readiness_assessment": "Ready.",
        }

        rendered = render_module.render_runbook("TEST_FEATURE", scoring, council)

        assert "{FEATURE_NAME}" not in rendered
        assert "{VALIDATION_SCORE}" not in rendered
        assert "TEST_FEATURE" in rendered
        assert "Monitor error rate after deploy" in rendered

    def test_roadmap_renders_for_warning_feature(
        self, render_module, score_module, warning_reports
    ):
        spec, code, delivery = warning_reports
        scoring_obj = score_module.score("TEST_FEATURE", spec, code, delivery)
        scoring = scoring_obj.to_dict()
        council = {
            "feature": "TEST_FEATURE",
            "executive_summary": "Gaps in test coverage block production.",
            "operational_notes": [],
            "top_risks": ["Risk: untested transformations could fail silently"],
            "production_readiness_assessment": "Not ready.",
        }

        rendered = render_module.render_roadmap(
            "TEST_FEATURE", spec, code, delivery, scoring, council
        )

        assert "{FEATURE_NAME}" not in rendered
        assert "{CURRENT_SCORE}" not in rendered
        assert "TEST_FEATURE" in rendered
        assert "Missing test coverage" in rendered or "transformation" in rendered.lower()
