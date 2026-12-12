# ☕ CoffeePick — 데이터로 고르는 나만의 커피

컴포즈커피 · 메가MGC커피 · 빽다방 **세 브랜드의 공식 메뉴 데이터(가격·카페인·열량·사진)**를 자동으로 모으고,
날씨 · 스마트워치 건강 데이터 · 내 취향 · 위치를 반영해 음료를 추천하는 Streamlit 웹앱입니다.

> 대주제: 데이터와 AI로 만드는 개인 맞춤형 생활 서비스 · AI 리터러시 조별 프로젝트

---

## 1. Streamlit Cloud에 새로 배포해서 실행하기

1. 이 저장소를 본인 GitHub 계정으로 **Fork** 합니다. (오른쪽 위 `Fork` 버튼)
2. https://share.streamlit.io 에 GitHub 계정으로 로그인합니다.
3. **Create app → Deploy a public app from GitHub** 를 누릅니다.
4. 아래처럼 입력하고 **Deploy** 를 누릅니다.
   - Repository: `본인아이디/coffee-compare`
   - Branch: `main`
   - Main file path: `app.py`
5. 2~3분 뒤 앱이 열립니다. (패키지는 `requirements.txt` 로 자동 설치됩니다)

## 2. 내 컴퓨터에서 그대로 실행하기 (재현 방법)

**준비물:** Python 3.10 이상 (3.13에서 확인), 인터넷 연결

```bash
# 1) 코드 받기
git clone https://github.com/bobin061109-coder/coffee-compare.git
cd coffee-compare

# 2) (선택) 가상환경
python -m venv .venv
# Windows: .venv\Scripts\activate    /   Mac·Linux: source .venv/bin/activate

# 3) 필요한 패키지 설치
pip install -r requirements.txt

# 4) 실행
streamlit run app.py
```

실행하면 브라우저에서 `http://localhost:8501` 이 자동으로 열립니다.
메뉴·이벤트 데이터는 `data/` 폴더에 이미 들어 있어서 **별도 설정 없이 바로 동작**합니다.

### 선택 설정 (없어도 실행됨)
| 항목 | 용도 | 없으면 |
|---|---|---|
| `KAKAO_REST_API_KEY` (`.streamlit/secrets.toml`) | 카페 추천 지도에서 카카오 장소 검색 | OpenStreetMap으로 자동 대체 |
| 본인 Health Data Export 구글 시트 링크 | 건강기반 추천에 내 워치 데이터 연결 | **🎬 예시로 체험** 탭으로 시연 가능 |

## 3. 기능별 확인 방법 (조교님 체크리스트)

| 페이지 | 하는 일 | 확인 방법 |
|---|---|---|
| **app (첫 화면)** | 3D 인트로, 메뉴 검색·비교, 브랜드 이벤트 | 검색창에 `아메리카노` → 세 브랜드 가격·카페인 비교 |
| **라떼아트 게임** | 손님 3명의 주문대로 라떼아트(붓기·가르기·그리기) | `영업 시작` → 그려서 `완성! 서빙하기` → 손님 반응·팁 |
| **표면장력 게임** | 봇과 번갈아 커피를 따르고 넘치면 탈락 | 봇 수 선택 → 가위바위보 → 탭/꾹 누르기 |
| **취향 추천** | 맛 6가지 + 밸런스 게임으로 취향 학습 | 밸런스 게임 몇 판 → 'AI가 보는 내 취향' 그래프 변화 |
| **브랜드 이벤트** | 공식 사이트 이벤트·신메뉴 자동 수집 | 할인/쿠폰/콜라보/신메뉴 탭, 진행중·종료 표시 |
| **오늘밤 잠 계산기** | 마신 카페인이 잘 시간에 얼마나 남는지 (반감기 5시간) | 음료·시간 선택 → 그래프 · 수면 기록으로 개인 기준 학습 |
| **날씨 맞춤 추천** | 기온·습도·비/눈·바람·자외선·미세먼지·시간대 반영 | 지역 선택 → '오늘 날씨를 이렇게 읽었어요' 카드 + 추천 이유 |
| **카페인 상식** | O/X 플래시카드 25장 + 내 음료 카페인 계산 | O·X 선택 → 카드가 뒤집히며 정답·설명 |
| **신메뉴 타임라인** | 브랜드별 신메뉴 출시 시기 | 월별 그래프 |
| **건강기반 추천** | 워치의 수면·걸음·심박수로 카페인 상한과 음료 추천 | `🎬 예시로 체험` 탭에서 상황 선택 (시트 연결 없이 가능) |
| **둘 중 뭐 먹지** | 두 메뉴 1:1 비교 | 메뉴 두 개 선택 → 우선순위별 승자 |
| **카페 추천** | 내 주변 카페 지도(커피픽·프랜차이즈·개인 카페 색 구분) + 방문 기록 | `내 위치 찾기` 또는 장소 선택(예: 아주대학교) |

## 4. 데이터는 어떻게 모이나요?

- `event_scraper.py` 가 세 브랜드 **공식 사이트**에서 메뉴(이름·가격·카페인·열량·사진·출시일)와 이벤트를 수집해 `data/menus.csv`, `data/events.csv`, `images/` 에 저장합니다.
- GitHub Actions(`.github/workflows/refresh-events.yml`)가 **매일 자동 실행**해서 최신 데이터로 갱신합니다.
- 직접 실행해 보려면: `python event_scraper.py` (컴포즈커피는 사이트가 자동 수집을 막아 링크로 대체)

## 5. 주요 파일

| 파일 | 역할 |
|---|---|
| `app.py` | 첫 화면 (검색·비교·이벤트) |
| `pages/` | 각 기능 페이지 |
| `menudata.py` · `core.py` | 메뉴 데이터 불러오기, 카드 표시 |
| `theme.py` · `hero.py` | 공통 3D 디자인, 첫 화면 인트로 |
| `event_scraper.py` | 공식 사이트 데이터 수집기 |
| `data/` · `images/` | 수집된 메뉴·이벤트 데이터와 사진 |
| `requirements.txt` | 필요한 파이썬 패키지 |

## 6. 문제가 생기면

- `ModuleNotFoundError` → `pip install -r requirements.txt` 를 다시 실행
- 위치 버튼이 안 눌림 → 브라우저 위치 권한 허용, 또는 장소 목록에서 선택
- 날씨가 안 뜸 → 인터넷 연결 확인 (Open-Meteo 무료 API 사용, 키 필요 없음)

> 이 저장소의 `README_campus-auto-log.md`, `campus-auto-log.html` 등은 다른 소주제 실험 파일이며 CoffeePick 실행과는 관계없습니다.
