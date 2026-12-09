"""지금 날씨를 자동으로 읽고 어울리는 음료를 추천합니다. (입력 없음)

기온만 보고 '추우면 핫, 더우면 아이스'로 끝내지 않고
체감온도 · 습도(불쾌지수/건조) · 비·눈 · 바람 · 자외선 · 미세먼지 · 일교차 · 시간대를
점수로 바꿔서 메뉴마다 더하고, 왜 골랐는지 이유도 같이 보여줘요.
"""
import datetime
import random
import re
import sys
from pathlib import Path

import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from menudata import load_menus, menu_card  # noqa: E402
import theme  # noqa: E402

st.set_page_config(page_title="날씨 맞춤 추천", page_icon="🌤️", layout="wide")
KST = datetime.timezone(datetime.timedelta(hours=9))
CITIES = {
    "서울": (37.5665, 126.9780), "수원": (37.2636, 127.0286), "인천": (37.4563, 126.7052),
    "대전": (36.3504, 127.3845), "대구": (35.8714, 128.6014), "광주": (35.1595, 126.8526),
    "부산": (35.1796, 129.0756), "울산": (35.5384, 129.3114), "제주": (33.4996, 126.5312),
}
SNOW_CODES = {71, 73, 75, 77, 85, 86}


@st.cache_data(ttl=1800, show_spinner=False)
def weather(lat, lon):
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
        "latitude": lat, "longitude": lon, "timezone": "Asia/Seoul", "wind_speed_unit": "ms", "forecast_hours": 12,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,rain,showers,snowfall,"
                   "weather_code,wind_speed_10m,cloud_cover,is_day,uv_index",
        "hourly": "temperature_2m,apparent_temperature,precipitation_probability,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,uv_index_max", "forecast_days": 1,
    })
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=1800, show_spinner=False)
def air(lat, lon):
    try:
        r = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", timeout=8, params={
            "latitude": lat, "longitude": lon, "timezone": "Asia/Seoul", "current": "pm10,pm2_5"})
        r.raise_for_status()
        return r.json().get("current", {})
    except Exception:
        return {}


def icon_for(code, is_day=1):
    if code in SNOW_CODES:
        return "❄️"
    if code >= 95:
        return "⛈️"
    if code >= 51:
        return "🌧️"
    if code >= 45:
        return "🌫️"
    if code >= 2:
        return "☁️" if code == 3 else "⛅"
    return "☀️" if is_day else "🌙"


def desc_for(code, is_day=1):
    if code in SNOW_CODES:
        return "눈"
    if code >= 95:
        return "뇌우"
    if code >= 51:
        return "비"
    if code >= 45:
        return "안개"
    if code == 3:
        return "흐림"
    if code == 2:
        return "구름 조금"
    return "맑음" if is_day else "맑은 밤"


saved = st.query_params.get("city", "서울")
try:
    pre = weather(*CITIES.get(saved, CITIES["서울"]))
    c0 = pre["current"]
    scene = ("snow" if c0["weather_code"] in SNOW_CODES else "rain" if c0["weather_code"] >= 51 or c0["precipitation"] > 0
             else "night" if not c0["is_day"] else "sun" if c0["weather_code"] <= 1 else "beans")
    head_txt = (f"지금 {saved} {icon_for(c0['weather_code'], c0['is_day'])} {desc_for(c0['weather_code'], c0['is_day'])} · "
                f"{c0['temperature_2m']:.0f}°C — 이 날씨에 맞는 음료를 골라요")
except Exception:
    scene, head_txt = "beans", "기온만이 아니라 습도 · 비·눈 · 바람 · 자외선 · 미세먼지까지 읽고 골라요"
theme.page("🌤️", "날씨 맞춤 추천", head_txt, scene=scene)

city = st.selectbox("지역", list(CITIES), index=list(CITIES).index(saved) if saved in CITIES else 0)
if city != saved:
    st.query_params["city"] = city  # 즐겨찾기하면 다음에도 이 지역으로 열려요

try:
    W = weather(*CITIES[city])
except Exception:
    st.error("날씨 정보를 잠깐 못 불러왔어요. 조금 뒤에 새로고침해 주세요.")
    st.stop()
A = air(*CITIES[city])

now = W["current"]
temp, feel, hum = now["temperature_2m"], now["apparent_temperature"], now["relative_humidity_2m"]
wind, uv, code = now.get("wind_speed_10m") or 0, now.get("uv_index") or 0, now["weather_code"]
snowing = code in SNOW_CODES or (now.get("snowfall") or 0) > 0
raining = not snowing and ((now.get("precipitation") or 0) > 0 or 51 <= code < 95 or code >= 95)
hourly = W.get("hourly", {})
probs = [p or 0 for p in (hourly.get("precipitation_probability") or [])[:4]]
rain_soon = max(probs) if probs else 0
dmax, dmin = W["daily"]["temperature_2m_max"][0], W["daily"]["temperature_2m_min"][0]
pm25, pm10 = A.get("pm2_5"), A.get("pm10")
hour = datetime.datetime.now(KST).hour
DI = 0.81 * temp + 0.01 * hum * (0.99 * temp - 14.3) + 46.3   # 불쾌지수


# ---------- 메뉴 특징 붙이기 ----------
TAGS = {
    "milk": r"라떼|밀크|쉐이크|카푸치노|마끼아또|마키아또|플랫화이트|아인슈페너|크림",
    "fizzy": r"에이드|소다|콕|탄산|스파클링",
    "citrus": r"레몬|유자|자몽|한라봉|라임|오렌지|청귤|귤|패션",
    "tea": r"티$|티\b|차$|블랙티|허브|캐모마일|페퍼민트|녹차|홍차|루이보스|얼그레이|히비스커스",
    "warming": r"생강|대추|쌍화|유자차|꿀|허니|고구마|율무|핫초코|초코|모카|군밤",
    "thick": r"프라페|스무디|쉐이크|빽스치노|아이스크림|요거트",
    "big": r"빽사이즈|메가리카노|왕메가|대용량|점보|1L|리터",
    "cream": r"크림|휘핑|아인슈페너|빽스치노|쉐이크|프라페|아이스크림",
    "sweet": r"초코|카라멜|바닐라|달콤|흑당|쿠키|모카|딸기|연유|돌체",
    "juice": r"주스|에이드|아이스티|식혜",
}
COLD_ONLY = r"프라페|스무디|에이드|쉐이크|빽스치노|주스|아이스크림|아이스티|소다|콕"


def features(r):
    name = r["menu_name"]
    tags = {k for k, pat in TAGS.items() if re.search(pat, name)}
    caf = r.get("caffeine") or 0
    if caf > 0:
        tags.add("caffeine")
    kcal = r.get("kcal_n")
    if "thick" in tags or "cream" in tags or (kcal is not None and kcal >= 300):
        tags.add("heavy")      # 든든·무거운 음료 (스무디·프라페·크림·고열량)
    elif kcal is None or kcal <= 150:
        tags.add("light")      # 가벼운 음료 (차·아메리카노·주스 등)
    v = r.get("variant", "")
    temp_side = 1 if v == "HOT" else -1 if (v == "ICE" or re.search(COLD_ONLY, name)) else 0
    return tags, temp_side, caf


# ---------- 날씨 → 점수 규칙 ----------
def rules(feel_c, hum_c, di, raining_, snowing_, rain_p, wind_ms, uv_i, pm25_, hour_):
    """반환: (따뜻한 음료 선호도 -1~1, 특징별 가산점, 설명 카드 목록)"""
    hot = max(-1.0, min(1.0, (16 - feel_c) / 10))
    w, cards = {}, []

    def add(tag, v):
        w[tag] = w.get(tag, 0) + v

    if feel_c <= 5:
        cards.append(("🥶", f"체감 {feel_c:.0f}°C", "많이 추워요 → 따뜻한 음료 위주"))
    elif feel_c >= 27:
        cards.append(("🥵", f"체감 {feel_c:.0f}°C", "더워요 → 시원한 음료 위주"))
    else:
        cards.append(("🌡️", f"체감 {feel_c:.0f}°C", "따뜻하게도 시원하게도 괜찮은 날씨"))

    if di >= 75:
        add("fizzy", 2.0); add("citrus", 1.5); add("milk", -1.5); add("thick", -0.8)
        cards.append(("💦", f"습도 {hum_c}% · 불쾌지수 {di:.0f}", "끈적하고 답답해요 → 우유·크림 대신 탄산·상큼한 맛"))
    elif hum_c >= 80 and feel_c >= 18:
        add("fizzy", 1.0); add("citrus", 1.0); add("milk", -0.7)
        cards.append(("💧", f"습도 {hum_c}%", "눅눅한 날 → 산뜻한 음료가 잘 넘어가요"))
    elif hum_c <= 40:
        add("tea", 1.5); add("warming", 0.8); add("juice", 0.8); add("caffeine", -0.4)
        cards.append(("🏜️", f"습도 {hum_c}%", "건조해요 → 목을 촉촉하게 하는 차·수분 많은 음료"))

    if snowing_:
        hot = min(1.0, hot + 0.4); add("warming", 2.0); add("sweet", 1.0); add("thick", -1.0)
        cards.append(("❄️", "눈 오는 중", "손 녹이는 달달하고 따뜻한 한 잔 (고구마·초코·유자)"))
    elif raining_ or rain_p >= 60:
        hot = min(1.0, hot + 0.3); add("big", -2.0); add("cream", -1.2); add("thick", -0.6)
        txt = "비 오는 중" if raining_ else f"3시간 안에 비 올 확률 {rain_p:.0f}%"
        cards.append(("🌧️", txt, "비가 오면 몸이 쉽게 식어요 → 따뜻한 쪽에 가산점"))
        cards.append(("☂️", "우산 때문에 한 손만 자유", "무겁고 큰 컵(빽사이즈·메가 등), 크림·휘핑이 올라가 흘리기 쉬운 음료는 감점 → 기본 사이즈 위주"))

    if wind_ms >= 7:
        hot = min(1.0, hot + 0.25)
        cards.append(("🌬️", f"바람 {wind_ms:.0f}m/s", "바람이 세서 실제보다 더 춥게 느껴져요 → 아이스는 감점"))

    if uv_i >= 6 and feel_c >= 22:
        add("juice", 1.5); add("fizzy", 0.8); add("caffeine", -0.5)
        cards.append(("☀️", f"자외선 {uv_i:.0f}", "햇볕이 강해요 → 땀 흘린 만큼 가볍고 수분 많은 음료"))

    if pm25_ is not None and pm25_ > 35:
        add("tea", 1.5)
        if feel_c < 20:
            add("warming", 0.8)
        lvl = "매우 나쁨" if pm25_ > 75 else "나쁨"
        cards.append(("😷", f"초미세먼지 {pm25_:.0f}㎍/㎥ ({lvl})",
                      "목이 칼칼한 날 → " + ("따뜻한 차" if feel_c < 20 else "목에 부드러운 차·수분 많은 음료")))

    # 시간대: 밤·이른 아침엔 가볍게, 한낮엔 스무디·프라페 같은 든든한 음료도 OK
    if hour_ >= 21 or hour_ < 6:
        add("caffeine", -3.0); add("heavy", -2.0); add("light", 1.0)
        cards.append(("🌙", f"지금 {hour_}시 · 밤", "곧 잘 시간 → 카페인·무거운 음료는 크게 감점, 가벼운 차·주스 위주"))
    elif hour_ >= 19:
        add("caffeine", -3.0); add("heavy", -1.2); add("light", 0.6)
        cards.append(("🌆", f"지금 {hour_}시 · 저녁", "저녁엔 카페인은 빼고, 너무 무겁지 않은 음료로"))
    elif hour_ >= 11:
        add("heavy", 1.2)
        if hour_ >= 16:
            add("caffeine", -1.2)
        cards.append(("🍧", f"지금 {hour_}시 · 한낮", "활동하는 시간 → 스무디·프라페처럼 든든한 음료도 간식 겸 좋아요"
                      + (" (오후 늦은 카페인은 조금 감점)" if hour_ >= 16 else "")))
    elif hour_ >= 9:
        add("caffeine", 0.8); add("heavy", -0.3)
        cards.append(("☀️", f"지금 {hour_}시 · 오전", "하루 시작 → 커피 한 잔 가산점"))
    else:
        add("caffeine", 0.8); add("heavy", -1.5); add("light", 0.8)
        cards.append(("🌅", f"지금 {hour_}시 · 이른 아침", "빈속엔 무거운 음료보다 가벼운 음료 + 커피 한 잔"))
    return hot, w, cards


LABEL = {"heavy": "든든한 음료", "light": "가벼운 음료", "big": "큰 컵", "cream": "크림 토핑", "fizzy": "탄산", "citrus": "상큼한 과일", "milk": "부드러운 우유", "tea": "차", "warming": "몸 녹이는 맛",
         "thick": "든든한 블렌디드", "sweet": "달달함", "juice": "수분 많은 음료", "caffeine": "카페인"}


def rank(menus, hot, w, seed):
    rng = random.Random(seed)
    scored = []
    for r in menus:
        tags, side, _ = features(r)
        if side and hot * side < -0.3:      # 추운데 아이스, 더운데 핫은 아예 제외
            continue
        temp_score = 2.2 * hot * side if side else -0.3 * abs(hot)
        parts = [(LABEL[t], w[t]) for t in tags if t in w]
        s = temp_score + sum(v for _, v in parts) + rng.random() * 0.6
        why = [f"{'따뜻한' if side > 0 else '시원한'} 음료"] if temp_score > 0.6 else []
        why += [f"{n} +" for n, v in sorted(parts, key=lambda x: -x[1]) if v > 0][:2]
        bucket = ("블렌디드" if "thick" in tags else "에이드·주스" if tags & {"fizzy", "juice"} else "차" if "tea" in tags
                  else "라떼" if "milk" in tags else "커피" if "caffeine" in tags else "기타")
        scored.append((s, r, why, bucket))
    scored.sort(key=lambda x: -x[0])
    picks, seen, per, kinds = [], set(), {}, {}
    for s, r, why, bucket in scored:   # 브랜드별 2개, 종류별 2개까지만 → 골고루
        key = (r["brand"], r["menu_name"])
        if key in seen or per.get(r["brand"], 0) >= 2 or kinds.get(bucket, 0) >= 2:
            continue
        seen.add(key)
        per[r["brand"]] = per.get(r["brand"], 0) + 1
        kinds[bucket] = kinds.get(bucket, 0) + 1
        picks.append((r, why))
        if len(picks) == 6:
            break
    return picks


# ---------- 화면 ----------
ICON = icon_for(code, now.get("is_day", 1))
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{ICON} {city} 지금 · {desc_for(code, now.get('is_day', 1))}", f"{temp:.0f}°C", f"체감 {feel:.0f}°C", delta_color="off")
c2.metric("💧 습도", f"{hum}%", f"불쾌지수 {DI:.0f}", delta_color="off")
c3.metric("🌬️ 바람 · ☀️ 자외선", f"{wind:.0f}m/s · {uv:.0f}", delta_color="off")
c4.metric("😷 초미세먼지", f"{pm25:.0f}㎍/㎥" if pm25 is not None else "—", f"일교차 {dmax - dmin:.0f}°C", delta_color="off")

# 앞으로 6시간 띠
times = (hourly.get("time") or [])[:12]
strip = []
for i, tm in enumerate(times[:6]):
    h = tm[-5:-3]
    strip.append(f"<div class='hs'><small>{h}시</small><b>{icon_for(hourly['weather_code'][i])}</b>"
                 f"<span>{hourly['apparent_temperature'][i]:.0f}°</span><em>☔{hourly['precipitation_probability'][i] or 0}%</em></div>")
st.markdown("""<style>.hstrip{display:flex;gap:10px;overflow-x:auto;padding:6px 2px 12px}
.hs{min-width:78px;flex:1;text-align:center;border-radius:18px;padding:10px 6px;background:rgba(255,252,246,.65);border:1px solid #fff;
 box-shadow:0 10px 24px -16px #3e2723;animation:hsIn .6s cubic-bezier(.2,.8,.2,1) both}
.hs:nth-child(2){animation-delay:.06s}.hs:nth-child(3){animation-delay:.12s}.hs:nth-child(4){animation-delay:.18s}.hs:nth-child(5){animation-delay:.24s}.hs:nth-child(6){animation-delay:.3s}
.hs small{display:block;color:#8a6a55;font-weight:700}.hs b{display:block;font-size:26px;margin:2px 0}.hs span{font-weight:900;color:#3E2723}
.hs em{display:block;font-style:normal;font-size:12px;color:#5B7FB5;font-weight:700}
@keyframes hsIn{from{opacity:0;transform:translateY(14px) rotateX(30deg)}to{opacity:1;transform:none}}
.fc{display:flex;gap:12px;align-items:flex-start;border-radius:18px;padding:12px 14px;margin-bottom:10px;background:rgba(255,252,246,.65);border:1px solid #fff;
 box-shadow:0 10px 24px -16px #3e2723}
.fc i{font-style:normal;font-size:28px;line-height:1}.fc b{display:block;color:#3E2723}.fc span{font-size:13.5px;color:#6d5a4a}
.why{display:inline-block;font-size:12px;font-weight:700;padding:2px 8px;border-radius:999px;background:#ffe7c7;color:#8a4a1f;margin:2px 4px 0 0}
</style>""", unsafe_allow_html=True)
if strip:
    st.markdown("**앞으로 6시간**<div class='hstrip'>" + "".join(strip) + "</div>", unsafe_allow_html=True)

hot, w, cards = rules(feel, hum, DI, raining, snowing, rain_soon, wind, uv, pm25, hour)
menus = [r for r in load_menus() if "디카페인" not in r["menu_name"] or hour >= 16]
seed = f"{datetime.datetime.now(KST).date()}-{city}-{hour // 3}"

left, right = st.columns([1, 2])
with left:
    st.markdown("#### 🧠 오늘 날씨를 이렇게 읽었어요")
    for ic, title, body in cards:
        st.markdown(f"<div class='fc'><i>{ic}</i><div><b>{title}</b><span>{body}</span></div></div>", unsafe_allow_html=True)
    lean = "따뜻한 음료" if hot > 0.25 else "시원한 음료" if hot < -0.25 else "따뜻·시원 반반"
    st.caption(f"종합: **{lean}** 쪽으로 기울었어요 (따뜻함 지수 {hot:+.1f})")
with right:
    st.markdown("#### ☕ 지금 이 날씨엔")
    picks = rank(menus, hot, w, seed)
    if not picks:
        st.warning("어울리는 메뉴를 찾지 못했어요.")
    cols = st.columns(3)
    for i, (r, why) in enumerate(picks):
        with cols[i % 3]:
            menu_card(st, r)
            if why:
                st.markdown("".join(f"<span class='why'>{x}</span>" for x in why), unsafe_allow_html=True)

# 일교차·날씨 변화가 크면 '이따가' 추천도
if len(times) >= 4:
    later_i = 3
    lf = hourly["apparent_temperature"][later_i]
    lp = hourly["precipitation_probability"][later_i] or 0
    lc = hourly["weather_code"][later_i]
    lhour = int(times[later_i][-5:-3])
    hot2, w2, _ = rules(lf, hum, DI, 51 <= lc < 95, lc in SNOW_CODES, lp, wind, uv, pm25, lhour)
    if abs(hot2 - hot) >= 0.35 or (lp >= 60) != (rain_soon >= 60 or raining):
        st.markdown(f"#### ⏰ {lhour}시쯤엔 이렇게 바뀌어요 · 체감 {lf:.0f}°C {icon_for(lc)} ☔{lp}%")
        cols = st.columns(6)
        for i, (r, why) in enumerate(rank(menus, hot2, w2, seed + "-later")):
            with cols[i % 6]:
                menu_card(st, r)

st.caption(f"날씨·미세먼지: Open-Meteo · 30분마다 새로 불러와요 · 마지막 측정 {now['time'][-5:]}")
