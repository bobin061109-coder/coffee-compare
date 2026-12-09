"""취향 맞춤 음료 추천 (심화판).

- 진짜 메뉴 데이터(세 브랜드 공식 사이트에서 매일 모은 메뉴·가격·카페인·열량)로 추천해요.
- 메뉴 이름에서 맛 특징 6가지(단맛·커피 진함·상큼함·고소함·우유·탄산)를 뽑아 '맛 지도'를 만들고,
  내 취향 점수와 얼마나 맞는지 계산해요.
- 밸런스 게임(둘 중 하나 고르기)을 하면 내가 고른 메뉴 쪽으로 취향 점수가 조금씩 움직여요 → AI가 내 취향을 학습.
"""
import random
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="취향 맞춤 추천", page_icon="🎯", layout="wide")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402
from menudata import BRAND_COLORS, label, load_menus, menu_card, photo_path  # noqa: E402

theme.page("🎯", "취향 맞춤 음료 추천", "맛 6가지로 내 취향을 그리고, 밸런스 게임으로 AI가 내 입맛을 배워요", scene="beans")

DIMS = ["단맛", "커피 진함", "상큼함", "고소함", "우유", "탄산"]
ICON = {"단맛": "🍯", "커피 진함": "☕", "상큼함": "🍋", "고소함": "🌰", "우유": "🥛", "탄산": "🫧"}
KW = {
    "단맛": (r"초코|카라멜|바닐라|돌체|연유|흑당|쿠키|딸기|꿀|허니|시럽|달콤|모카|크림|프라페|쉐이크|스무디|빽스치노|아이스크림|버블|토피넛|헤이즐넛|식혜", 1.0),
    "커피 진함": (r"에스프레소|아메리카노|리카노|콜드브루|리스트레토|더블|샷|아샷추|롱블랙|플랫화이트|디카페인 아메", 1.0),
    "상큼함": (r"레몬|자몽|유자|한라봉|라임|청포도|패션|베리|체리|매실|오렌지|귤|망고|복숭아|사과|요거|에이드|모히또|키위|자두|리치|파인", 1.0),
    "고소함": (r"고구마|곡물|미숫|흑임자|피스타치오|헤이즐넛|아몬드|너티|율무|땅콩|오트|인절미|콩|토피넛|옥수수|콘|밤|마카다미아", 1.0),
    "우유": (r"라떼|밀크|우유|쉐이크|크림|카푸치노|플랫화이트|오트|아인슈페너|마끼아또|마키아또|요거|빽스치노|프라페", 1.0),
    "탄산": (r"에이드|소다|콕|토닉|탄산|스파클링|모히또|사이다|콜라", 1.0),
}
KIND_RULES = [("블렌디드", r"프라페|스무디|쉐이크|빽스치노|아이스크림"), ("에이드·주스", r"에이드|주스|소다|콕|모히또|식혜|아이스티|아샷추"),
              ("차", r"티$|티 |차$|블랙티|허브|캐모마일|페퍼민트|녹차|홍차|얼그레이|루이보스|히비스커스"),
              ("커피", r"에스프레소|아메리카노|리카노|콜드브루|커피|카푸치노|마끼아또|마키아또|모카|아인슈페너|플랫화이트|롱블랙|카페라떼|바닐라라떼|돌체|라떼"),
              ("논커피 라떼", r"라떼|밀크")]


def taste_vec(r):
    name = r["menu_name"]
    v = []
    for d in DIMS:
        pat, w = KW[d]
        hits = len(re.findall(pat, name))
        x = min(1.0, hits * 0.6 * w)
        if d == "커피 진함" and r.get("caffeine"):
            x = max(x, min(1.0, r["caffeine"] / 250))
        if d == "단맛" and r.get("kcal_n"):
            x = max(x, min(1.0, max(0.0, (r["kcal_n"] - 60) / 350)))
        if d == "커피 진함" and re.search(r"디카페인", name):
            x *= 0.7
        v.append(round(x, 3))
    return v


def kind_of(name):
    for k, pat in KIND_RULES:
        if re.search(pat, name):
            if k == "논커피 라떼" or (k == "커피" and re.search(r"고구마|곡물|초코|딸기|녹차|말차|밀크티|흑임자|미숫", name) and not re.search(r"커피|에스프레소|모카|카페", name)):
                return "논커피 라떼"
            return k
    return "기타"


def norm(name):
    return re.sub(r"\s|\(.*?\)|빽사이즈|왕|메가|빅포즈|대용량|디카페인", "", name)


@st.cache_data(ttl=3600, show_spinner=False)
def build():
    rows = load_menus()
    seen, items = set(), []
    for r in rows:
        key = (r["brand"], r["menu_name"], r.get("variant", ""))
        if key in seen:
            continue
        seen.add(key)
        kind = kind_of(r["menu_name"])
        if kind == "커피" and r.get("caffeine") == 0 and not re.search(r"디카페인", r["menu_name"]):
            kind = "논커피 라떼"   # 카페인 0인 '라떼'(율무·고구마·밤 등)는 논커피
        if r.get("price"):
            r = {**r, "price": int(r["price"])}
        items.append({**r, "vec": taste_vec(r), "kind": kind, "norm": norm(r["menu_name"])})
    return items


ITEMS = build()
if not ITEMS:
    st.info("아직 메뉴 정보가 모이지 않았어요.")
    st.stop()

# ---------------- 내 취향 점수 (주소에 기억) ----------------
qp = st.query_params
if "w" not in st.session_state:
    try:
        st.session_state.w = [float(x) for x in qp.get("tw", "").split(",")] if qp.get("tw") else [0.0] * 6
        assert len(st.session_state.w) == 6
    except Exception:
        st.session_state.w = [0.0] * 6
    st.session_state.rounds = 0
LEVELS = {-2: "싫어요", -1: "별로", 0: "상관없음", 1: "좋아요", 2: "최고!"}

left, right = st.columns([1.15, 1])
with left:
    with st.container(border=True):
        st.markdown("#### 👅 내 입맛 설정")
        st.caption("맛마다 얼마나 좋아하는지 골라요. 아래 밸런스 게임을 하면 자동으로 조정돼요.")
        new_w = []
        cols = st.columns(2)
        for i, d in enumerate(DIMS):
            with cols[i % 2]:
                val = st.select_slider(f"{ICON[d]} {d}", options=list(LEVELS), value=int(max(-2, min(2, round(st.session_state.w[i])))),
                                       format_func=lambda v: LEVELS[v], key=f"s{d}{st.session_state.rounds}")
                # 슬라이더를 직접 움직이면 그 값으로, 아니면 게임에서 배운 소수점 값 유지
                new_w.append(float(val) if val != round(st.session_state.w[i]) else st.session_state.w[i])
        st.session_state.w = new_w
    with st.container(border=True):
        st.markdown("#### 🎛️ 조건")
        a, b = st.columns(2)
        temp = a.segmented_control("온도", ["상관없음", "ICE", "HOT"], default="상관없음") or "상관없음"
        caf = b.segmented_control("카페인", ["상관없음", "많이", "조금", "없이"], default="상관없음") or "상관없음"
        kinds_all = ["커피", "논커피 라떼", "차", "에이드·주스", "블렌디드"]
        kinds = st.pills("종류", kinds_all, selection_mode="multi", default=kinds_all)
        prices = [r["price"] for r in ITEMS if r.get("price")]
        budget = st.slider("💰 예산 (이하)", 1500, int(max(prices or [7000]) // 500 * 500 + 500), 5000, step=500, format="%d원")
        c, d_ = st.columns(2)
        kcal_cap = c.select_slider("🔥 열량", [150, 250, 350, 500, 9999], value=9999,
                                   format_func=lambda v: "상관없음" if v == 9999 else f"{v}kcal 이하")
        no_milk = d_.toggle("🥛 우유 빼기 (유당 불편)", value=False)
        brands = st.pills("브랜드", list(BRAND_COLORS), selection_mode="multi", default=list(BRAND_COLORS))

w = st.session_state.w
qp["tw"] = ",".join(f"{x:.2f}" for x in w)


def ok(r):
    v = r.get("variant", "")
    if temp == "ICE" and v == "HOT":
        return False
    if temp == "HOT" and (v == "ICE" or r["kind"] in ("블렌디드", "에이드·주스")):
        return False
    c_ = r.get("caffeine")
    if caf == "없이" and (c_ or 0) > 15:
        return False
    if caf == "많이" and (c_ or 0) < 100:
        return False
    if caf == "조금" and not (c_ is not None and 0 < c_ <= 100):
        return False
    if kinds and r["kind"] not in kinds and r["kind"] != "기타":
        return False
    if r.get("price") and r["price"] > budget:
        return False
    if kcal_cap < 9999 and r.get("kcal_n") and r["kcal_n"] > kcal_cap:
        return False
    if no_milk and r["vec"][4] > 0.3 and "오트" not in r["menu_name"]:
        return False
    return r["brand"] in (brands or list(BRAND_COLORS))


def score(r):
    s = sum(wi * xi for wi, xi in zip(w, r["vec"]))
    base = sum(abs(wi) for wi in w) or 1
    return s / base   # -1 ~ 1


def why(r):
    out = []
    for i in sorted(range(6), key=lambda i: -w[i] * r["vec"][i]):
        if w[i] > 0.3 and r["vec"][i] > 0.3:
            out.append(f"{ICON[DIMS[i]]} {DIMS[i]}")
    for i in range(6):
        if w[i] < -0.3 and r["vec"][i] < 0.15:
            out.append(f"🚫 {DIMS[i]} 없음")
    return out[:3]


pool = [r for r in ITEMS if ok(r)]

with right:
    with st.container(border=True):
        st.markdown("#### 🧠 AI가 보는 내 취향")
        prof = pd.DataFrame({"맛": DIMS, "좋아하는 정도": [round(x, 2) for x in w]}).set_index("맛")
        import altair as alt
        _p = prof.reset_index()
        st.altair_chart(alt.Chart(_p).mark_bar(cornerRadius=6).encode(
            y=alt.Y("맛:N", sort=DIMS, title=None), x=alt.X("좋아하는 정도:Q", title="좋아하는 정도 (-2 싫어요 ~ 2 최고)", scale=alt.Scale(domain=[-2, 2])),
            color=alt.condition("datum['좋아하는 정도'] >= 0", alt.value("#c8742f"), alt.value("#9aa7b4")),
            tooltip=["맛", "좋아하는 정도"]).properties(height=230), use_container_width=True)
        top = [DIMS[i] for i in sorted(range(6), key=lambda i: -w[i]) if w[i] > 0.4][:2]
        bad = [DIMS[i] for i in range(6) if w[i] < -0.4]
        if top or bad:
            st.markdown("**한 줄 요약:** " + (" · ".join(top) + " 좋아하는 " if top else "") + ("(" + "·".join(bad) + " 싫어함)" if bad else "") + " 입맛")
        st.caption(f"밸런스 게임 {st.session_state.rounds}판 반영 · 이 주소를 즐겨찾기하면 취향이 기억돼요")

    # ---------------- 밸런스 게임: 둘 중 하나 → 학습 ----------------
    with st.container(border=True):
        st.markdown("#### ⚖️ 밸런스 게임으로 취향 학습")
        st.caption("더 끌리는 쪽을 누르세요. 고른 메뉴의 맛 쪽으로 내 취향 점수가 움직여요.")
        cand = pool if len(pool) >= 2 else ITEMS

        def new_pair():
            rng = random.Random()
            best = None
            for _ in range(40):   # 맛이 최대한 다른 두 메뉴를 고름 → 한 번 고를 때 배우는 게 많음
                a_, b_ = rng.sample(cand, 2)
                if a_["norm"] == b_["norm"]:
                    continue
                gap = sum(abs(x - y) for x, y in zip(a_["vec"], b_["vec"]))
                if best is None or gap > best[0]:
                    best = (gap, a_, b_)
            return (best[1], best[2]) if best else tuple(rng.sample(cand, 2))

        if "pair" not in st.session_state:
            st.session_state.pair = new_pair()
        pa, pb = st.session_state.pair
        g1, g2 = st.columns(2)
        for col, me, other in ((g1, pa, pb), (g2, pb, pa)):
            with col:
                p = photo_path(me["brand"], me["menu_name"], me.get("variant", ""))
                if p:
                    st.image(str(p), use_container_width=True)
                st.markdown(f"<span style='color:{BRAND_COLORS.get(me['brand'], '#6F4E37')};font-weight:800'>{me['brand']}</span><br><b>{label(me)}</b>",
                            unsafe_allow_html=True)
                if st.button("이거! 👆", key=f"pick{me['brand']}{me['menu_name']}{me.get('variant','')}", use_container_width=True):
                    lr = 0.9 / (1 + st.session_state.rounds * 0.08)
                    st.session_state.w = [max(-2.0, min(2.0, wi + lr * (x - y))) for wi, x, y in zip(w, me["vec"], other["vec"])]
                    st.session_state.rounds += 1
                    st.session_state.pair = new_pair()
                    st.rerun()
        x1, x2 = st.columns(2)
        if x1.button("🔄 다른 문제", use_container_width=True):
            st.session_state.pair = new_pair()
            st.rerun()
        if x2.button("🧹 취향 초기화", use_container_width=True):
            st.session_state.w = [0.0] * 6
            st.session_state.rounds = 0
            st.rerun()

# ---------------- 결과 ----------------
st.markdown("### ☕ 나에게 맞는 메뉴")
if not pool:
    st.warning("조건에 맞는 메뉴가 없어요. 예산이나 조건을 조금 풀어보세요.")
    st.stop()
if all(abs(x) < 0.05 for x in w):
    st.info("👆 입맛을 고르거나 밸런스 게임을 몇 판 하면 추천이 훨씬 정확해져요. 지금은 조건에 맞는 메뉴를 싼 순서로 보여줘요.")

ranked = sorted(pool, key=lambda r: (-score(r), r.get("price") or 99999))
picks, seen_norm, per_brand = [], set(), {}
for r in ranked:   # 같은 메뉴 중복 없이, 브랜드 골고루
    if r["norm"] in seen_norm or per_brand.get(r["brand"], 0) >= 3:
        continue
    seen_norm.add(r["norm"])
    per_brand[r["brand"]] = per_brand.get(r["brand"], 0) + 1
    picks.append(r)
    if len(picks) == 6:
        break

by_norm = {}
for r in ITEMS:
    if r.get("price"):
        by_norm.setdefault(r["norm"], {}).setdefault(r["brand"], int(r["price"]))

cols = st.columns(3)
for i, r in enumerate(picks):
    with cols[i % 3]:
        match = int(round(60 + 39 * max(-1, min(1, score(r)))))
        menu_card(st, r, extra=r["kind"])
        st.progress(match / 100, text=f"취향 일치도 {match}%")
        reasons = why(r)
        if reasons:
            st.markdown(" ".join(f"<span style='display:inline-block;font-size:12px;font-weight:700;padding:2px 8px;border-radius:999px;"
                                 f"background:#ffe7c7;color:#8a4a1f;margin:2px 4px 0 0'>{x}</span>" for x in reasons),
                        unsafe_allow_html=True)
        others = {b: p for b, p in by_norm.get(r["norm"], {}).items() if b != r["brand"]}
        if others and r.get("price"):
            cheap = min(others.items(), key=lambda x: x[1])
            diff = r["price"] - cheap[1]
            if diff > 0:
                st.caption(f"💸 같은 메뉴가 {cheap[0]}에선 {cheap[1]:,}원 ({diff:,}원 더 싸요)")
            else:
                st.caption("💸 세 브랜드 중 이 메뉴는 여기가 제일 싸거나 같아요")

# 의외의 발견: 내가 안 고른 종류 중 취향 점수 높은 것
others_pool = [r for r in ITEMS if r["kind"] not in (kinds or []) and r["brand"] in (brands or list(BRAND_COLORS)) and r["norm"] not in seen_norm]
if others_pool and kinds and len(kinds) < 5 and any(abs(x) > 0.3 for x in w):
    sp = max(others_pool, key=score)
    st.markdown(f"#### 🎁 의외의 발견 — 평소 안 고르는 **{sp['kind']}** 중에 입맛에 맞는 메뉴")
    c = st.columns(3)[0]
    with c:
        menu_card(st, sp, extra=f"취향 일치도 {int(round(60 + 39 * max(-1, min(1, score(sp)))))}%")

with st.expander("🔍 이 추천은 어떻게 계산되나요?"):
    st.markdown(
        "1. 세 브랜드 공식 사이트 메뉴 이름·카페인·열량에서 **맛 특징 6가지**를 0~1로 뽑아요. "
        "(예: ‘자몽에이드’ → 상큼함·탄산 높음, ‘아메리카노’ → 커피 진함 높음)\n"
        "2. 내 취향 점수(-2~2)와 메뉴 맛 특징을 곱해서 더한 값으로 **일치도**를 계산해요.\n"
        "3. 밸런스 게임에서 A를 고르면 ‘A의 맛 − B의 맛’ 방향으로 취향 점수를 조금씩 옮겨요. "
        "판이 쌓일수록 움직이는 폭이 줄어들어 점점 안정돼요. (간단한 **선호 학습** 방식)\n"
        "4. 온도·카페인·예산·열량·우유 조건으로 거르고, 같은 메뉴는 한 번만, 브랜드는 골고루 보여줘요."
    )
