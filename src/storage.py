import json
from pathlib import Path
from typing import Dict, List, Set

DEFAULT_STATE_PATH = Path("data/seen_notices.json")


def load_seen_ids(state_path: Path = DEFAULT_STATE_PATH) -> Set[str]:
    if not state_path.exists():
        return set()

    with state_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return {str(item) for item in data}
    return set()


def save_seen_ids(seen_ids: Set[str], state_path: Path = DEFAULT_STATE_PATH) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    sorted_ids = sorted(seen_ids)

    with state_path.open("w", encoding="utf-8") as file:
        json.dump(sorted_ids, file, ensure_ascii=False, indent=2)


def filter_unseen_notices(
    notices: List[Dict[str, str]], seen_ids: Set[str]
) -> List[Dict[str, str]]:
    return [notice for notice in notices if str(notice["id"]) not in seen_ids]