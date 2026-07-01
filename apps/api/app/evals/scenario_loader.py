from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.schemas.eval import EvalScenario

SCENARIO_DIR = Path(__file__).with_name("scenarios")


def load_eval_scenarios(scenario_dir: Path | None = None) -> list[EvalScenario]:
    target_dir = scenario_dir or SCENARIO_DIR
    scenarios: list[EvalScenario] = []
    seen_ids: set[str] = set()
    for path in sorted(target_dir.glob("*.yaml")):
        raw_items = _load_yaml_list(path)
        for index, item in enumerate(raw_items):
            try:
                scenario = EvalScenario(**item)
            except ValidationError as exc:
                message = f"Invalid scenario in {path.name} at index {index}: {exc}"
                raise ValueError(message) from exc
            if scenario.id in seen_ids:
                raise ValueError(f"Duplicate scenario id: {scenario.id}")
            seen_ids.add(scenario.id)
            scenarios.append(scenario)
    return scenarios


def _load_yaml_list(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or []
    if not isinstance(data, list):
        raise ValueError(f"Scenario file must contain a list: {path}")
    return data
