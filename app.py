import csv
import math
import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlparse
import unicodedata
from html import escape
from pathlib import Path

import streamlit as st
from core import BRANDS, load_data, search
import recommendation as rec


st.set_page_config(
    page_title="CoffeePick · 커피 메뉴 비교 & 추천",
    page_icon="☕",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent
IMG_DIR = BASE_DIR / "images"

MIME = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}

NA = "확인 자료 없음"

BRAND_COLORS = {
    "컴포즈커피": "#C8961E",
    "메가MGC커피": "#A14314",
    "빽다방": "#5B7FB5",
}


# ===== 브랜드 이벤트 =====
EVENTS_CSV = BASE_DIR / "data" / "events.csv"
OFFICIAL_PAGES = {
    "컴포즈커피": "https://composecoffee.com/event",
    "메가MGC커피": "https://www.mega-mgccoffee.com/bbs/?bbs_category=3",
    "빽다방": "https://paikdabang.com/news/?cate=event",
}
KST = timezone(timedelta(hours=9))
STALE_DAYS = 2  # 이 기간 넘게 새로 확인이 안 되면 경고

# 칸(탭)별 키워드. 제목에 하나라도 들어 있으면 그 칸에 표시합니다.
CATEGORIES = {
    "💸 할인": [r"할인", r"반값", r"\d+\s*%", r"\d[\d,]*\s*원에", r"\d+\s*천\s*원에", r"특가", r"\d[\d,]*\s*원\s*프로모션"],
    "🎟️ 쿠폰·적립": [r"쿠폰", r"적립", r"프리퀀시", r"증정", r"경품", r"스탬프", r"리워드"],
    "🤝 콜라보": [r"콜라보", r"[가-힣A-Za-z0-9\]]\s*[xX×]\s*[가-힣A-Za-z\[]", r"\[[^\]]*\|[^\]]*\]"],
    "🆕 신메뉴": [r"신메뉴", r"출시", r"신제품", r"NEW", r"시즌\s*메뉴", r"한정\s*메뉴"],
}


def read_events():
    if not EVENTS_CSV.exists():
        return [], "이벤트 데이터 파일이 없습니다."
    try:
        with EVENTS_CSV.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not {"brand", "title", "url"}.issubset(reader.fieldnames):
                return [], "이벤트 CSV 열 구성이 맞지 않습니다."
            rows = []
            for raw in reader:
                row = {k: (v or "").strip() for k, v in raw.items()}
                try:
                    parsed = urlparse(row.get("url", ""))
                    valid_url = parsed.scheme in ("https", "http") and bool(parsed.netloc)
                except ValueError:
                    valid_url = False
                if row.get("brand") in BRANDS and row.get("title") and valid_url:
                    # 메가커피 제목 끝에 붙는 브랜드명 중복 제거
                    row["title"] = re.sub(r"\s*메가MGC커피$", "", row["title"])
                    rows.append(row)
            return rows, ""
    except (OSError, UnicodeError, csv.Error) as exc:
        return [], f"이벤트 자료를 읽지 못했습니다: {exc}"


def parse_checked(value):
    try:
        return datetime.strptime(value.replace(" UTC", ""), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except (ValueError, AttributeError):
        return None


def make_date(year, month, day):
    try:
        return date(year, month, day)
    except ValueError:
        return None


# (8/19~8/21), (6.12~6.21), (~12/14), (1/2~) 같은 제목 속 기간을 찾습니다.
PERIOD = re.compile(r"(?:(\d{1,2})\s*[./]\s*(\d{1,2}))?\s*[~∼-]\s*(?:(\d{1,2})\s*[./]\s*(\d{1,2}))?")


def event_period(title, today):
    for m in PERIOD.finditer(title):
        sm, sd, em, ed = m.groups()
        if not (sm or em):
            continue
        year_match = re.search(r"(20\d{2})\s*년?", title)
        year = int(year_match.group(1)) if year_match else today.year
        start = make_date(year, int(sm), int(sd)) if sm else None
        # 연도가 제목에 없고 시작일이 두 달 넘게 미래면 작년 게시물로 봅니다.
        if start and not year_match and start - today > timedelta(days=60):
            year -= 1
            start = make_date(year, int(sm), int(sd))
        end = None
        if em:
            end = make_date(year, int(em), int(ed))
            if end and start and end < start:  # 12/20~1/5 처럼 해를 넘기는 경우
                end = make_date(year + 1, int(em), int(ed))
            if end and not start and not year_match and end - today > timedelta(days=300):
                end = make_date(year - 1, int(em), int(ed))
        if start or end:
            return start, end
    return None, None


def event_status(title, today):
    start, end = event_period(title, today)
    if not start and not end:
        return "❔ 기간 원문 확인", "gray"
    if start and today < start:
        return f"⏳ 예정 ({start.month}/{start.day}부터)", "blue"
    if end and today > end:
        return f"⛔ 만료 ({end.month}/{end.day} 종료)", "red"
    if end:
        return f"✅ 진행중 ({end.month}/{end.day}까지)", "green"
    # 시작일만 있고 종료일이 없으면 진행중이라고 단정하지 않습니다.
    return f"❔ {start.month}/{start.day} 시작 · 종료일 원문 확인", "gray"


def matches(title, patterns):
    return any(re.search(p, title) for p in patterns)


def status_card(brand, line, kind, link=None):
    """앱 배경(크림색)에서도 잘 보이도록 색을 직접 지정한 브랜드 상태 카드."""
    bg, fg = {"ok": ("#E8F5E9", "#2E7D32"), "warn": ("#FFF3E0", "#B45309"),
              "off": ("#EFEBE9", "#5D4037")}[kind]
    accent = BRAND_COLORS.get(brand, fg)
    link_html = (f"<div style='margin-top:10px'><a href='{link}' target='_blank' "
                 f"style='color:#FFFFFF;background:{accent};padding:6px 12px;border-radius:999px;"
                 f"text-decoration:none;font-weight:700;font-size:0.9rem'>{brand} 이벤트 보러가기 ↗</a></div>"
                 if link else "")
    st.markdown(
        f"<div style='background:{bg};border-left:6px solid {accent};border-radius:12px;"
        f"padding:14px 16px;min-height:96px'>"
        f"<div style='color:#3E2723;font-weight:800;font-size:1.05rem'>{brand}</div>"
        f"<div style='color:{fg};font-weight:600;margin-top:6px;font-size:0.95rem'>{line}</div>"
        f"{link_html}</div>",
        unsafe_allow_html=True,
    )


def show_events(items, today):
    if not items:
        st.info("조건에 맞는 게시물이 없습니다.")
        return
    for event in items:
        label, color = event["_status"]
        with st.container(border=True):
            st.markdown(f":{color}-badge[{label}]  ·  **{event['brand']}**")
            st.subheader(event["title"])
            cats = [name for name, pats in CATEGORIES.items() if matches(event["title"], pats)]
            if cats:
                st.caption(" ".join(cats))
            st.link_button("공식 게시물 열기", event["url"])



def normalize(value):
    return unicodedata.normalize("NFC", str(value)).strip().casefold()


@st.cache_data(show_spinner=False)
def read_photo(path_string, modified_ns, size):
    path = Path(path_string)
    mime = MIME.get(path.suffix.lower().lstrip("."))
    if mime is None:
        return None
    try:
        return path.read_bytes()
    except OSError:
        return None


def find_photo(brand, menu, variant):
    target = normalize(str(brand) + "_" + str(menu) + "_" + str(variant))
    try:
        if not IMG_DIR.is_dir():
            return None
        for path in sorted(IMG_DIR.iterdir(), key=lambda item: item.name):
            if not path.is_file():
                continue
            if path.suffix.lower().lstrip(".") not in MIME:
                continue
            if normalize(path.stem) == target:
                info = path.stat()
                return read_photo(str(path), info.st_mtime_ns, info.st_size)
    except OSError:
        return None
    return None


def number(value):
    if value is None or value == "":
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def price_text(value):
    value = number(value)
    return NA if value is None else format(value, ",.0f") + "원"


def rating_text(row):
    value = number(row.get("rating"))
    if value is None:
        return NA
    scale = number(row.get("rating_scale"))
    text = format(value, "g")
    if scale is not None and scale > 0:
        text += "/" + format(scale, "g")
    normalized = number(row.get("rating_normalized"))
    if normalized is not None:
        text += " (5점 환산 " + format(normalized, ".2f") + ")"
    return text


def pick_menu(name):
    st.session_state["q"] = name


def render_card(row, cheapest):
    brand = str(row.get("brand") or "")
    menu = str(row.get("menu_name") or "")
    variant = str(row.get("variant") or "")
    color = BRAND_COLORS.get(brand, "#8B5E3C")
    price = number(row.get("price_krw"))
    is_cheapest = cheapest is not None and price == cheapest
    badge = "<span style='font-size:0.8rem;color:#2E7D32;font-weight:800;margin-left:8px;'>🏷️ 최저가</span>" if is_cheapest else ""

    with st.container(border=True):
        header = (
            "<div style='border-left:6px solid " + color + ";padding:2px 0 6px 12px;'>"
            "<div style='font-size:0.8rem;font-weight:700;color:" + color + ";'>"
            + escape(brand) + "</div>"
            "<div style='font-size:1.25rem;font-weight:800;line-height:1.3;color:#3E2723;'>"
            + escape(menu)
            + " <span style='font-size:0.8rem;color:#8D6E63;'>" + escape(variant) + "</span></div>"
            "<div style='font-size:1.5rem;font-weight:800;color:#6F4E37;'>"
            + escape(price_text(price)) + badge + "</div>"
            "</div>"
        )
        st.markdown(header, unsafe_allow_html=True)
        photo = find_photo(brand, menu, variant)
        if photo is not None:
            st.image(photo)
        else:
            st.caption("📷 등록된 이미지가 없습니다")
        volume = number(row.get("volume_ml"))
        volume_label = NA if volume is None else format(volume, ",.0f") + "mL"
        st.write("🥤 용량: " + volume_label)
        source_fields = [
            ("메뉴", "menu_source_url", None),
            ("가격", "price_source_url", "price_krw"),
            ("용량", "volume_source_url", "volume_ml"),
        ]
        for label, field, metric in source_fields:
            url = str(row.get(field) or "").strip()
            if not url.startswith(("https://", "http://")):
                continue
            if metric is not None and row.get(metric) in (None, ""):
                continue
            st.link_button(label + " 출처", url)
        st.caption("확인일 " + str(row.get("verified_at") or NA))


st.markdown(
    """
<style>
.stApp {
  background: #F7F1E3;
  color: #3E2723;
}
.block-container { max-width: 1120px; padding-top: 2rem; }
h1, h2, h3, p, label, .stMarkdown { color: #3E2723 !important; }

[data-testid="stVerticalBlockBorderWrapper"] {
  background: #FFFDF8;
  border: 1px solid #E4D8C2;
  border-radius: 22px;
  box-shadow: 0 6px 20px rgba(111,78,55,0.14);
}

.stButton > button, .stLinkButton > a {
  background: #6F4E37 !important;
  color: #FFF8EF !important;
  font-weight: 800 !important;
  border: none !important;
  border-radius: 999px !important;
  padding: 0.5rem 1.1rem !important;
  box-shadow: 0 4px 0 #4E3626 !important;
  transition: transform .08s ease, box-shadow .08s ease !important;
}
.stButton > button:hover, .stLinkButton > a:hover {
  transform: translateY(2px) !important;
  box-shadow: 0 2px 0 #4E3626 !important;
  background: #855C40 !important;
}
.stButton > button:active {
  transform: translateY(4px) !important;
  box-shadow: 0 0 0 #4E3626 !important;
}

[data-testid="stHorizontalBlock"] .stButton > button {
  background: #C9A27A !important;
  color: #3E2723 !important;
  box-shadow: 0 4px 0 #A9825B !important;
}
[data-testid="stHorizontalBlock"] .stButton > button:hover {
  background: #D8B890 !important;
  box-shadow: 0 2px 0 #A9825B !important;
}

.stTextInput input, div[data-baseweb="select"] > div {
  background: #FFFDF8 !important;
  color: #3E2723 !important;
  border-radius: 14px !important;
  border: 1px solid #6F4E37 !important;
}

span[data-baseweb="tag"] {
  background: #8B5E3C !important;
  color: #FFF8EF !important;
}
span[data-baseweb="tag"] svg { fill: #FFF8EF !important; }

[data-baseweb="radio"] div[aria-checked="true"] > div:first-child {
  background: #6F4E37 !important;
  border-color: #6F4E37 !important;
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #3E2723 !important; }
</style>
""",
    unsafe_allow_html=True,
)

try:
    import theme
    theme.style()
except Exception:
    pass
try:
    from hero import show_hero
    show_hero()
except Exception:  # 인트로가 안 떠도 앱은 그대로 쓰도록
    st.title("☕ CoffeePick")
    st.write("컴포즈커피 · 메가MGC커피 · 빽다방, 같은 메뉴를 한눈에 비교하고 추천받으세요!")
st.info(
    "확인된 CSV 자료만 표시합니다. 미확인 값은 0원이 아닌 '확인 자료 없음'으로 "
    "표시합니다. 가격은 지점·옵션·시점에 따라 달라질 수 있어요."
)

# 메인 탭 구성 (기존 비교 기능 + 신규 추천 기능)
tab_search, tab_recommend, event_tab = st.tabs(["🔍 메뉴 검색 및 비교", "🎯 취향 맞춤 추천", "📣 브랜드 이벤트"])

# ==========================================
# 탭 1: 기존 메뉴 검색 및 비교 (100% 동일)
# ==========================================
with tab_search:
    if "q" not in st.session_state:
        st.session_state["q"] = ""

    query_col, brand_col = st.columns([3, 2])
    with query_col:
        query = st.text_input("메뉴 검색", key="q", placeholder="예: 아메리카노, 라떼")
    with brand_col:
        selected = st.multiselect("비교 브랜드", list(BRANDS), default=list(BRANDS))

    variant_col, sort_col, reload_col = st.columns([3, 3, 1])
    with variant_col:
        variant_label = st.radio("옵션", ["전체", "HOT", "ICE"], horizontal=True)
    with sort_col:
        sort_label = st.radio("정렬", ["가격 낮은 순", "가격 높은 순"], horizontal=True)
    with reload_col:
        if st.button("새로고침", help="CSV나 이미지를 변경한 후 누르세요."):
            st.cache_data.clear()
            st.rerun()

    rows, warnings = load_data(BASE_DIR / "data" / "menus.csv")

    if rows:
        names = ["아메리카노", "카페라떼", "아이스티"]  # 가장 많이 찾는 메뉴 바로가기
        for start in range(0, len(names), 4):
            chip_cols = st.columns(len(names))
            for col, name in zip(chip_cols, names[start:start + 4]):
                col.button(
                    name,
                    key="chip_" + name,
                    on_click=pick_menu,
                    args=(name,),
                    use_container_width=True,
                )

    if not rows:
        st.warning(
            "표시할 확인 데이터가 없어요. data/menus.csv와 아래 데이터 확인 안내를 "
            "확인해 주세요."
        )
    elif not selected:
        st.info("비교할 브랜드를 하나 이상 선택해 주세요.")
    elif not query.strip():
        st.info("메뉴명을 입력하거나 위 메뉴 버튼을 눌러 주세요.")
    else:
        results = search(rows, query, selected, "price")
        if sort_label == "가격 높은 순":
            results = sorted(results, key=lambda r: (r.get("price_krw") is None, -(r.get("price_krw") or 0)))
        if variant_label != "전체":
            results = [
                row
                for row in results
                if str(row.get("variant", "")).strip().upper() == variant_label
            ]
        if not results:
            st.info(query + " 검색 결과가 없어요. 다른 메뉴명으로 검색해 주세요.")
        else:
            prices = [number(row.get("price_krw")) for row in results]
            prices = [value for value in prices if value is not None]
            cheapest = min(prices) if prices else None
            best = next(
                (
                    row
                    for row in results
                    if cheapest is not None
                    and number(row.get("price_krw")) == cheapest
                ),
                None,
            )
            stat_cols = st.columns(3)
            stat_cols[0].metric("검색 결과", str(len(results)) + "건")
            stat_cols[1].metric("최저가", price_text(cheapest))
            best_label = NA if best is None else str(best["brand"]) + " " + str(best["variant"])
            stat_cols[2].metric("최저가 메뉴", best_label)
            missing = [
                brand
                for brand in selected
                if not any(row["brand"] == brand for row in results)
            ]
            if missing:
                st.caption("확인 메뉴 데이터가 없는 브랜드: " + ", ".join(missing))
            for start in range(0, len(results), 3):
                card_cols = st.columns(3)
                for col, row in zip(card_cols, results[start:start + 3]):
                    with col:
                        render_card(row, cheapest)

    if warnings:
        with st.expander("데이터 확인 안내 (" + str(len(warnings)) + "건)"):
            for warning in warnings:
                st.warning(str(warning))


# ==========================================
# 탭 2: 신규 추가된 음료 맞춤 추천 섹션
# ==========================================
with tab_recommend:
    st.subheader("🎯 내 입맛을 AI가 배워서 추천해요")
    st.write("맛 6가지(단맛·커피 진함·상큼함·고소함·우유·탄산)로 취향을 그리고, "
             "밸런스 게임(둘 중 하나 고르기)을 할수록 추천이 정확해져요. 세 브랜드 실제 메뉴·가격·카페인으로 골라요.")
    try:
        st.page_link("pages/2_취향_추천.py", label="👉 취향 추천 시작하기", icon="🎯")
    except Exception:
        st.info("왼쪽 메뉴에서 ‘취향 추천’을 눌러주세요.")

with event_tab:
    st.subheader("📣 공식 브랜드 이벤트")
    st.caption("공식 사이트 게시물 제목에 적힌 기간으로 진행중/만료를 표시해요. 정확한 조건은 공식 원문에서 확인하세요.")

    today = datetime.now(KST).date()
    events, error = read_events()

    # 브랜드별 수집 상태
    now_utc = datetime.now(timezone.utc)
    cols = st.columns(len(BRANDS))
    for col, brand in zip(cols, BRANDS):
        times = [t for t in (parse_checked(e.get("checked_at", "")) for e in events if e["brand"] == brand) if t]
        with col:
            if not times:
                status_card(brand, "자동 수집 불가 (공식 사이트가 차단)", "off", OFFICIAL_PAGES[brand])
            else:
                last = max(times)
                last_kst = last.astimezone(KST).strftime("%m/%d %H:%M")
                if now_utc - last > timedelta(days=STALE_DAYS):
                    status_card(brand, f"마지막 확인 {last_kst} · {STALE_DAYS}일 넘게 새로 확인 안 됨", "warn")
                else:
                    status_card(brand, f"마지막 확인 {last_kst}", "ok")

    if error:
        st.warning(error)
    elif not events:
        st.info("아직 수집된 이벤트가 없습니다. GitHub Actions 실행 결과를 확인해 주세요.")
    else:
        for e in events:
            e["_status"] = event_status(e["title"], today)

        c1, c2 = st.columns([2, 1])
        with c1:
            query = st.text_input("🔍 키워드 검색", placeholder="예: 할인, 쿠폰, 콜라보, 신메뉴", key="ev_query")
        with c2:
            selected = st.multiselect("브랜드", [b for b in BRANDS if any(e["brand"] == b for e in events)],
                                      default=[b for b in BRANDS if any(e["brand"] == b for e in events)], key="ev_brands")
        hide_expired = st.checkbox("만료된 이벤트 숨기기", value=False, key="ev_hide")

        q = re.sub(r"\s+", "", query).casefold()
        base = [e for e in events
                if e["brand"] in selected
                and q in re.sub(r"\s+", "", e["title"]).casefold()
                and not (hide_expired and e["_status"][0].startswith("⛔"))]
        # 진행중 → 예정 → 기간 확인 → 만료 순서로 정렬
        order = {"✅": 0, "⏳": 1, "❔": 2, "⛔": 3}
        base.sort(key=lambda e: (order.get(e["_status"][0][0], 9), e["brand"]))

        tab_names = ["전체"] + list(CATEGORIES)
        tabs = st.tabs([f"{name} ({len(base) if name == '전체' else sum(matches(e['title'], CATEGORIES[name]) for e in base)})"
                        for name in tab_names])
        for tab, name in zip(tabs, tab_names):
            with tab:
                items = base if name == "전체" else [e for e in base if matches(e["title"], CATEGORIES[name])]
                show_events(items, today)
