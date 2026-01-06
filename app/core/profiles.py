import json
from pathlib import Path

def load_profile(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Profile not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)

def save_profile(path: str, profile: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)