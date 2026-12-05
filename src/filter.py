from pathlib import Path
from typing import Dict, List
import yaml

DEFAULT_CONFIG_PATH = Path("config.yaml")


def load_keywords(config_path: Path = DEFAULT_CONFIG_PATH) -> List[str]:
    if not config_path.exists():
        return []

    with config_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    raw_keywords = data.get("keywords") or []
    return [str(kw).strip() for kw in raw_keywords if str(kw).strip()]


def filter_by_keywords(
    notices: List[Dict[str, str]], keywords: List[str]
) -> List[Dict[str, str]]:
    # 키워드 설정이 비어 있으면 전체 새 공지를 통과시킴
    if not keywords:
        return notices

    matched: List[Dict[str, str]] = []
    for notice in notices:
        title = notice.get("title", "")
        if any(keyword in title for keyword in keywords):
            matched.append(notice)
    return matched