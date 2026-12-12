from pathlib import Path
from typing import Dict, List
import yaml

from src.crawler import DEFAULT_BOARD_URL, fetch_notices
from src.filter import filter_by_keywords, load_keywords
from src.notifier import send_discord_notifications
from src.storage import filter_unseen_notices, load_seen_ids, save_seen_ids

DEFAULT_CONFIG_PATH = Path("config.yaml")


def load_boards(config_path: Path = DEFAULT_CONFIG_PATH) -> List[Dict[str, str]]:
    if not config_path.exists():
        return [{"name": "일반공지", "url": DEFAULT_BOARD_URL}]

    with config_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    boards = data.get("boards") or []
    valid_boards: List[Dict[str, str]] = []
    for board in boards:
        if isinstance(board, dict) and board.get("url"):
            valid_boards.append(
                {
                    "name": str(board.get("name") or "공지사항").strip(),
                    "url": str(board["url"]).strip(),
                }
            )

    return valid_boards or [{"name": "일반공지", "url": DEFAULT_BOARD_URL}]


def run() -> None:
    seen_ids = load_seen_ids()
    boards = load_boards()

    all_notices: List[Dict[str, str]] = []
    for board in boards:
        board_notices = fetch_notices(url=board["url"], board_name=board["name"])
        print(f" - [{board['name']}] 수집된 일반 공지: {len(board_notices)}건")
        all_notices.extend(board_notices)

    print(f"[1] 전체 수집된 일반 공지: {len(all_notices)}건")

    fresh_notices = filter_unseen_notices(all_notices, seen_ids)
    print(f"[2] 신규 공지(중복 제외): {len(fresh_notices)}건")

    if not fresh_notices:
        print("새로운 공지사항이 없습니다. 종료합니다.")
        return

    keywords = load_keywords()
    matched_notices = filter_by_keywords(fresh_notices, keywords)
    print(f"[3] 키워드({keywords}) 매칭 공지: {len(matched_notices)}건")

    if matched_notices:
        sent = send_discord_notifications(matched_notices)
        print(f"[4] 디스코드 알림 전송 완료: {sent}건")
    else:
        print("[4] 키워드에 일치하는 공지가 없어 알림을 건너뜁니다.")

    updated_seen_ids = seen_ids | {str(item["id"]) for item in fresh_notices}
    save_seen_ids(updated_seen_ids)
    print(f"[5] 확인 완료 공지 ID 저장 완료 (누적 {len(updated_seen_ids)}건)")


if __name__ == "__main__":
    run()