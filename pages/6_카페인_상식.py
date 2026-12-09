"""💡 음료 건강 상식: 카드로 보는 카페인·당 기준 + 내 음료로 계산 + OX 퀴즈."""
import json
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="음료 건강 상식", page_icon="💡", layout="wide")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402
from menudata import label, load_menus, menu_card  # noqa: E402

theme.page("💡", "음료 건강 상식", "카드를 눌러 뒤집어 보세요 · 하루 카페인·당 기준을 알고 마시면 더 맛있어요", scene="spark")

DAY_CAF = 400      # 식약처: 성인 하루 카페인 최대 섭취 권고량 (mg)
ONE_SHOT = 200     # EFSA: 한 번에 200mg까지는 건강한 성인에게 안전한 수준
SUGAR_G = 50       # WHO: 첨가당은 하루 열량의 10% 미만 (2,000kcal 기준 약 50g)

menus = [r for r in load_menus() if r.get("caffeine") is not None]
top = sorted(menus, key=lambda r: -r["caffeine"])
strongest = top[0] if top else None
decaf_all = [r for r in menus if "디카페인" in r["menu_name"]]
decaf = sorted([r for r in decaf_all if "리카노" in r["menu_name"] or "아메리카노" in r["menu_name"]], key=lambda r: -r["caffeine"])
deca = decaf[0] if decaf else None              # 디카페인 아메리카노 중 가장 높은 것
deca_max = max(decaf_all, key=lambda r: r["caffeine"]) if decaf_all else None   # 초코·홍차가 들어간 디카페인 메뉴

# 카드: (앞면 아이콘, 앞면 제목, 앞면 큰 숫자, 뒷면 설명, 출처)
cards = [
    ("☕", "성인 하루 카페인", f"{DAY_CAF}mg", "하루에 이만큼까지가 권고 최대치예요. 아메리카노 보통 사이즈 3~4잔 정도예요.", "식품의약품안전처"),
    ("⚡", "한 번에 마시는 양", f"{ONE_SHOT}mg", "한 번에 200mg까지는 건강한 성인에게 괜찮다고 봐요. 큰 사이즈 한 잔이 이걸 넘기도 해요!", "유럽식품안전청(EFSA)"),
    ("🎒", "청소년은?", "체중 1kg당 2.5mg", "몸무게 50kg이면 하루 125mg 이하예요. 성인 기준이랑 꽤 달라요.", "식품의약품안전처"),
    ("⏳", "카페인이 반으로 줄기까지", "약 5시간", "오후 3시에 마신 커피는 밤 8시에도 절반이 남아 있어요. 잠이 중요하면 오후엔 줄이기!", "평균값 · 사람마다 차이 큼"),
    ("🍬", "하루 첨가당", f"{SUGAR_G}g 미만", "하루 열량의 10% 미만(2,000kcal 기준 약 50g), 25g이면 더 좋아요. 각설탕(약 3g)으로 16개쯤이에요.", "세계보건기구(WHO)"),
    ("🫗", "디카페인 = 카페인 0?", f"최대 {deca['caffeine']:.0f}mg" if deca else "0이 아님",
     (f"{deca['brand']} {deca['menu_name']}에도 {deca['caffeine']:.1f}mg 있어요. " if deca else "")
     + "원두 카페인을 90% 이상 뺀 거라 조금은 남아요."
     + (f" 초코칩·홍차가 들어가면 디카페인이어도 {deca_max['caffeine']:.0f}mg까지 올라가요!" if deca_max and deca_max["caffeine"] > 30 else ""),
     "식약처 표시 기준 · 공식 메뉴 데이터"),
]
if strongest:
    over = strongest["caffeine"] >= DAY_CAF
    cards.insert(2, ("😲", "우리 데이터 카페인 1등", f"{strongest['caffeine']:.0f}mg",
                     f"{strongest['brand']} {label(strongest)}! 하루 권고량의 {strongest['caffeine'] / DAY_CAF * 100:.0f}%"
                     + ("로, 한 잔만으로 하루치를 넘어요." if over else "예요."), "세 브랜드 공식 사이트"))
cards.append(("💧", "커피 마시면 탈수?", "적당히는 OK", "하루 몇 잔 정도의 커피는 수분 섭취로도 쳐줘요. 그래도 물은 따로 챙기는 게 좋아요.", "여러 연구 정리"))

QUIZ = [
    ("아이스 아메리카노는 핫 아메리카노보다 카페인이 적다.", False, "온도는 상관없어요. 샷 수가 같으면 카페인도 거의 같아요."),
    ("디카페인 커피에도 카페인이 조금 들어 있다.", True, "맞아요! 우리 데이터에서도 디카페인 아메리카노에 1~12mg 정도 있어요."),
    ("성인 하루 카페인 권고 최대치는 400mg이다.", True, "식약처 기준이에요. 큰 사이즈 커피 한 잔이 300mg을 넘기도 해요."),
    ("오후 3시에 마신 커피 카페인은 밤 9시면 거의 다 사라진다.", False, "반감기가 약 5시간이라 6시간 뒤에도 절반 가까이 남아 있어요."),
    ("첨가당은 하루 50g 미만으로 먹는 게 좋다.", True, "WHO 권고예요. 달달한 라떼·프라페 한 잔에 30g이 넘는 경우도 많아요."),
]

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;background:transparent;padding:6px 4px 20px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px}
.card{height:200px;perspective:900px;cursor:pointer;animation:pop .6s cubic-bezier(.2,1.4,.4,1) both}
@keyframes pop{from{opacity:0;transform:translateY(24px) scale(.9)}}
.in{position:relative;width:100%;height:100%;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.2,.8,.2,1)}
.card.flip .in{transform:rotateY(180deg)}
.card:hover .in{box-shadow:none}
.f,.b{position:absolute;inset:0;border-radius:22px;backface-visibility:hidden;-webkit-backface-visibility:hidden;padding:18px;display:flex;flex-direction:column}
.f{background:linear-gradient(150deg,#4a2a17,#2a160b);color:#fff8ef;box-shadow:0 18px 34px -18px #2a160bcc;justify-content:space-between;overflow:hidden}
.f::after{content:"";position:absolute;right:-30px;top:-30px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,#ffb36b55,transparent 70%)}
.f .ic{font-size:34px}.f .t{font-size:14px;opacity:.85;font-weight:700}
.f .n{font-size:30px;font-weight:900;letter-spacing:-1px;background:linear-gradient(90deg,#fff8ef,#ffd59a,#ff9f68);-webkit-background-clip:text;background-clip:text;color:transparent}
.f .tap{font-size:11px;opacity:.55}
.b{transform:rotateY(180deg);background:rgba(255,252,246,.95);border:1px solid #fff;color:#3E2723;box-shadow:0 18px 34px -18px #3e2723aa;justify-content:center;gap:10px}
.b p{font-size:14.5px;line-height:1.55;font-weight:600}.b small{font-size:11px;color:#8a6a55}
h3{margin:28px 4px 12px;color:#3E2723;font-size:20px}
.quiz{background:rgba(255,252,246,.8);border:1px solid #fff;border-radius:24px;padding:22px;box-shadow:0 18px 34px -20px #3e2723}
.q{font-size:18px;font-weight:800;color:#3E2723;min-height:54px}
.ox{display:flex;gap:14px;margin:14px 0}
.ox button{flex:1;font-size:34px;font-weight:900;padding:12px;border-radius:20px;border:0;cursor:pointer;color:#fff;transition:transform .12s}
.ox button:active{transform:scale(.94)}
.o{background:linear-gradient(135deg,#4fb37a,#2f8a5a);box-shadow:0 5px 0 #23684a}.x{background:linear-gradient(135deg,#e2762f,#b9531c);box-shadow:0 5px 0 #8a3c12}
.res{min-height:48px;font-size:15px;font-weight:700;color:#3E2723;line-height:1.5}
.bar{height:8px;background:#f0e2cf;border-radius:8px;overflow:hidden;margin-bottom:12px}.bar i{display:block;height:100%;background:linear-gradient(90deg,#ffd59a,#e2762f);transition:width .4s}
.next{margin-top:8px;border:0;border-radius:999px;padding:10px 22px;font-weight:900;background:#6F4E37;color:#fff8ef;cursor:pointer;display:none}
.shake{animation:sh .35s}@keyframes sh{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
</style></head><body>
<div class="grid" id="grid"></div>
<h3>🧠 OX 상식 퀴즈</h3>
<div class="quiz" id="quiz"><div class="bar"><i id="bar"></i></div><div class="q" id="q"></div>
 <div class="ox"><button class="o" id="bo">O</button><button class="x" id="bx">X</button></div>
 <div class="res" id="res"></div><button class="next" id="next">다음 문제 →</button></div>
<script>
const CARDS=__CARDS__, QUIZ=__QUIZ__;
const g=document.getElementById('grid');
CARDS.forEach((c,i)=>{const d=document.createElement('div');d.className='card';d.style.animationDelay=(i*.07)+'s';
 d.innerHTML=`<div class="in"><div class="f"><div class="ic">${c[0]}</div><div><div class="t">${c[1]}</div><div class="n">${c[2]}</div></div><div class="tap">눌러서 뒤집기 ↻</div></div>
 <div class="b"><p>${c[3]}</p><small>출처: ${c[4]}</small></div></div>`;
 d.onclick=()=>d.classList.toggle('flip');
 d.onmousemove=e=>{if(d.classList.contains('flip'))return;const r=d.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
   d.querySelector('.in').style.transform=`rotateY(${x*14}deg) rotateX(${-y*14}deg)`};
 d.onmouseleave=()=>{d.querySelector('.in').style.transform=''};
 d.addEventListener('click',()=>{d.querySelector('.in').style.transform=''});
 g.appendChild(d)});
let qi=0,score=0,answered=false;const Q=document.getElementById('q'),R=document.getElementById('res'),N=document.getElementById('next'),B=document.getElementById('bar');
function show(){answered=false;N.style.display='none';R.textContent='';B.style.width=(qi/QUIZ.length*100)+'%';
 if(qi>=QUIZ.length){Q.textContent=`🎉 ${QUIZ.length}문제 중 ${score}개 맞혔어요!`;R.textContent=score===QUIZ.length?'음료 상식 만렙 ☕👑':'카드를 다시 뒤집어 보고 한 번 더 도전!';
   N.textContent='처음부터 다시';N.style.display='inline-block';return}
 Q.textContent=`Q${qi+1}. ${QUIZ[qi][0]}`}
function ans(v){if(answered||qi>=QUIZ.length)return;answered=true;const ok=v===QUIZ[qi][1];if(ok)score++;
 R.innerHTML=(ok?'⭕ 정답! ':'❌ 아쉬워요! ')+QUIZ[qi][2];if(!ok){const z=document.getElementById('quiz');z.classList.remove('shake');void z.offsetWidth;z.classList.add('shake')}
 N.textContent=qi===QUIZ.length-1?'결과 보기':'다음 문제 →';N.style.display='inline-block'}
document.getElementById('bo').onclick=()=>ans(true);document.getElementById('bx').onclick=()=>ans(false);
N.onclick=()=>{if(qi>=QUIZ.length){qi=0;score=0}else qi++;show()};show();
</script></body></html>"""

rows = (len(cards) + 3) // 4
components.html(HTML.replace("__CARDS__", json.dumps(cards, ensure_ascii=False)).replace("__QUIZ__", json.dumps(QUIZ, ensure_ascii=False)),
                height=220 * rows + 420, scrolling=False)

# ---------- 내 음료로 계산해 보기 ----------
st.markdown("### 🧮 내 음료는 하루 기준의 몇 %?")
if menus:
    names = {f"{r['brand']} · {label(r)}": r for r in sorted(menus, key=lambda r: (r["brand"], r["menu_name"]))}
    pick = st.multiselect("오늘 마셨거나 마실 음료를 골라 보세요", list(names), max_selections=6,
                          placeholder="예: 메가MGC커피 · 메가리카노 (ICE)")
    total = sum(names[p]["caffeine"] for p in pick)
    kcal = sum(names[p].get("kcal_n") or 0 for p in pick)
    a, b, c = st.columns(3)
    a.metric("☕ 카페인 합계", f"{total:.0f}mg", f"하루 권고의 {total / DAY_CAF * 100:.0f}%", delta_color="off")
    b.metric("⚡ 가장 센 한 잔", f"{max([names[p]['caffeine'] for p in pick] or [0]):.0f}mg", f"한 번 기준 {ONE_SHOT}mg", delta_color="off")
    c.metric("🔥 열량 합계", f"{kcal:.0f}kcal", "열량 정보 있는 메뉴만", delta_color="off")
    st.progress(min(1.0, total / DAY_CAF), text=f"하루 카페인 {total:.0f} / {DAY_CAF}mg")
    if total > DAY_CAF:
        st.error("하루 권고량을 넘었어요. 남은 시간엔 물이나 디카페인·카페인 없는 음료로 바꿔 보세요.")
    elif any(names[p]["caffeine"] > ONE_SHOT for p in pick):
        st.warning("한 잔에 200mg이 넘는 음료가 있어요. 천천히 나눠 마시면 더 편해요.")
    elif pick:
        st.success(f"아직 여유 있어요! 하루 기준까지 {DAY_CAF - total:.0f}mg 남았어요.")
    st.caption("카페인·열량은 세 브랜드 공식 사이트 값이에요. 당류는 공식 정보가 모이지 않아 아직 계산하지 않아요.")
