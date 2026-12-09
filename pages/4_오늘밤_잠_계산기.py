"""오늘 마신 음료로 몸속 카페인이 언제 빠지는지 계산해서 잠들기 좋은 시각을 알려줍니다."""
import datetime
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from menudata import label, load_menus, menu_card  # noqa: E402

st.set_page_config(page_title="오늘 밤 잠 계산기", page_icon="🌙", layout="wide")
KST = datetime.timezone(datetime.timedelta(hours=9))
BASE_HALF_LIFE = 5.0   # 카페인 반감기(성인 평균, 사람마다 3~7시간) (평균값 사용)
BASE_SLEEP_OK = 50.0   # 이 아래로 내려가면 잠들기 편하다고 봄 → 내 기록이 쌓이면 학습해서 바꿈
DAILY_LIMIT = 400      # 식약처 성인 하루 최대 권고량
DEFAULT_MANUAL_MG = 100  # 카페인 정보가 없는 음료의 직접 입력 기본값(임시 추정치)

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
import theme  # noqa: E402
theme.page('🌙', '오늘 밤 잠 계산기', '지금 마신 카페인이 잘 시간에 얼마나 남는지 계산해요', scene='night')
st.markdown("오늘 마신 음료를 고르면, 카페인이 몸에서 빠지는 걸 계산해서 **몇 시쯤 잠들기 편한지** 알려줘요.")

# ---------------------------------------------------------------
# 🧬 내 카페인 체질: 사람마다 카페인이 빠지는 속도(반감기)와 예민한 정도가 달라요
# ---------------------------------------------------------------
import sqlite3
import uuid

DB = Path(__file__).resolve().parent / "sleep_log.db"


def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS nights (uid TEXT, day TEXT, bed TEXT, mg REAL, rating INTEGER, "
              "PRIMARY KEY(uid, day))")
    return c


if "uid" not in st.query_params:
    st.query_params["uid"] = uuid.uuid4().hex[:8]   # 로그인 없이 이 주소(즐겨찾기)로 내 기록을 구분
UID = st.query_params["uid"]
qp = st.query_params

SENS = {"예민해요 (오후 커피도 잠 깨요)": 30.0, "보통": 50.0, "둔한 편 (밤에 마셔도 잘 자요)": 80.0}
with st.container(border=True):
    st.markdown("#### 🧬 내 카페인 체질")
    st.caption("카페인에 반응하는 정도는 사람마다 달라요. 고르면 계산이 나에게 맞춰지고, 아래 잠 기록이 쌓이면 더 정확해져요. (주소에 기억돼요)")
    sens = st.radio("☕ 커피에 얼마나 예민해요?", list(SENS), horizontal=True,
                    index=list(SENS.values()).index(float(qp.get("ss"))) if qp.get("ss") in ("30.0", "50.0", "80.0") else 1)
    if qp.get("ss") != str(SENS[sens]):
        qp["ss"] = str(SENS[sens])

HALF_LIFE_H = BASE_HALF_LIFE
SLEEP_OK_MG = SENS[sens]

# 내 수면 기록으로 '잘 잘 수 있는 카페인 한계'를 학습
with db() as c:
    rated = c.execute("SELECT day, mg, rating FROM nights WHERE uid=? AND rating IS NOT NULL ORDER BY day", (UID,)).fetchall()


def learn_threshold(rows):
    """잘 잔 밤(3)과 못 잔 밤(1)을 가장 잘 가르는 카페인 기준선을 찾아요 (결정 그루터기)."""
    pts = [(mg, r) for _, mg, r in rows if r in (1, 3)]
    if len(pts) < 3 or not any(r == 3 for _, r in pts) or not any(r == 1 for _, r in pts):
        return None
    cands = sorted({round(mg, 1) for mg, _ in pts})
    cands = [(cands[i] + cands[i + 1]) / 2 for i in range(len(cands) - 1)] or cands
    best = min(cands, key=lambda t: (sum((mg < t) != (r == 3) for mg, r in pts), abs(t - SLEEP_OK_MG)))
    return round(max(10.0, min(150.0, best)), 0)


learned = learn_threshold(rated)
if learned is not None:
    SLEEP_OK_MG = learned
st.caption(f"🧬 내 기준: 반감기 **{HALF_LIFE_H:g}시간** · 잠들기 편한 남은 카페인 **{SLEEP_OK_MG:g}mg 이하**"
           + (f" (내 수면 기록 {len(rated)}일로 학습한 값)" if learned is not None else " (기록이 3일 이상 쌓이면 나에게 맞게 학습해요)"))


# 카페인 정보가 없는 음료(컴포즈커피 등)도 목록에 남기고, 아래에서 직접 입력받는다.
menus = load_menus()
if not menus:
    st.info("아직 메뉴 정보가 모이지 않았어요. 매일 아침 자동 수집 때 공식 사이트에서 채워져요.")
    st.stop()
known = sum(1 for r in menus if r["caffeine"] is not None)
st.caption(f"음료 {len(menus)}개 중 {known}개는 공식 사이트에 카페인이 표시돼 있어요. "
           "카페인 정보가 없는 음료(컴포즈커피 등)는 고른 뒤 직접 입력해 주세요.")


def caffeine_text(r):
    return f"{r['caffeine']:g}mg" if r["caffeine"] is not None else "카페인 정보 없음"


options = {f"{r['brand']} · {label(r)} · {caffeine_text(r)}": r for r in menus}
picked = st.multiselect("☕ 오늘 마신 음료", list(options), placeholder="음료 이름으로 검색")
now = datetime.datetime.now(KST).replace(second=0, microsecond=0)

drinks = []  # (메뉴, 마신 시각, 카페인 mg, 직접 입력 여부)
if picked:
    st.markdown("**언제 마셨어요?**")
    cols = st.columns(min(len(picked), 3))
    for i, name in enumerate(picked):
        with cols[i % 3]:
            r = options[name]
            t = st.time_input(name.split(" · ")[1], value=(now - datetime.timedelta(hours=1)).time(),
                              key=f"t{i}", step=900)
            manual = r["caffeine"] is None
            if manual:
                mg = st.number_input("카페인 (mg) 직접 입력", min_value=0, max_value=500,
                                     value=DEFAULT_MANUAL_MG, step=10, key=f"mg{i}",
                                     help="공식 정보가 없어서 직접 넣어야 해요. 대략적인 값으로 계산돼요.")
            else:
                mg = r["caffeine"]
            drinks.append((r, t, mg, manual))
bed = st.time_input("🛏️ 오늘 잘 시간", value=datetime.time(23, 30), step=900)

if not drinks:
    st.info("음료를 하나 이상 고르면 계산해요.")
    st.stop()


def at_today(t):
    dt = datetime.datetime.combine(now.date(), t, tzinfo=KST)
    return dt - datetime.timedelta(days=1) if dt > now + datetime.timedelta(hours=1) else dt


intakes = [(at_today(t), mg) for _, t, mg, _ in drinks]
start = min(d for d, _ in intakes)
bed_dt = datetime.datetime.combine(now.date(), bed, tzinfo=KST)
if bed_dt < now - datetime.timedelta(hours=6):
    bed_dt += datetime.timedelta(days=1)
end = max(bed_dt, now) + datetime.timedelta(hours=6)


def level(at):
    total = 0.0
    for d, mg in intakes:
        if at >= d:
            total += mg * 0.5 ** ((at - d).total_seconds() / 3600 / HALF_LIFE_H)
    return total


times = pd.date_range(start, end, freq="15min")
curve = pd.DataFrame({"시각": times, "몸속 카페인 (mg)": [round(level(t.to_pydatetime()), 1) for t in times]})
ok_time = next((t for t, v in zip(times, curve["몸속 카페인 (mg)"]) if t > now and v < SLEEP_OK_MG), None)
total = sum(mg for _, mg in intakes)
at_bed = level(bed_dt)

c1, c2, c3 = st.columns(3)
c1.metric("오늘 마신 카페인", f"{total:g} mg", f"하루 권고량 {DAILY_LIMIT}mg 중 {total / DAILY_LIMIT:.0%}",
          delta_color="off")
c2.metric("지금 몸속에 남은 양", f"{level(now):.0f} mg")
c3.metric("잘 시간에 남는 양", f"{at_bed:.0f} mg")

if at_bed < SLEEP_OK_MG:
    st.success(f"😴 **{bed.strftime('%H:%M')}에 자도 괜찮아요!** 그때쯤이면 카페인이 {at_bed:.0f}mg까지 줄어들어요.")
else:
    when = ok_time.strftime("%m/%d %H:%M") if ok_time is not None else "내일"
    st.warning(f"☕ **{bed.strftime('%H:%M')}에는 아직 {at_bed:.0f}mg이 남아 있어요.** "
               f"**{when}** 이후에 잠들기 편해질 거예요.")
if total > DAILY_LIMIT:
    st.error(f"오늘 카페인이 하루 권고량({DAILY_LIMIT}mg)을 넘었어요. 남은 하루는 디카페인이나 차를 추천해요.")

st.markdown("##### 📉 시간에 따라 몸속 카페인이 줄어드는 모습")
try:
    import altair as alt  # 확대·이동 없이 고정된 그래프 (눌렀을 때 정보는 보여줌)
    _line = alt.Chart(curve).mark_line(color="#8a5a3c", strokeWidth=3, point=alt.OverlayMarkDef(size=28, color="#8a5a3c")).encode(
        x=alt.X("시각:T", title="시각 (지금 → 잘 시간 이후)", axis=alt.Axis(format="%H:%M")),
        y=alt.Y(field="몸속 카페인 (mg)", type="quantitative", title="몸속에 남은 카페인 (mg)"),
        tooltip=[alt.Tooltip("시각:T", format="%H:%M", title="시각"), alt.Tooltip(field="몸속 카페인 (mg)", type="quantitative", title="남은 카페인(mg)")])
    _ok = alt.Chart(pd.DataFrame({"y": [SLEEP_OK_MG]})).mark_rule(color="#3fa86f", strokeDash=[6, 4]).encode(y="y:Q")
    st.altair_chart((_line + _ok).properties(height=300), use_container_width=True)
except Exception:  # 그래프 라이브러리 문제 시 기본 그래프
    st.line_chart(curve.set_index("시각"))
st.caption(f"초록 점선 = 잠들기 편한 기준({SLEEP_OK_MG:g}mg) · 점을 누르면 그 시각의 카페인 양이 보여요")
st.caption(f"계산 기준: 내 반감기 {HALF_LIFE_H:g}시간, 몸속 {SLEEP_OK_MG:g}mg 아래면 잠들기 편하다고 봤어요. "
           "참고용이에요. 의학적 판단이 아니에요.")

# ---------- 오늘 밤 기록 → 내일 아침 평가 → 학습 ----------
with st.container(border=True):
    st.markdown("#### 📒 내 잠 기록으로 학습하기")
    st.caption("오늘 밤 기록을 남기고, 내일 아침에 어떻게 잤는지 한 번만 눌러주세요. 며칠 쌓이면 "
               "‘나는 카페인이 몇 mg 남아 있어도 잘 자는지’를 찾아서 위 계산에 반영해요.")
    if st.button(f"🌙 오늘 밤 기록 저장 (잘 시간 {bed.strftime('%H:%M')}, 남은 카페인 {at_bed:.0f}mg)", use_container_width=True):
        with db() as c:
            c.execute("INSERT OR REPLACE INTO nights (uid, day, bed, mg, rating) VALUES (?,?,?,?,NULL)",
                      (UID, bed_dt.date().isoformat() if bed_dt.hour >= 12 else (bed_dt.date() - datetime.timedelta(days=1)).isoformat(),
                       bed.strftime("%H:%M"), round(at_bed, 1)))
        st.success("저장했어요! 내일 아침에 이 페이지(같은 주소)로 와서 어떻게 잤는지 알려주세요. 즐겨찾기 해두면 편해요.")

with db() as c:
    todo = c.execute("SELECT day, bed, mg FROM nights WHERE uid=? AND rating IS NULL AND day < ? ORDER BY day DESC",
                     (UID, now.date().isoformat())).fetchall()
    allrows = c.execute("SELECT day, mg, rating FROM nights WHERE uid=? AND rating IS NOT NULL ORDER BY day", (UID,)).fetchall()
for day, bedt, mg in todo[:3]:
    with st.container(border=True):
        st.markdown(f"**🌅 {day[5:].replace('-', '/')} 밤 ({bedt} 취침 · 남은 카페인 {mg:.0f}mg) 어떻게 잤어요?**")
        x, y, z = st.columns(3)
        for col, (lab, val) in zip((x, y, z), (("😫 뒤척였어요", 1), ("😐 그럭저럭", 2), ("😴 푹 잤어요", 3))):
            if col.button(lab, key=f"r{day}{val}", use_container_width=True):
                with db() as c:
                    c.execute("UPDATE nights SET rating=? WHERE uid=? AND day=?", (val, UID, day))
                st.rerun()

if allrows:
    hist = pd.DataFrame(allrows, columns=["날짜", "잘 때 남은 카페인 (mg)", "잠"])
    hist["잠 점수"] = hist["잠"].map({1: "😫 못 잠", 2: "😐 보통", 3: "😴 잘 잠"})
    st.markdown("##### 📈 내 기록: 잘 때 남은 카페인 vs 잠")
    import altair as alt
    st.altair_chart(alt.Chart(hist).mark_circle(size=140).encode(
        x=alt.X(field="잘 때 남은 카페인 (mg)", type="quantitative", title="잘 때 몸속에 남은 카페인 (mg)"),
        y=alt.Y("잠:Q", title="잠 점수 (1 못 잠 · 2 보통 · 3 잘 잠)", scale=alt.Scale(domain=[0.5, 3.5]), axis=alt.Axis(values=[1, 2, 3])),
        color=alt.Color("잠 점수:N", title="잠", scale=alt.Scale(domain=["😫 못 잠", "😐 보통", "😴 잘 잠"], range=["#e0533d", "#e7b24a", "#3fa86f"])),
        tooltip=["날짜", alt.Tooltip(field="잘 때 남은 카페인 (mg)", type="quantitative"), "잠 점수"]).properties(height=260), use_container_width=True)
    if learned is not None:
        st.success(f"🧠 내 기록을 보면 **잘 때 카페인이 {learned:g}mg 아래일 때** 잘 자는 편이에요. 위 계산에 이미 반영했어요.")
    else:
        st.caption("잘 잔 날과 못 잔 날이 모두 있고 3일 이상 쌓이면 나만의 기준을 찾아요.")
if any(manual for _, _, _, manual in drinks):
    st.caption("직접 입력한 음료는 입력하신 카페인 양을 그대로 계산에 썼어요.")

st.subheader("마신 음료")
cols = st.columns(4)
for i, (r, t, mg, manual) in enumerate(drinks):
    with cols[i % 4]:
        # 직접 입력한 값이 카드에도 보이도록 복사본에 mg를 채워서 넘긴다.
        card = {**r, "caffeine": mg} if manual else r
        menu_card(st, card, extra=t.strftime("%H:%M") + (" (카페인 직접 입력)" if manual else ""))
