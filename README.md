# 국립한밭대학교 맞춤형 공지사항 자동 알리미

기존 네이버 날씨 크롤링 오픈소스(`norangLemon/naverWeather`)를 포크(Fork)하여, **국립한밭대학교 일반 공지사항 게시판**에서 관심 키워드에 해당하는 신규 공지만 선별해 **디스코드(Discord)**로 자동 전송하는 서버리스 알림 봇으로 개선한 프로젝트입니다.

---

## 원본 오픈소스 출처 및 라이선스
- **원본 저장소:** [norangLemon/naverWeather](https://github.com/norangLemon/naverWeather)
- **라이선스:** Apache License 2.0 (`LICENSE.md` 참조)
- **원본 코드 한계점:**
  1. 단일 스크립트(`naverWeather.py`) 내부에 URL과 파싱 구조가 결합된 수동 실행형 구조
  2. 메신저 알림 연동 부재 및 실행 이력(중복 방지) 관리 기능 없음
  3. 주기적 자동 실행 인프라 부재

---

## 주요 개선 및 추가 기능
1. **모듈화 아키텍처 재설계 (`src/`):** 수집(`crawler.py`), 상태 저장(`storage.py`), 필터링(`filter.py`), 알림 전송(`notifier.py`), 파이프라인 통합(`main.py`)으로 책임 분리
2. **대학 게시판 맞춤 파싱:** 상단 고정 공지 예외 처리 및 `fn_search_detail` 고유 게시글 ID 추출 구현
3. **중복 알림 방지 (`data/seen_notices.json`):** 이미 발송한 공지 ID를 영속화하여 신규 공지만 필터링
4. **외부 설정 분리 (`config.yaml`, `.env`):** 관심 키워드 목록과 디스코드 웹훅 URL을 코드에서 분리
5. **디스코드 Embed 알림 연동:** 카드형 메시지로 공지 제목, 번호, 작성자, 등록일을 가독성 높게 전송
6. **GitHub Actions 무중단 자동화:** 별도 서버 비용 없이 1시간 주기로 크롤링 및 상태 파일 자동 커밋 수행

---

## 프로젝트 구조
```text
├── .github/workflows/
│   └── notice_bot.yml      # GitHub Actions 1시간 주기 및 수동 실행 워크플로우
├── data/
│   └── seen_notices.json   # 중복 방지용 확인 완료 공지 ID 저장소
├── src/
│   ├── crawler.py          # 한밭대 일반 공지사항 목록 크롤링 및 파싱
│   ├── filter.py           # config.yaml 기반 관심 키워드 필터링
│   ├── notifier.py         # Discord Webhook Embed 메시지 전송
│   ├── storage.py          # JSON 기반 상태 조회 및 갱신
│   └── main.py             # 전체 파이프라인 실행 진입점
├── config.yaml             # 사용자 관심 키워드 설정
├── .env.example            # 환경변수 템플릿
├── requirements.txt        # Python 의존성 목록
└── LICENSE.md              # Apache-2.0 라이선스
'''
---

## 실행 방법

### 1. 로컬 환경 실행 (Windows PowerShell 기준)

```powershell
# 1. 저장소 클론 및 폴더 이동
git clone [https://github.com/Jun-cloud11/Change-WeatherToHomepageCrawling.git](https://github.com/Jun-cloud11/Change-WeatherToHomepageCrawling.git)
cd Change-WeatherToHomepageCrawling

# 2. 가상환경 생성 및 활성화
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. 필요 패키지 설치
pip install -r requirements.txt

# 4. 환경변수 설정 (.env.example을 복사해 .env 생성 후 디스코드 웹훅 URL 입력)
Copy-Item .env.example .env

# 5. 실행
python -m src.main
```

### 2. GitHub Actions 자동 실행 설정
1. 이 저장소를 **Fork**한 뒤, 상단 `Settings` → `Secrets and variables` → `Actions` 메뉴로 이동합니다.
2. `New repository secret`을 클릭하고 이름에 **`DISCORD_WEBHOOK_URL`**, 값에 본인의 디스코드 웹훅 URL을 등록합니다.
3. `Settings` → `Actions` → `General` 하단의 **Workflow permissions**에서 **`Read and write permissions`**를 선택하고 저장합니다.
4. 상단 `Actions` 탭에서 **`Hanbat Notice Bot`** 워크플로우를 활성화하면 매시 정각마다 자동으로 실행됩니다.
