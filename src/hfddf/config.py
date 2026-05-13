from pathlib import Path

import yaml

from .exceptions import HFDDFError


def load_yaml(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise HFDDFError(f"Config file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
