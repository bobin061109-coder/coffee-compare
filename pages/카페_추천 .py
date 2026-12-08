"""
pages/📍_카페_추천.py
위치 정보 동의 → 주변 카페 조회 → 실제 체크인/체크아웃으로 개인 방문 기록 축적
→ 그 개인 기록만으로 목적별(공부/잠깐 머무름/테이크아웃) 맞춤 카페 추천

샘플/더미 데이터 없음. 모든 추천은 이 사용자가 실제로 기록한 체크인 데이터 기반입니다.
"""

from __future__ import annotations
import sqlite3
import statistics
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List

import uuid

import pandas as pd
import requests
import streamlit as st
from streamlit_geolocation import streamlit_geolocation

DB_PATH = Path(__file__).parent / "cafe_visits.db"


# ---------------------------------------------------------------------------
# 0. 저장소 (개인별 방문 기록을 실제로 쌓는 SQLite)
# ---------------------------------------------------------------------------

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            cafe_id TEXT NOT NULL,
            cafe_name TEXT NOT NULL,
            check_in TEXT NOT NULL,
            check_out TEXT,
            companions INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    return conn


def start_visit(conn, user_id: str, cafe_id: str, cafe_name: str, companions: int):
    conn.execute(
        "INSERT INTO visits (user_id, cafe_id, cafe_name, check_in, companions) VALUES (?,?,?,?,?)",
        (user_id, cafe_id, cafe_name, datetime.now().isoformat(), companions),
    )
    conn.commit()


def end_open_visit(conn, user_id: str):
    conn.execute(
        """UPDATE visits SET check_out = ?
           WHERE user_id = ? AND check_out IS NULL
           ORDER BY id DESC LIMIT 1""",
        (datetime.now().isoformat(), user_id),
    )
    conn.commit()


def get_open_visit(conn, user_id: str):
    row = conn.execute(
        "SELECT id, cafe_name, check_in FROM visits WHERE user_id=? AND check_out IS NULL ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    return row


def get_user_visits(conn, user_id: str) -> pd.DataFrame:
    df = pd.read_sql_query(
        "SELECT cafe_id, cafe_name, check_in, check_out, companions FROM visits WHERE user_id=? AND check_out IS NOT NULL",
        conn, params=(user_id,),
    )
    if not df.empty:
        df["check_in"] = pd.to_datetime(df["check_in"])
        df["check_out"] = pd.to_datetime(df["check_out"])
        df["duration_min"] = (df["check_out"] - df["check_in"]).dt.total_seconds() / 60
    return df


conn = init_db()


# ---------------------------------------------------------------------------
# 1. 사용자 식별 (로그인 체계가 없는 데모이므로 ID를 직접 입력받아 구분)
# ---------------------------------------------------------------------------

st.set_page_config(page_title="위치 기반 카페 추천", page_icon="📍", layout="wide")
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402
theme.page("📍", "내 주변 카페 추천", "지금 위치 주변 카페를 지도에 띄우고, 내 방문 기록으로 목적별 카페를 골라줘요", scene="beans")

# 로그인 없이도 기기(브라우저) 단위로 구분되도록 자동으로 익명 ID를 부여해 저장한다.
# 사용자에게 ID 입력을 요구하지 않고, URL 쿽�니에 자동으로 심어놓아 세션 간 유지된다.
if "user_id" not in st.query_params:
    st.query_params["user_id"] = str(uuid.uuid4())[:8]

user_id = st.query_params["user_id"]
if st.sidebar.button("내 기록 초기화(새 사용자로 전환)"):
    st.query_params.clear()
    st.rerun()


# ---------------------------------------------------------------------------
# 2. 위치 정보 동의 & 좌표 수집
# ---------------------------------------------------------------------------

PLACES = {
    "아주대학교": (37.2830, 127.0435), "수원역": (37.2664, 126.9999), "광교중앙역": (37.2885, 127.0516),
    "강남역": (37.4979, 127.0276), "홍대입구역": (37.5572, 126.9245), "신촌역": (37.5552, 126.9369),
    "서울역": (37.5547, 126.9707), "잠실역": (37.5133, 127.1001), "건대입구역": (37.5404, 127.0692),
    "인천 부평역": (37.4895, 126.7245), "대전역": (36.3324, 127.4345), "부산 서면역": (35.1578, 129.0600),
}

st.markdown("""
<style>
.loc-card{border-radius:24px;padding:22px 24px;margin:6px 0 4px;color:#fff8ef;
  background:linear-gradient(135deg,#e2762f,#c8552a 60%,#a14314);box-shadow:0 18px 40px -18px #a14314;position:relative;overflow:hidden}
.loc-card b{font-size:22px;display:block}.loc-card span{opacity:.9;font-size:14px}
.loc-card::after{content:"📍";position:absolute;right:18px;top:50%;transform:translateY(-50%);font-size:58px;animation:pin 1.4s ease-in-out infinite}
@keyframes pin{50%{transform:translateY(-62%)}}
iframe[title*="geolocation"]{transform:scale(2.4);transform-origin:left top;margin-bottom:70px;
  border-radius:12px;filter:drop-shadow(0 6px 12px #a1431466)}
</style>""", unsafe_allow_html=True)


def _set_place(la, lo, name):
    st.query_params["lat"] = f"{la:.5f}"
    st.query_params["lon"] = f"{lo:.5f}"
    st.query_params["place"] = name
    st.rerun()


if "lat" not in st.query_params or "lon" not in st.query_params:
    st.markdown("<div class='loc-card'><b>① 아래 위치 아이콘을 눌러 내 위치 찾기</b>"
                "<span>브라우저가 위치 권한을 물어보면 ‘허용’을 눌러주세요</span></div>", unsafe_allow_html=True)
    location = streamlit_geolocation()
    if location and location.get("latitude") is not None:
        _set_place(location["latitude"], location["longitude"], "내 현재 위치")

    st.markdown("##### ② 또는 가까운 장소 고르기")
    pick = st.selectbox("장소", ["선택하세요"] + list(PLACES), label_visibility="collapsed")
    if pick != "선택하세요":
        _set_place(*PLACES[pick], pick)
    st.caption("권한 창이 안 뜨면: 주소창 왼쪽 자물쇠 아이콘 → 위치 권한을 ‘허용’으로 바꾸고 새로고침하세요.")
    st.stop()

lat, lon = float(st.query_params["lat"]), float(st.query_params["lon"])
place_name = st.query_params.get("place", "내 현재 위치")
top_a, top_b = st.columns([3, 1])
top_a.markdown(f"#### 📍 {place_name} 주변")
if top_b.button("🔄 위치 다시 설정", use_container_width=True):
    for k in ("lat", "lon", "place"):
        if k in st.query_params:
            del st.query_params[k]
    st.rerun()


# ---------------------------------------------------------------------------
# 3. 주변 카페 조회
#    - 카카오 REST API 키가 Secrets에 설정되어 있으면 카카오 로컬 API(국내 서버, 가장 안정적)를 사용
#    - 없으면 키 불필요 OpenStreetMap(Overpass → Nominatim 순으로 폴백)으로 자동 대체
# ---------------------------------------------------------------------------

@st.cache_data(ttl=600, show_spinner="주변 카페를 찾는 중...")
def fetch_nearby_cafes(lat: float, lon: float, radius_m: int = 2000) -> pd.DataFrame:
    kakao_key = st.secrets.get("KAKAO_REST_API_KEY") if hasattr(st, "secrets") else None
    if kakao_key:
        try:
            all_docs = []
            for page in (1, 2, 3):  # 페이지당 15개씩, 최대 45개까지 모아서 필터링 후에도 실제 카페가 남도록
                resp = requests.get(
                    "https://dapi.kakao.com/v2/local/search/category.json",
                    headers={"Authorization": f"KakaoAK {kakao_key}"},
                    params={
                        "category_group_code": "CE7", "x": lon, "y": lat,
                        "radius": radius_m, "size": 15, "page": page, "sort": "distance",
                    },
                    timeout=6,
                )
                resp.raise_for_status()
                data = resp.json()
                all_docs.extend(data.get("documents", []))
                if data.get("meta", {}).get("is_end", True):
                    break

            # CE7(카페) 카테고리엔 보드게임카페, 설빙/빙수 전문점 등도 섮여있어서,
            # 응생적인 키워드만 제외하고 실제 커피 카페들을 남긴다.
            # 1순위: 카카오가 직접 '커피전문점'으로 분류해놓은 곳만 골라낸다 (메가커피/컴포즈/빵다방 등은 보통 여기에 속함)
            coffee_only = [d for d in all_docs if "커피전문점" in d.get("category_name", "")]

            # 2순위: 커피전문점으로 잡히는 게 없으면, 연관 없는 업종만 확실히 제외하고 남긴다
            EXCLUDE_KEYWORDS = ["보드게임", "설빙", "빙수", "디저트카페", "차전문점", "빙글즈", "PC방", "만화카페", "보드카페"]
            coffee_excluded = [
                d for d in all_docs
                if not any(kw in d.get("category_name", "") + d.get("place_name", "") for kw in EXCLUDE_KEYWORDS)
            ]

            # 우선순위: 커피전문점 목록 → 제외필터 목록 → 전체(최후 안전장치)
            final_docs = coffee_only or coffee_excluded or all_docs
            # 가까운 45곳 안에 못 들어도 우리 앱의 3브랜드는 꼭 지도에 나오도록 브랜드 이름으로 한 번 더 찾기
            for brand_q in ("빽다방", "메가MGC커피", "컴포즈커피"):
                try:
                    kr = requests.get(
                        "https://dapi.kakao.com/v2/local/search/keyword.json",
                        headers={"Authorization": f"KakaoAK {kakao_key}"},
                        params={"query": brand_q, "x": lon, "y": lat, "radius": radius_m, "size": 5, "sort": "distance"},
                        timeout=6,
                    )
                    kr.raise_for_status()
                    final_docs = list(final_docs) + [d for d in kr.json().get("documents", []) if "카페" in d.get("category_name", "")]
                except Exception:
                    pass
            if final_docs:
                seen_ids = set()
                rows = []
                for d in final_docs:
                    if d["id"] in seen_ids:
                        continue
                    seen_ids.add(d["id"])
                    rows.append({
                        "cafe_id": d["id"],
                        "name": d["place_name"],
                        "lat": float(d["y"]), "lon": float(d["x"]),
                        "takeaway": "unknown", "internet_access": "unknown", "outdoor_seating": "no",
                    })
                return pd.DataFrame(rows)
        except Exception as e:
            st.caption(f"카카오 API 조회 실패, OpenStreetMap으로 대체 시도: {e}")

    query = f"""
    [out:json][timeout:15];
    nwr["amenity"="cafe"](around:{radius_m},{lat},{lon});
    out center 300;
    """
    headers = {
        "User-Agent": "cafe-compare-app/1.0 (Streamlit; contact: example@example.com)",
        "Content-Type": "text/plain",
        "Accept": "application/json",
    }
    mirrors = [
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    ]
    last_err = None
    elements = []
    for url in mirrors:
        try:
            resp = requests.post(url, data=query.encode("utf-8"), headers=headers, timeout=6)
            resp.raise_for_status()
            elements = resp.json().get("elements", [])
            last_err = None
            break
        except Exception as e:
            last_err = e
            elements = []
            continue

    # Overpass 미러가 모두 실패하면 키 없이 쓸 수 있는 Nominatim(OSM 검색 API)으로 폴백
    if last_err is not None:
        try:
            nom_params = {
                "q": "cafe",
                "format": "json",
                "limit": 30,
                "viewbox": f"{lon-0.015},{lat+0.015},{lon+0.015},{lat-0.015}",
                "bounded": 1,
            }
            resp = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params=nom_params, headers=headers, timeout=6,
            )
            resp.raise_for_status()
            found = resp.json()
            elements = [
                {
                    "id": item["place_id"],
                    "lat": float(item["lat"]),
                    "lon": float(item["lon"]),
                    "tags": {"name": item.get("display_name", "카페 정하기").split(",")[0]},
                }
                for item in found
            ]
            last_err = None if elements else last_err
        except Exception as e2:
            last_err = e2 if not elements else None

    if last_err is not None and not elements:
        st.warning(
            f"주변 카페 조회 실패 (배포 환경에서 외부 지도 서버 접속이 막혀 있을 수 있음): {last_err}"
        )
        return pd.DataFrame()

    rows = []
    for el in elements:
        tags = el.get("tags", {})
        if "lat" not in el and "center" in el:   # 건물(way)로 그려진 카페는 가운데 좌표 사용
            el = {**el, **el["center"]}
        if "lat" not in el:
            continue
        name = tags.get("name:ko") or tags.get("name") or tags.get("brand") or "이름 없는 카페"
        rows.append({
            "cafe_id": str(el["id"]),
            "name": name,
            "lat": el["lat"], "lon": el["lon"],
            "takeaway": tags.get("takeaway", "unknown"),
            "internet_access": tags.get("internet_access", "unknown"),
            "outdoor_seating": tags.get("outdoor_seating", "no"),
            "brand_tag": (tags.get("brand") or "") + " " + (tags.get("name:en") or ""),
        })
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["_d"] = (df["lat"] - lat) ** 2 + ((df["lon"] - lon) * 0.8) ** 2
    df = df.sort_values("_d")
    ours = df[(df["name"] + df["brand_tag"]).str.contains("빽다방|Paik|메가|Mega|컴포즈|Compose", case=False, regex=True)]
    df = pd.concat([df.head(60), ours.head(15)]).drop_duplicates("cafe_id")
    return df.drop(columns=["_d", "brand_tag"])


nearby_df = fetch_nearby_cafes(lat, lon)
_has_kakao_key = bool(st.secrets.get("KAKAO_REST_API_KEY")) if hasattr(st, "secrets") else False
if not _has_kakao_key:
    st.caption("💡 더 안정적인 조회를 원하면 Streamlit Secrets에 KAKAO_REST_API_KEY를 추가하세요.")


if nearby_df.empty:
    st.warning("반경 내 카페 정보를 찾지 못했습니다.")
    st.stop()

COFFEEPICK = ["빽다방", "컴포즈", "메가", "paik", "compose", "megacoffee", "mega mgc", "megamgc"]   # 우리 앱(CoffeePick)이 비교하는 3브랜드
FRANCHISE = ["starbucks", "twosome", "ediya", "hollys", "theventi", "mammoth", "스타벅스", "투썸", "이디야", "할리스", "파스쿠찌",
             "폴바셋", "커피빈", "엔제리너스", "탐앤탐스", "블루보틀", "공차", "드롭탑", "커피베이", "달콤", "카페베네", "빈브라더스",
             "테라로사", "던킨", "파리바게뜨", "더벤티", "매머드", "하삼동", "텐퍼센트", "감성커피", "커피에반하다", "우지커피",
             "카페봄봄", "그라찌에", "요거프레소", "커피온리", "만랩", "바나프레소", "빈스빈스", "읍천리", "투썸플레이스",
             "할리스커피", "셀렉토", "커피나무", "토프레소", "블루샥", "와플대학", "설빙", "배스킨", "공차", "팀홀튼", "tim hortons"]
KIND_STYLE = {  # 종류: (색 RGB, 범례 아이콘)
    "커피픽 커피": ([235, 120, 40], "☕"),
    "프랜차이즈": ([70, 110, 200], "🔵"),
    "개인 카페": ([40, 160, 90], "🟢"),
}


def cafe_kind(name):
    n = str(name).replace(" ", "").lower()
    if any(k.replace(" ", "") in n for k in COFFEEPICK):
        return "커피픽 커피"
    if any(k.replace(" ", "") in n for k in FRANCHISE):
        return "프랜차이즈"
    return "개인 카페"


nearby_df["kind"] = nearby_df["name"].map(cafe_kind)
nearby_df["color"] = nearby_df["kind"].map(lambda k: KIND_STYLE[k][0])
kinds = st.pills("보고 싶은 카페 종류", list(KIND_STYLE), selection_mode="multi", default=list(KIND_STYLE),
                 format_func=lambda k: f"{KIND_STYLE[k][1]} {k} {int((nearby_df['kind'] == k).sum())}곳")
show_df = nearby_df[nearby_df["kind"].isin(kinds or list(KIND_STYLE))]

try:
    import pydeck as pdk

    map_df = show_df.copy()
    me_df = pd.DataFrame([{"lat": lat, "lon": lon, "name": "나"}])
    marker_layer = pdk.Layer(
        "ScatterplotLayer", data=map_df, get_position="[lon, lat]",
        get_fill_color="color", get_line_color="[255,255,255,255]",
        line_width_min_pixels=2, get_radius=35, radius_min_pixels=7, radius_max_pixels=13,
        stroked=True, pickable=True,
    )
    # character_set="auto" 가 있어야 한글 이름이 지도에 바로 보여요 (없으면 눌러야만 보였음)
    label_layer = pdk.Layer(
        "TextLayer", data=map_df, get_position="[lon, lat]", get_text="name",
        character_set="auto", get_size=13, get_color="color",
        get_alignment_baseline="'top'", get_pixel_offset=[0, 12],
        font_family="'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif", font_weight=700,
        background=True, get_background_color="[255,255,255,235]", background_padding=[4, 2, 4, 2],
    )
    me_layer = pdk.Layer(
        "ScatterplotLayer", data=me_df, get_position="[lon, lat]", get_fill_color="[20, 20, 20, 255]",
        get_line_color="[255, 213, 154, 255]", line_width_min_pixels=4, stroked=True,
        get_radius=30, radius_min_pixels=9, radius_max_pixels=15,
    )
    st.pydeck_chart(pdk.Deck(
        layers=[marker_layer, me_layer, label_layer],
        initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=15, pitch=40),
        map_provider="carto", map_style="light",
        tooltip={"text": "{name}\n{kind}"},
    ))
    st.caption("⚫ 내 위치 · " + " · ".join(f"{v[1]} {k}" for k, v in KIND_STYLE.items()) + " (커피픽 커피 = 빽다방·컴포즈·메가)"
               + " · 지도를 두 손가락으로 돌리면 3D로 기울어져요")
except Exception:
    st.map(show_df.rename(columns={"lat": "latitude", "lon": "longitude"}), color="color")

# ---------------------------------------------------------------------------
# 4. 실제 체크인 / 체크아웃 (개인 방문 기록을 진짜로 쌓는 부분)
# ---------------------------------------------------------------------------

PICK_BRANDS = ["빽다방", "컴포즈커피", "메가MGC커피"]   # 커피픽 3브랜드만 기록


def to_brand(name):
    n = str(name).replace(" ", "").lower()
    if "빽다방" in n or "paik" in n:
        return "빽다방"
    if "컴포즈" in n or "compose" in n:
        return "컴포즈커피"
    if "메가" in n or "mega" in n:
        return "메가MGC커피"
    return None


st.subheader("2. 체크인 / 체크아웃")
open_visit = get_open_visit(conn, user_id)

if open_visit:
    _, open_cafe_name, open_check_in = open_visit
    st.info(f"'{open_cafe_name}'에 {open_check_in[:16].replace('T',' ')}부터 체류 중입니다.")
    if st.button("✅ 체크아웃 (지금 나감)"):
        end_open_visit(conn, user_id)
        st.rerun()
else:
    cafe_choice = st.selectbox("지금 있는(또는 방문할) 카페를 선택하세요", ["카페 정하기"] + PICK_BRANDS)
    if st.button("🚪 체크인 (지금 들어감)"):
        if cafe_choice == "카페 정하기":
            st.warning("카페를 먼저 정해주세요.")
        else:
            start_visit(conn, user_id, cafe_choice, cafe_choice, 0)
            st.rerun()

st.caption("실제 매장에 도착/퇴장할 때 버튼을 눌러 기록하면, 이 기록이 쌓여서 아래 분석·추천에 사용됩니다.")


# ---------------------------------------------------------------------------
# 5. 내 방문 이력 (DB에서 이 user_id 것만 조회 — 샘플 데이터 없음)
# ---------------------------------------------------------------------------

st.subheader("3. 내 방문 이력")
my_visits = get_user_visits(conn, user_id)

if my_visits.empty:
    st.info("아직 완료된 방문 기록이 없습니다. 위에서 체크인 → 체크아웃을 해보세요.")
    st.stop()

my_visits["cafe_name"] = my_visits["cafe_name"].map(to_brand)
my_visits = my_visits[my_visits["cafe_name"].notna()]
if my_visits.empty:
    st.info("아직 커피픽 카페(빽다방·컴포즈·메가) 방문 기록이 없습니다.")
    st.stop()
history_view = my_visits.copy()
history_view["방문일시"] = history_view["check_in"].dt.strftime("%m/%d %H:%M")
history_view["체류시간"] = history_view["duration_min"].round(0).astype(int).astype(str) + "분"
st.dataframe(
    history_view[["cafe_name", "방문일시", "체류시간"]]
    .rename(columns={"cafe_name": "카페"}),
    use_container_width=True,
)


# ---------------------------------------------------------------------------
# 6. 목적별 맞춤 추천 (오직 이 사용자의 실제 기록 기반)
# ---------------------------------------------------------------------------

class Purpose(str, Enum):
    WORK = "work"       # 오래 머물러 공부/작업
    BRIEF = "brief"      # 한두시간 정도 잠시 휴식
    TAKEOUT = "takeout"  # 아주 잠깐 머물러 테이크아웃

PURPOSE_LABEL = {
    Purpose.WORK: "💻 공부/작업하기 좋은 카페",
    Purpose.BRIEF: "🪑 잠시 휴식하기 좋은 카페",
    Purpose.TAKEOUT: "☕ 테이크아웃하기 좋은 카페",
}

# 체류시간(분) 기준으로 목적을 나누는 기준값 — 카페별 평균 체류시간에 따라 단 하나의 목적에만 매칭된다.
TAKEOUT_MAX_MIN = 20   # 아주 잠깐(20분 이하) 머무르는 가게 → 테이크아웃
BRIEF_MAX_MIN = 120    # 20분~2시간은 잠시 휴식
# 2시간(120분) 이상 머무르면 공부/작업용으로 판단


def cafe_personal_profile(cafe_name: str) -> Dict:
    visits = my_visits[my_visits["cafe_name"] == cafe_name]
    if visits.empty:
        return {"visit_count": 0, "avg_duration": 0.0}
    return {"visit_count": len(visits), "avg_duration": visits["duration_min"].mean()}


def classify_purpose(avg_dur: float) -> Purpose:
    """카페별 평균 체류시간으로 단 하나의 목적을 결정한다.
    오래 머물면 공부, 아주 잠깐 머물면 테이크아웃, 그 사이는 잠시 휴식."""
    if avg_dur < TAKEOUT_MAX_MIN:
        return Purpose.TAKEOUT
    if avg_dur < BRIEF_MAX_MIN:
        return Purpose.BRIEF
    return Purpose.WORK


st.subheader("4. 목적별 맞춤 추천 (내 실제 방문 기록 기반)")
st.caption(
    f"기준: 평균 체류 {TAKEOUT_MAX_MIN}분 미만 → 테이크아웃 / "
    f"{TAKEOUT_MAX_MIN}~{BRIEF_MAX_MIN}분 → 잠시 휴식 / "
    f"{BRIEF_MAX_MIN}분 이상 → 공부·작업"
)

grouped: Dict[Purpose, List] = {p: [] for p in Purpose}
for brand in PICK_BRANDS:
    profile = cafe_personal_profile(brand)
    if profile["visit_count"] == 0:
        continue  # 실제 방문한 적 없는 카페는 추천하지 않음
    grouped[classify_purpose(profile["avg_duration"])].append(({"name": brand}, profile))

for p in grouped:
    grouped[p].sort(key=lambda x: -x[1]["visit_count"])

cols = st.columns(3)
for col, purpose in zip(cols, Purpose):
    with col:
        st.markdown(f"**{PURPOSE_LABEL[purpose]}**")
        ranked = grouped[purpose]
        if not ranked:
            st.caption("아직 이 유형에 맞는 방문 기록이 없어요.")
            continue
        top_row, top_profile = ranked[0]
        st.success(top_row["name"])
        st.caption(f"내 평균 체류 {top_profile['avg_duration']:.0f}분 · 방문 {top_profile['visit_count']}회")
