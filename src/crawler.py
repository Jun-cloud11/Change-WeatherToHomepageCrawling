import re
from typing import Dict, List
import requests
from bs4 import BeautifulSoup

LIST_URL = "https://www.hanbat.ac.kr/bbs/BBSMSTR_000000000050/list.do?mno=sub07_01"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}


def extract_post_id(onclick_text: str | None) -> str | None:
    if not onclick_text:
        return None
    match = re.search(r"fn_search_detail\('([^']+)'\)", onclick_text)
    return match.group(1) if match else None


def fetch_notices(url: str = LIST_URL, timeout: int = 10) -> List[Dict[str, str]]:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")
    rows = soup.select("table tbody tr")
    notices: List[Dict[str, str]] = []

    for row in rows:
        cols = [col.get_text(" ", strip=True) for col in row.find_all("td")]
        if len(cols) < 5:
            continue

        post_no = cols[0]
        # 상단 고정 공지(아이콘/공지 등)를 제외하고 숫자 번호가 있는 일반 글만 수집
        if not post_no.isdigit():
            continue

        link_tag = row.select_one("td.subject a") or row.find("a")
        if not link_tag:
            continue

        title = link_tag.get_text(" ", strip=True)
        post_id = extract_post_id(link_tag.get("onclick"))
        author = cols[2]
        reg_date = cols[4]

        notices.append(
            {
                "id": post_id or post_no,
                "no": post_no,
                "title": title,
                "author": author,
                "date": reg_date,
                "url": url,
            }
        )

    return notices


if __name__ == "__main__":
    items = fetch_notices()
    print(f"수집된 일반 공지 수: {len(items)}")
    for item in items[:5]:
        print(item)