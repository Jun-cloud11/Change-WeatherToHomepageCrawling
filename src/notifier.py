import os
import time
from typing import Dict, List
import requests
from dotenv import load_dotenv

load_dotenv()


def build_discord_embed(notice: Dict[str, str]) -> Dict:
    return {
        "title": notice.get("title", "제목 없음"),
        "url": notice.get("url", ""),
        "color": 0x1E88E5,
        "fields": [
            {"name": "게시글 번호", "value": str(notice.get("no", "-")), "inline": True},
            {"name": "작성자", "value": str(notice.get("author", "-")), "inline": True},
            {"name": "등록일", "value": str(notice.get("date", "-")), "inline": True},
        ],
        "footer": {"text": "국립한밭대학교 공지사항 알리미"},
    }


def send_discord_notifications(
    notices: List[Dict[str, str]],
    webhook_url: str | None = None,
    timeout: int = 10,
) -> int:
    if not notices:
        return 0

    target_url = webhook_url or os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if not target_url:
        raise ValueError(
            "DISCORD_WEBHOOK_URL이 설정되지 않았습니다. .env 또는 환경변수를 확인하세요."
        )

    sent_count = 0
    # 디스코드 웹훅은 한 번에 최대 10개의 embeds까지 전송 가능
    chunk_size = 10
    for idx in range(0, len(notices), chunk_size):
        chunk = notices[idx : idx + chunk_size]
        payload = {
            "username": "한밭대 공지 알리미",
            "content": f"새 맞춤 공지사항 **{len(chunk)}건**이 등록되었습니다.",
            "embeds": [build_discord_embed(item) for item in chunk],
        }
        response = requests.post(target_url, json=payload, timeout=timeout)
        response.raise_for_status()
        sent_count += len(chunk)

        if idx + chunk_size < len(notices):
            time.sleep(1)

    return sent_count

def build_discord_embed(notice: Dict[str, str]) -> Dict:
    return {
        "title": notice.get("title", "제목 없음"),
        "url": notice.get("url", ""),
        "color": 0x1E88E5,
        "fields": [
            {"name": "게시판", "value": str(notice.get("board", "공지사항")), "inline": True},
            {"name": "게시글 번호", "value": str(notice.get("no", "-")), "inline": True},
            {"name": "작성자", "value": str(notice.get("author", "-")), "inline": True},
            {"name": "등록일", "value": str(notice.get("date", "-")), "inline": True},
        ],
        "footer": {"text": "국립한밭대학교 공지사항 알리미"},
    }