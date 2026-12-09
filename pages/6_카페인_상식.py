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

theme.page("💡", "음료 건강 상식", "O·X를 고르면 카드가 뒤집히며 정답과 설명이 나와요", scene="spark")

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

sd = strongest
# 퀴즈 카드: (이모지, 질문, 정답 O=True, 한 줄 해설, 자세한 설명, 출처)
CARDS = [
    ("☕", "성인 하루 카페인 권고 최대치는 400mg이다.", True,
     "맞아요! 아메리카노 보통 사이즈 3~4잔 정도예요.",
     "식약처는 성인 하루 카페인 섭취를 400mg 이하로 권고해요. 넘으면 두근거림, 불안, 불면, 속 쓰림 같은 증상이 생길 수 있어요. "
     "커피뿐 아니라 차·초콜릿·에너지음료의 카페인도 다 더해서 계산해야 해요.", "식품의약품안전처"),
    ("😲", "세 브랜드 커피 중 한 잔에 400mg을 넘는 메뉴는 없다.", False,
     (f"있어요! {sd['brand']} {label(sd)}이(가) {sd['caffeine']:.0f}mg이에요." if sd else "큰 사이즈 커피는 넘기도 해요."),
     (f"우리 앱이 공식 사이트에서 모은 메뉴 중 카페인 1등은 {sd['brand']} {label(sd)}로, 하루 권고량의 "
      f"{sd['caffeine'] / DAY_CAF * 100:.0f}%예요. " if sd else "")
     + "유럽식품안전청(EFSA)은 한 번에 200mg까지를 건강한 성인에게 안전한 수준으로 봐요. 큰 사이즈는 나눠 마시거나 반만 마시는 게 좋아요.",
     "세 브랜드 공식 사이트 · EFSA"),
    ("🧊", "아이스 아메리카노는 핫 아메리카노보다 카페인이 적다.", False,
     "온도와는 상관없어요. 샷 수가 같으면 카페인도 거의 같아요.",
     "카페인 양은 에스프레소 샷 수와 원두 양으로 정해져요. 아이스는 얼음 때문에 묽게 느껴질 뿐이에요. "
     "오히려 아이스 메뉴가 컵이 커서 샷이 더 들어가는 경우도 있어요.", "공식 메뉴 데이터"),
    ("🫗", "디카페인 커피는 카페인이 0mg이다.", False,
     (f"조금 있어요. {deca['brand']} {deca['menu_name']}에도 {deca['caffeine']:.1f}mg!" if deca else "조금은 남아 있어요."),
     "국내에선 원두의 카페인을 90% 이상 없애면 ‘디카페인’이라고 쓸 수 있어서 아주 조금은 남아요."
     + (f" 그리고 초코칩·홍차가 들어간 메뉴는 디카페인이어도 카페인이 올라가요. ({deca_max['brand']} {deca_max['menu_name']}: {deca_max['caffeine']:.0f}mg)"
        if deca_max and deca_max["caffeine"] > 30 else ""), "식약처 표시 기준 · 공식 메뉴 데이터"),
    ("⏳", "오후 3시에 마신 커피 카페인은 밤 9시면 거의 다 사라진다.", False,
     "카페인은 약 5시간마다 절반씩 줄어서, 밤 9시에도 40% 넘게 남아 있어요.",
     "몸이 카페인을 절반으로 줄이는 데 걸리는 시간(반감기)은 평균 약 5시간이고, 사람마다 2~10시간까지 차이가 나요. "
     "잠이 예민하다면 오후 2~3시 이후엔 디카페인이나 카페인 없는 음료가 좋아요. ‘오늘 밤 잠 계산기’에서 직접 계산해 볼 수 있어요.",
     "평균값 · 개인차 큼"),
    ("🎒", "청소년도 성인과 똑같이 하루 400mg까지 괜찮다.", False,
     "청소년은 체중 1kg당 2.5mg이 기준이에요. 50kg이면 125mg!",
     "식약처는 어린이·청소년의 카페인 섭취를 체중 1kg당 하루 2.5mg 이하로 권고해요. "
     "큰 사이즈 커피 한 잔만으로도 넘을 수 있어서, 시험 기간 에너지음료+커피 조합은 특히 조심해야 해요.", "식품의약품안전처"),
    ("🍬", "음료·간식의 첨가당은 하루 50g 미만으로 먹는 게 좋다.", True,
     "맞아요! 각설탕(약 3g)으로 16개쯤이에요. 25g이면 더 좋아요.",
     "세계보건기구(WHO)는 첨가당을 하루 섭취 열량의 10% 미만(2,000kcal 기준 약 50g)으로, 가능하면 5%(약 25g)까지 줄이라고 권해요. "
     "시럽·연유·초코·카라멜이 들어간 라떼나 프라페는 한 잔에 30g이 넘기도 하니, ‘덜 달게’나 시럽 빼기를 활용해 보세요.",
     "세계보건기구(WHO)"),
    ("🍵", "녹차·홍차에도 카페인이 들어 있다.", True,
     "맞아요! 커피보다 적을 뿐, 차에도 카페인이 있어요.",
     "녹차·홍차·말차에는 카페인이 들어 있어요. 아이스티에 샷을 넣은 ‘아샷추’는 커피 카페인까지 더해져요. "
     "카페인이 전혀 없는 걸 원하면 캐모마일·루이보스 같은 허브티나 과일 음료를 고르세요.", "일반 상식"),
    ("💧", "커피를 마시면 마신 양보다 더 많이 탈수된다.", False,
     "적당히 마시면 커피도 수분 섭취로 쳐줘요. 그래도 물은 따로!",
     "카페인은 소변을 조금 늘리지만, 하루 몇 잔 정도의 커피는 마신 물의 양이 더 많아서 탈수를 일으키지 않는다는 연구가 많아요. "
     "다만 운동으로 땀을 많이 흘린 날엔 커피 대신 물이나 이온음료로 먼저 채우는 게 좋아요.", "여러 연구 정리"),
    ("🍫", "초코 음료에는 카페인이 전혀 없다.", False,
     "카카오에도 카페인이 있어서, 초코 음료에도 조금 들어 있어요.",
     "카카오에는 카페인과 비슷한 성분(테오브로민)과 카페인이 함께 들어 있어요. 양은 커피보다 훨씬 적지만, "
     "초코칩·모카처럼 커피와 초코가 섞인 메뉴는 생각보다 카페인이 높을 수 있어요.", "일반 상식"),
    ("⚡", "에너지음료 한 캔에는 카페인이 거의 없다.", False,
     "보통 한 캔에 60~160mg 정도 들어 있어요. 커피랑 같이 마시면 금방 넘쳐요.",
     "에너지음료는 카페인에 당까지 많은 경우가 많아요. 시험 기간에 커피+에너지음료를 같이 마시면 하루 권고량을 쉽게 넘으니 라벨의 ‘카페인 함량’을 꼭 확인하세요.",
     "제품 표시 정보 · 식약처"),
    ("🧃", "과일주스 100%는 설탕을 안 넣었으니 당 걱정이 없다.", False,
     "과일 자체의 당(과당)이 많아서 한 잔에 꽤 많은 당이 들어 있어요.",
     "착즙 주스는 섬유질이 빠지고 당만 농축되기 쉬워요. 과일은 통째로 먹는 게 더 좋고, 주스는 작은 컵으로 마시는 걸 추천해요.",
     "세계보건기구(WHO) · 일반 상식"),
    ("🥤", "제로 음료는 당이 없지만 단맛은 난다.", True,
     "맞아요! 설탕 대신 단맛을 내는 감미료를 써요.",
     "제로 음료는 아스파탐·수크랄로스 같은 감미료로 단맛을 내서 당과 열량이 거의 없어요. "
     "다만 단맛에 익숙해지면 다른 단 음식도 더 찾게 될 수 있으니 물과 번갈아 마시는 게 좋아요.", "일반 상식"),
    ("🍯", "시럽을 빼거나 반만 넣어도 맛은 크게 안 변하고 당은 확 줄일 수 있다.", True,
     "맞아요! 라떼 당의 큰 부분이 시럽이라, 빼기만 해도 효과가 커요.",
     "바닐라·카라멜·헤이즐넛 라떼의 단맛은 대부분 시럽에서 와요. 주문할 때 ‘시럽 반만’, ‘덜 달게’를 말하면 맛은 유지하면서 당을 크게 줄일 수 있어요.",
     "일반 상식"),
    ("🧋", "버블티의 타피오카 펄은 열량이 거의 없다.", False,
     "펄은 전분 덩어리라 열량이 꽤 높아요. 거의 밥 한 공기 느낌!",
     "타피오카 펄은 전분과 설탕 시럽으로 만들어서 펄만으로도 열량이 높아요. 밀크티 자체의 당까지 더해지면 간식보다 열량이 큰 한 잔이 될 수 있어요.",
     "일반 상식"),
    ("🥛", "우유 대신 오트(귀리) 우유를 고르면 유당 걱정이 줄어든다.", True,
     "맞아요! 오트 우유에는 유당이 없어요.",
     "우유를 마시면 배가 불편한 사람(유당불내증)은 오트·두유·아몬드 우유로 바꾸면 편할 수 있어요. 다만 단맛을 더한 제품도 있으니 ‘무가당’인지 확인해 보세요.",
     "일반 상식"),
    ("🌙", "디카페인도 밤에 여러 잔 마시면 카페인이 조금씩 쌓인다.", True,
     "맞아요! 한 잔은 적어도 여러 잔이면 더해져요.",
     "디카페인 한 잔은 몇 mg 수준이라 보통은 괜찮지만, 저녁에 여러 잔을 마시거나 초코·홍차가 들어간 디카페인 메뉴를 고르면 생각보다 쌓일 수 있어요.",
     "공식 메뉴 데이터"),
    ("😪", "카페인을 마시면 피로가 실제로 없어진다.", False,
     "피곤하다는 신호를 잠깐 가리는 거라, 피로는 그대로 남아 있어요.",
     "카페인은 졸음 신호(아데노신)가 뇌에 전달되는 걸 잠깐 막아요. 그래서 효과가 끝나면 쌓여 있던 피로가 한꺼번에 몰려올 수 있어요. 진짜 회복은 잠이에요.",
     "일반 상식"),
    ("🍽️", "빈속에 커피를 마시면 속이 쓰릴 수 있다.", True,
     "맞아요! 위가 예민한 사람은 빈속 커피가 부담될 수 있어요.",
     "커피는 위산 분비를 늘릴 수 있어서 위가 예민하면 빈속에 마실 때 속쓰림을 느끼기도 해요. 아침엔 빵이나 과일을 조금 먹고 마시면 편해요.",
     "일반 상식"),
    ("📏", "커피를 마시면 키가 안 큰다.", False,
     "키를 막는다는 근거는 없어요. 다만 청소년은 카페인 기준을 지키는 게 좋아요.",
     "커피가 키 성장을 막는다는 건 오래된 속설이에요. 하지만 카페인 때문에 잠을 못 자면 성장에 중요한 수면이 줄어들 수 있으니, 청소년은 체중 1kg당 2.5mg 기준을 지키세요.",
     "일반 상식 · 식약처"),
    ("☕", "에스프레소 한 샷은 같은 샷으로 만든 아메리카노보다 카페인이 많다.", False,
     "아메리카노는 에스프레소에 물만 더한 거라 카페인은 같아요.",
     "에스프레소가 진하게 느껴지는 건 양이 적어서예요. 같은 샷 수라면 아메리카노·라떼·에스프레소의 카페인은 거의 같아요. 샷 추가를 하면 그만큼 늘어나요.",
     "일반 상식"),
    ("🍫", "핫초코는 카페인 걱정은 적지만 당은 많은 경우가 많다.", True,
     "맞아요! 카페인은 조금이지만 단맛이 강한 음료예요.",
     "핫초코는 카카오 덕분에 카페인이 아주 조금 있고, 대신 초코 파우더·시럽 때문에 당이 많은 편이에요. 밤에 따뜻한 음료가 당기면 ‘덜 달게’로 주문해 보세요.",
     "일반 상식"),
    ("🏃", "운동한 날 단백질 음료를 마시면 근육 회복에 도움이 된다.", True,
     "맞아요! 운동 후 단백질은 근육 회복을 도와요.",
     "운동 후 단백질을 챙기면 근육이 회복되는 데 도움이 돼요. 우리 앱 ‘건강기반 추천’에서도 많이 걸은 날엔 빽다방 프로틴쉐이크를 보여줘요.",
     "일반 상식"),
    ("🧊", "아이스 음료를 마시면 몸에서 수분이 더 빨리 빠진다.", False,
     "온도와 수분 보충은 상관없어요. 시원하면 오히려 더 잘 마시게 돼요.",
     "차가운 음료든 따뜻한 음료든 수분은 똑같이 채워져요. 더운 날엔 시원한 물이 더 잘 넘어가서 수분 보충에 도움이 되기도 해요.",
     "일반 상식"),
    ("💧", "카페인 음료를 마실 땐 물도 같이 마시는 게 좋다.", True,
     "맞아요! 물 한 잔을 같이 마시면 속도 편하고 수분도 챙겨요.",
     "커피를 여러 잔 마시는 날엔 물을 따로 챙기면 두근거림이나 속쓰림을 줄이는 데 도움이 되고, 하루 수분도 채울 수 있어요.",
     "일반 상식"),
]

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;background:transparent;overflow:hidden}
.wrap{max-width:520px;margin:0 auto;padding:6px 10px 10px}
.top{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;color:#3E2723;font-weight:800;font-size:14px}
.dots{display:flex;gap:5px}.dots i{width:9px;height:9px;border-radius:50%;background:#e6d5bf;transition:.3s}
.dots i.ok{background:#3fa86f}.dots i.no{background:#e2762f}.dots i.cur{transform:scale(1.5);background:#6F4E37}
.stage{position:relative;height:520px;margin-bottom:46px;perspective:1200px}
.card{position:absolute;inset:0;transform-style:preserve-3d;transition:transform .8s cubic-bezier(.2,.8,.2,1),opacity .45s}
.card.flip{transform:rotateY(180deg)}
.card.out{transform:translateX(-120%) rotate(-12deg);opacity:0}
.card.in{animation:in .55s cubic-bezier(.2,1.2,.4,1) both}
@keyframes in{from{transform:translateX(110%) rotate(10deg);opacity:0}}
.side{position:absolute;inset:0;border-radius:30px;backface-visibility:hidden;-webkit-backface-visibility:hidden;padding:26px 24px;display:flex;flex-direction:column;overflow:hidden}
.front{background:#fffaf0;color:#3E2723;border:1px solid #f1e4cf;box-shadow:0 26px 50px -24px #3e2723aa}
.front .num{font-size:13px;font-weight:800;color:#a08673}
.front .emo{font-size:64px;margin:14px 0 6px;animation:bob 3s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-8px) rotate(-4deg)}}
.front .q{font-size:clamp(21px,5.2vw,26px);font-weight:900;line-height:1.38;letter-spacing:-.5px;flex:1}
.ox{display:flex;gap:14px}
.ox button{flex:1;font-size:40px;font-weight:900;padding:12px 0;border-radius:22px;border:0;cursor:pointer;color:#fff;transition:transform .12s}
.ox button:active{transform:translateY(4px)}
.o{background:linear-gradient(135deg,#4fb37a,#2f8a5a);box-shadow:0 6px 0 #1f6646}.x{background:linear-gradient(135deg,#e2762f,#b9531c);box-shadow:0 6px 0 #803410}
.back{transform:rotateY(180deg);background:#fffaf0;color:#3E2723;box-shadow:0 26px 50px -24px #3e2723aa;border:1px solid #f1e4cf}
.back.good{animation:flashG 2s ease both}.back.bad{animation:flashR 2s ease both}
@keyframes flashG{0%,58%{background:#16c25a;border-color:#16c25a}100%{background:#fffaf0}}
@keyframes flashR{0%,58%{background:#ff3b30;border-color:#ff3b30}100%{background:#fffaf0}}
.back>*{opacity:0}.back.good>*,.back.bad>*{animation:show .5s ease 1.5s both}
.back .flash{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:900;color:#fff;
 letter-spacing:-2px;pointer-events:none;opacity:0}
.back.good .flash,.back.bad .flash{animation:flashTxt 2s ease both}
@keyframes flashTxt{0%,12%{opacity:0;transform:scale(.6)}25%{opacity:1;transform:scale(1.1)}32%,58%{opacity:1;transform:scale(1)}72%,100%{opacity:0;transform:scale(1)}}
@keyframes show{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.verdict{font-size:22px;font-weight:900;align-self:flex-start}.verdict.ok{color:#13a84d}.verdict.no{color:#f0302a}
.bq{margin-top:8px;font-size:15px;font-weight:700;color:#5a4636;line-height:1.45;padding:10px 12px;background:#f6ecdc;border-radius:12px}
.ans{margin-top:8px;font-size:15px;font-weight:800;color:#8a6a55}.ans b{font-size:20px}
.short{margin-top:12px;font-size:17px;font-weight:800;line-height:1.5}
.more{margin-top:14px;border:0;background:#f3e6d4;color:#6F4E37;font-weight:800;border-radius:14px;padding:10px 14px;text-align:left;cursor:pointer;font-size:14px}
.detail{max-height:0;overflow:hidden;transition:max-height .45s ease;font-size:14.5px;line-height:1.65;color:#5a4636}
.detail.open{max-height:none;flex:1 1 auto;min-height:0;overflow:auto;margin-top:10px}
.src{margin-top:auto;padding-top:10px;font-size:11.5px;color:#a08673}
.next{margin-top:12px;border:0;border-radius:999px;padding:14px;font-size:16px;font-weight:900;background:linear-gradient(135deg,#8a5a3c,#6F4E37);color:#fff8ef;cursor:pointer;box-shadow:0 5px 0 #3a2618}
.end{position:absolute;inset:0;border-radius:30px;display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center;padding:26px;
 background:#fffaf0;border:1px solid #f1e4cf;color:#3E2723;box-shadow:0 26px 50px -24px #3e2723aa;animation:in .55s both}
.end .big{font-size:64px;font-weight:900;background:linear-gradient(90deg,#fff8ef,#ffd59a,#ff9f68);-webkit-background-clip:text;background-clip:text;color:transparent}
.end button{border:0;border-radius:999px;padding:14px 30px;font-size:16px;font-weight:900;background:linear-gradient(135deg,#8a5a3c,#6F4E37);color:#fff8ef;cursor:pointer}
.ghost{position:absolute;inset:0;border-radius:30px;background:#f3e8d6;border:1px solid #eadbc3;box-shadow:0 20px 40px -24px #3e2723}
.pbar{width:160px;height:8px;border-radius:8px;background:#e6d5bf;overflow:hidden}.pbar i{display:block;height:100%;background:linear-gradient(90deg,#ffd59a,#e2762f);transition:width .4s}
.end button+button{margin-top:-2px}
.hint{text-align:center;font-size:12px;color:#8a6a55;margin-top:10px}
</style></head><body><div class="wrap">
<div class="top"><span id="cnt"></span><div class="dots" id="dots"></div></div>
<div class="stage" id="stage"></div>
<div class="hint">O·X를 고르면 카드가 뒤집혀요 · 왼쪽으로 밀어서 넘기기 · 헷갈린 카드는 뒤에서 한 번 더 나와요</div>
</div>
<script>
// 단어장 앱처럼: 카드 더미에서 한 장씩 → O/X → 뒤집어서 정답·설명 → 넘기기. 틀린 카드는 뒤로 다시 섞여 나와요.
const C=__CARDS__;let queue,pos,first,score,retry;const stage=document.getElementById('stage');
function reset(list){queue=list||C.map((_,k)=>k).sort(()=>Math.random()-.5);pos=0;if(!list){first={};score=0}retry=new Set();render()}
function dots(){const done=Object.keys(first).length;
 document.getElementById('dots').innerHTML=`<div class="pbar"><i style="width:${done/C.length*100}%"></i></div>`;
 const left=queue.length-pos;document.getElementById('cnt').textContent=left>0?`남은 카드 ${left}장`:'완료';
 }
function render(){dots();stage.innerHTML='';
 if(pos>=queue.length){const wrong=C.map((_,k)=>k).filter(k=>first[k]===false);const e=document.createElement('div');e.className='end';e.style.display='flex';
  e.innerHTML=`<div style="font-size:24px;font-weight:900">카드를 다 봤어요</div><div style="font-size:15px;color:#8a6a55">음료 마실 때 참고해 보세요</div>
   ${wrong.length?`<button id="rw">헷갈렸던 카드 ${wrong.length}장 다시 보기</button>`:''}<button id="re" style="background:#f3e6d4;color:#6F4E37">처음부터 다시</button>`;
  stage.appendChild(e);document.getElementById('re').onclick=()=>reset();
  if(wrong.length)document.getElementById('rw').onclick=()=>reset(wrong);return}
 // 뒤에 쌓인 카드 더미
 const behind=Math.min(2,queue.length-pos-1);
 for(let k=behind;k>=1;k--){const g=document.createElement('div');g.className='ghost';g.style.transform=`translateY(${k*22}px) scale(${1-k*.05})`;g.style.opacity=1-k*.3;stage.appendChild(g)}
 const idx=queue[pos],c=C[idx],again=retry.has(idx),d=document.createElement('div');d.className='card in';
 d.innerHTML=`<div class="side front"><div class="num">${again?'다시 보는 카드':'Q'+(idx+1)}</div><div class="emo">${c[0]}</div><div class="q">${c[1]}</div>
   <div class="ox"><button class="o">O</button><button class="x">X</button></div></div>
  <div class="side back"><div class="flash"></div><div class="verdict"></div><div class="bq">${c[1]}</div><div class="ans">정답 <b>${c[2]?'O':'X'}</b></div><div class="short">${c[3]}</div>
   <button class="more">자세히 보기 ▾</button><div class="detail">${c[4]}</div><div class="src">출처: ${c[5]}</div>
   <button class="next">다음 카드 →</button></div>`;
 stage.appendChild(d);let answered=false;
 const pick=v=>{if(answered)return;answered=true;const ok=v===c[2];
   if(first[idx]===undefined){first[idx]=ok;if(ok)score++}
   if(!ok&&!retry.has(idx)){retry.add(idx);queue.push(idx)}      // 틀리면 맨 뒤에 다시 넣기
   const vd=d.querySelector('.verdict');vd.textContent=ok?'정답!':'오답!';vd.className='verdict '+(ok?'ok':'no');
   d.querySelector('.flash').textContent=ok?'정답!':'오답!';
   d.querySelector('.back').classList.add(ok?'good':'bad');
   d.classList.remove('in');d.classList.add('flip');
   if(pos===queue.length-1)d.querySelector('.next').textContent='결과 보기 🎉';dots()};
 d.querySelector('.o').onclick=()=>pick(true);d.querySelector('.x').onclick=()=>pick(false);
 const more=d.querySelector('.more'),det=d.querySelector('.detail');
 more.onclick=()=>{det.classList.toggle('open');more.textContent=det.classList.contains('open')?'접기 ▴':'자세히 보기 ▾'};
 const next=()=>{if(!answered)return;d.classList.add('out');setTimeout(()=>{pos++;render()},380)};
 d.querySelector('.next').onclick=next;
 let sx=null;d.addEventListener('pointerdown',e=>sx=e.clientX);d.addEventListener('pointerup',e=>{if(sx!==null&&sx-e.clientX>60)next();sx=null});
}
reset();
</script></body></html>"""

components.html(HTML.replace("__CARDS__", json.dumps(CARDS, ensure_ascii=False)), height=640, scrolling=False)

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
