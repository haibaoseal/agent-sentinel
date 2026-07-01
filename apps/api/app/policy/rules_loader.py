from pathlib import Path
from typing import Any

import yaml

DEFAULT_POLICY_PATH = Path(__file__).with_name("default_policy.yaml")


def load_policy(path: Path | None = None) -> dict[str, Any]:
    target = path or DEFAULT_POLICY_PATH
    with target.open("r", encoding="utf-8") as file:
        policy = yaml.safe_load(file) or {}
    return policy


def read_policy_text(path: Path | None = None) -> str:
    target = path or DEFAULT_POLICY_PATH
    return target.read_text(encoding="utf-8")
