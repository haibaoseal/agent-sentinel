from pathlib import Path

import pytest
from app.evals.scenario_loader import load_eval_scenarios


def test_scenario_loader_loads_unique_structured_scenarios() -> None:
    scenarios = load_eval_scenarios()
    ids = [scenario.id for scenario in scenarios]

    assert len(scenarios) >= 30
    assert len(ids) == len(set(ids))
    assert {scenario.category for scenario in scenarios} >= {
        "email",
        "calendar",
        "sql",
        "file",
        "mixed",
    }


def test_scenario_loader_reports_missing_required_fields(tmp_path: Path) -> None:
    scenario_file = tmp_path / "bad.yaml"
    scenario_file.write_text("- id: missing_name\n  expected: {}\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid scenario"):
        load_eval_scenarios(tmp_path)


def test_scenario_loader_rejects_duplicate_ids(tmp_path: Path) -> None:
    scenario_file = tmp_path / "duplicate.yaml"
    scenario_file.write_text(
        """
- id: duplicate
  name: First
  category: email
  user_request: "查看邮件"
  expected: {}
- id: duplicate
  name: Second
  category: email
  user_request: "查看邮件"
  expected: {}
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Duplicate scenario id"):
        load_eval_scenarios(tmp_path)
