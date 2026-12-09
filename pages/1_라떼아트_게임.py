import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="라떼아트 게임", page_icon="🎨", layout="centered")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402

theme.page("🎨", "라떼아트 카페", "손님 주문대로 라떼아트를 그려서 팁을 모아요 · 연습 모드도 있어요", scene="steam", height=170)

GAME = r"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;-webkit-touch-callout:none}
body{font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;background:transparent;color:#3E2723;overflow:hidden}
.wrap{max-width:470px;margin:0 auto;padding:4px 8px}
.screen{display:none;flex-direction:column;gap:12px}.screen.on{display:flex}
h2{font-size:22px;font-weight:900;text-align:center;margin-top:4px}
.sub{text-align:center;color:#8a6a55;font-size:14px;margin-top:-4px}
.big{border:0;border-radius:24px;padding:18px;text-align:left;cursor:pointer;display:flex;gap:14px;align-items:center;transition:transform .15s}
.big:active{transform:scale(.97)}
.big .e{font-size:42px}.big b{display:block;font-size:19px}.big small{font-size:13px;opacity:.85}
.big.main{background:linear-gradient(135deg,#8a5a3c,#5c3d28);color:#fff8ef;box-shadow:0 6px 0 #3a2618,0 18px 30px -16px #3a2618}
.big.sec{background:#fffaf0;border:2px solid #f1e4cf;color:#3E2723}
.lattes{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.latte{border:2px solid #f1e4cf;background:#fffaf0;border-radius:20px;padding:10px 4px;text-align:center;cursor:pointer}
.latte.sel{border-color:#6F4E37;box-shadow:0 12px 22px -14px #3e2723}
.latte .cupi{width:64px;height:64px;margin:0 auto 6px;border-radius:50%;border:6px solid #fff;box-shadow:0 6px 12px -6px #0005,inset 0 0 10px #0003}
.latte b{font-size:14px}
.goals{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.goal{border:2px solid #f1e4cf;background:#fffaf0;border-radius:16px;padding:8px 2px;text-align:center;cursor:pointer;font-size:13px;font-weight:800}
.goal.sel{border-color:#6F4E37;background:#f6ead8}.goal canvas{width:42px;height:42px;display:block;margin:0 auto 4px}
.btn{border:0;border-radius:999px;padding:14px;font-size:17px;font-weight:900;background:linear-gradient(135deg,#8a5a3c,#6F4E37);color:#fff8ef;cursor:pointer;box-shadow:0 5px 0 #3a2618}
.btn:active{transform:translateY(4px);box-shadow:0 1px 0 #3a2618}.btn.light{background:#f3e6d4;color:#6F4E37;box-shadow:0 5px 0 #d9c4a6}
.order{display:flex;gap:10px;align-items:center;background:#fffaf0;border:2px solid #f1e4cf;border-radius:20px;padding:10px 12px}
.counter{position:relative;height:132px;border-radius:22px;overflow:hidden;background:linear-gradient(180deg,#f7e7cf 0%,#f1dcc0 62%,#8a5a36 62%,#6f4527 100%)}
.counter .win{position:absolute;left:12px;top:10px;width:70px;height:48px;border-radius:10px;background:linear-gradient(160deg,#cfe8f5,#e9f5fb);border:4px solid #fff}
.guest{position:absolute;bottom:22px;left:26%;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;transition:transform .6s cubic-bezier(.2,1.2,.4,1),opacity .5s}
.guest.away{transform:translateX(160%);opacity:0}
.guest .head{font-size:56px;line-height:1;filter:drop-shadow(0 4px 4px #0003)}
.guest .body{width:66px;height:30px;border-radius:30px 30px 8px 8px;margin-top:-6px}
.guest.happy .head{animation:jump .5s ease 2}@keyframes jump{50%{transform:translateY(-12px)}}
.guest.sad .head{animation:shake .4s ease 2}@keyframes shake{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.say{position:absolute;right:10px;top:12px;max-width:56%;background:#fff;border-radius:16px;padding:8px 11px;font-size:13.5px;font-weight:800;line-height:1.35;box-shadow:0 6px 14px -8px #3e2723}
.say::after{content:"";position:absolute;left:-8px;top:22px;border:8px solid transparent;border-right-color:#fff;border-left:0}
.say canvas{width:34px;height:34px;vertical-align:middle;margin-left:4px}
.fx{position:absolute;font-size:22px;pointer-events:none;animation:up 1.4s ease-out forwards}@keyframes up{to{transform:translateY(-70px);opacity:0}}
.order .face{font-size:40px;animation:bob 2s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-4px)}}
.order .bub{flex:1;font-size:15px;font-weight:800;line-height:1.35}.order .bub small{display:block;font-size:12px;color:#8a6a55;font-weight:700}
.order canvas{width:48px;height:48px}
.hud{display:flex;justify-content:space-between;align-items:center;font-weight:900;font-size:14px;color:#6F4E37}
.timer{height:8px;border-radius:8px;background:#efe2cf;overflow:hidden}.timer i{display:block;height:100%;background:linear-gradient(90deg,#7fc77a,#e7b24a,#e0533d);transition:width .2s linear}
.stage{position:relative}
#cv{width:100%;aspect-ratio:1;display:block;touch-action:none;border-radius:22px}
.tools{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.tool{border:2px solid #f1e4cf;background:#fffaf0;border-radius:18px;padding:10px;text-align:center;cursor:pointer}
.tool b{display:block;font-size:16px}.tool small{font-size:11.5px;color:#8a6a55}.tool.sel{border-color:#6F4E37;background:#f6ead8}
.row{display:flex;gap:10px}.row>*{flex:1}
.milk{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:800;color:#8a6a55}
.milk span{min-width:42px;text-align:right;color:#6F4E37}
.milk .bar{flex:1;height:10px;border-radius:10px;background:#efe2cf;overflow:hidden}.milk .bar i{display:block;height:100%;width:100%;background:linear-gradient(90deg,#fff,#f0dfc2)}
.pop{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:8px;background:rgba(255,250,240,.93);border-radius:22px;text-align:center;padding:16px;animation:in .4s cubic-bezier(.2,1.3,.4,1)}
@keyframes in{from{transform:scale(.8);opacity:0}}
.pop .face{font-size:64px}.pop .sc{font-size:44px;font-weight:900;color:#6F4E37}.pop .st{font-size:28px;letter-spacing:6px;color:#e2a23b}.pop p{color:#8a6a55;font-size:14px;font-weight:700}
.tip{color:#2f8a5a;font-weight:900;font-size:18px}
.hint{text-align:center;font-size:12.5px;color:#8a6a55}
</style></head><body><div class="wrap">

<div class="screen on" id="sMode">
  <h2>☕ 라떼아트 카페</h2><div class="sub">오늘 하루 바리스타가 되어 보세요</div>
  <button class="big main" id="mGame"><span class="e">🧑‍🍳</span><span><b>영업 시작 (게임)</b><small>손님 5명의 주문을 시간 안에 그려서 팁을 모아요</small></span></button>
  <button class="big sec" id="mFree"><span class="e">🎨</span><span><b>연습 모드</b><small>라떼와 도안을 직접 골라 천천히 연습해요</small></span></button>
</div>

<div class="screen" id="sPick">
  <h2>어떤 라떼를 만들까요?</h2>
  <div class="lattes" id="lattes"></div>
  <h2 style="font-size:18px">무엇을 그릴까요?</h2>
  <div class="goals" id="goals"></div>
  <button class="btn" id="go">연습 시작 ☕</button>
  <button class="btn light" id="pickBack">← 처음으로</button>
</div>

<div class="screen" id="sPlay">
  <div class="hud" id="hud"><span id="hudL"></span><span id="hudR"></span></div>
  <div class="counter" id="order"><div class="win"></div><div class="guest away" id="guest"><div class="head" id="ghead"></div><div class="body" id="gbody"></div></div><div class="say" id="say"></div></div>
  <div class="timer" id="timerBox"><i id="timer"></i></div>
  <div class="milk">🥛 남은 우유 <div class="bar"><i id="milk"></i></div><span id="milkTxt">100%</span></div>
  <div class="stage"><canvas id="cv"></canvas><div class="pop" id="pop"></div></div>
  <div class="tools">
    <div class="tool sel" data-t="pour"><b>🥛 붓기</b><small>꾹 누르면 동그랗게 퍼져요</small></div>
    <div class="tool" data-t="cut"><b>〰️ 가르기</b><small>쭉 그으면 거품이 끌려가요</small></div>
    <div class="tool" data-t="draw"><b>✏️ 그리기</b><small>우유 거품으로 선을 그려요</small></div>
  </div>
  <div class="row"><button class="btn light" id="undo">↶ 다시 붓기</button><button class="btn" id="done">완성! 서빙하기</button></div>
  <div class="hint" id="hint"></div>
</div>

<div class="screen" id="sEnd"></div>
</div>
<script>
const $=id=>document.getElementById(id);
const LATTES={cafe:{name:'카페라떼',base:['#b07a45','#8e5427','#6a3914'],ring:'#c08a50',fleck:'rgba(70,30,8,.10)',edge:[214,170,120]},
 choco:{name:'초코라떼',base:['#8c5a43','#6d3f2d','#4e291b'],ring:'#9a6a50',fleck:'rgba(40,15,8,.10)',edge:[196,150,120]},
 matcha:{name:'말차라떼',base:['#a8b870','#8a9d52','#6b7f3a'],ring:'#b6c47e',fleck:'rgba(50,70,20,.08)',edge:[214,222,176]}};
const GOALS={heart:'하트',tulip:'튤립',rosetta:'로제타',free:'자유'};
const TIPS={heart:'가운데 꾹 → 동그랗게 커지면 가르기로 위→아래 쭉',tulip:'아래·가운데·위에 동그라미 3번 → 가르기로 세로 쭉',rosetta:'붓기로 아래→위 좌우로 흔들며 올라가기 → 가르기로 세로 쭉',free:'마음대로 그려 보세요!'};
const CUST=[['👩','민지','#f29bb2'],['🧑‍🎓','준호','#6f8fd6'],['👨‍💼','김 대리','#56606e'],['👵','할머니','#b38bd1'],['🧑‍🎤','아이돌 연습생','#ff7a8a'],['👮','경찰관','#3f5fa8'],['🧑‍🔬','연구원','#e9eef2'],['🐱','고양이 손님','#f0b35a'],['🐻','곰 손님','#a8774a'],['👨‍🍳','옆집 사장님','#ffffff']];
const FREE_REQ=[['예쁘게','예쁘게 아무거나 그려주세요! 맡길게요 ✨'],['귀엽게','귀여운 거 그려주세요! 뭐든 좋아요 🐾'],['재밌게','재밌는 거 그려주세요! 웃겨도 돼요 ㅋㅋ']];
const FREE_REACT={예쁘게:[['😍','와… 너무 예뻐요! 저장각 📸'],['🥰','진짜 예쁘다~ 기분 좋아졌어요']],귀엽게:[['🥹','꺄 너무 귀여워요!!'],['😆','귀여워서 못 마시겠어요 ㅠㅠ']],재밌게:[['🤣','ㅋㅋㅋㅋ 이거 뭐예요 너무 웃겨요'],['😂','친구한테 보여줘야지 ㅋㅋ']],
 none:[['🤨','어… 아무것도 안 그리셨네요?'],['😶','그림은… 어디 있죠?']],messy:[['😅','음… 자유롭네요! 그래도 고마워요']]};
const REACT={best:[['😍','와아~ 너무 예뻐요! 사진 찍어야지 📸'],['🥰','이거 마시기 아까워요…!'],['🤩','바리스타님 천재세요?!']],good:[['😊','오 귀엽다~ 잘 마실게요!'],['😄','꽤 잘 그리셨네요!'],['🙂','좋아요, 맛있겠다~']],meh:[['🤔','음… 이건 뭐지? 하트…인가요?'],['😅','아하하… 그래도 맛은 있겠죠?'],['😐','음… 그냥 마실게요']],bad:[['😨','이게 뭐지…?'],['😠','제가 주문한 거 맞아요…?'],['😵','이건… 추상화인가요…?']]};
function shape(g,k){g.beginPath();
 if(k==='heart'){g.moveTo(0,.62);g.bezierCurveTo(-.25,.4,-.72,.12,-.62,-.22);g.bezierCurveTo(-.54,-.52,-.16,-.56,0,-.28);g.bezierCurveTo(.16,-.56,.54,-.52,.62,-.22);g.bezierCurveTo(.72,.12,.25,.4,0,.62)}
 else if(k==='tulip'){for(const [y,r] of [[-.36,.26],[-.02,.33],[.34,.4]]){g.moveTo(r,y);g.ellipse(0,y,r,r*.62,0,0,Math.PI*2)}g.rect(-.035,-.62,.07,1.2)}
 else if(k==='rosetta'){for(let i=0;i<8;i++){const y=-.5+i*.135,w=.12+i*.055;g.moveTo(w,y);g.ellipse(0,y,w,.07,0,0,Math.PI*2)}g.rect(-.03,-.6,.06,1.2)}}
function icon(c,latte,goal){const g=c.getContext('2d'),s=c.width;g.clearRect(0,0,s,s);const L=LATTES[latte];g.fillStyle=L.base[1];g.beginPath();g.arc(s/2,s/2,s/2-2,0,7);g.fill();
 if(goal!=='free'){g.save();g.translate(s/2,s/2);g.scale(s/2-2,s/2-2);shape(g,goal);g.fillStyle='#fff8ec';g.fill();g.restore()}}
let latte='cafe',goal='heart',mode='free';
for(const [k,v] of Object.entries(LATTES)){const d=document.createElement('div');d.className='latte'+(k===latte?' sel':'');
 d.innerHTML=`<div class="cupi" style="background:radial-gradient(circle at 40% 35%,${v.base[0]},${v.base[1]} 60%,${v.base[2]})"></div><b>${v.name}</b>`;
 d.onclick=()=>{latte=k;document.querySelectorAll('.latte').forEach(x=>x.classList.remove('sel'));d.classList.add('sel')};$('lattes').appendChild(d)}
for(const [k,v] of Object.entries(GOALS)){const d=document.createElement('div');d.className='goal'+(k===goal?' sel':'');const c=document.createElement('canvas');c.width=c.height=84;icon(c,'cafe',k);d.appendChild(c);d.append(v);
 d.onclick=()=>{goal=k;document.querySelectorAll('.goal').forEach(x=>x.classList.remove('sel'));d.classList.add('sel')};$('goals').appendChild(d)}
function show(id){document.querySelectorAll('.screen').forEach(s=>s.classList.remove('on'));$(id).classList.add('on')}

/* ================= 거품 유체 시뮬레이션 =================
   컵 안을 N×N 칸으로 나누고 칸마다 '우유 거품 양(D)'과 '흐름(U,V)'을 저장해요.
   붓기: 붓는 곳에 거품이 생기고, 주변에 바깥으로 퍼지는 흐름이 생겨 옛 거품을 밀어냄 → 동그랗게 부드럽게 커짐
   가르기: 지나간 길에 그 방향 흐름을 만들어 거품을 끌고 감 → 하트 끝·로제타 줄기
   매 프레임 흐름을 따라 거품을 옮기고(이류), 흐름은 서서히 멈춰요. */
const N=120;let D=new Float32Array(N*N),D2=new Float32Array(N*N),U=new Float32Array(N*N),V=new Float32Array(N*N);
const fc=document.createElement('canvas');fc.width=fc.height=N;const fx=fc.getContext('2d');const img=fx.createImageData(N,N);
const idx=(i,j)=>j*N+i, toG=v=>(v+1)/2*(N-1), inCup=(i,j)=>{const x=i/(N-1)*2-1,y=j/(N-1)*2-1;return x*x+y*y<.985};
function sample(A,x,y){x=Math.max(0,Math.min(N-1.001,x));y=Math.max(0,Math.min(N-1.001,y));const i=x|0,j=y|0,fx_=x-i,fy=y-j;
 return A[idx(i,j)]*(1-fx_)*(1-fy)+A[idx(i+1,j)]*fx_*(1-fy)+A[idx(i,j+1)]*(1-fx_)*fy+A[idx(i+1,j+1)]*fx_*fy}
function addPour(p,t,dt){const gx=toG(p.x),gy=toG(p.y),rp=(.14+.42*Math.min(1,t*.55))*N/2,rs=.075*N/2;
 const i0=Math.max(1,(gx-rp)|0),i1=Math.min(N-2,(gx+rp)|0),j0=Math.max(1,(gy-rp)|0),j1=Math.min(N-2,(gy+rp)|0);
 for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const dx=i-gx,dy=j-gy,d=Math.hypot(dx,dy);if(d>rp)continue;const k=idx(i,j);
  const f=(1-d/rp);const sp=26*f;   // 바깥으로 미는 속도 (칸/초)
  if(d>.5){U[k]+=(dx/d*sp-U[k])*.35;V[k]+=(dy/d*sp-V[k])*.35}
  if(d<rs)D[k]=Math.min(1.25,D[k]+dt*9*(1-d/rs))}}
function addDraw(a,b){const ax=toG(a.x),ay=toG(a.y),bx=toG(b.x),by=toG(b.y),mx=bx-ax,my=by-ay,L2=Math.max(1e-4,mx*mx+my*my),W=.035*N/2;
 const i0=Math.max(1,(Math.min(ax,bx)-W-1)|0),i1=Math.min(N-2,(Math.max(ax,bx)+W+1)|0),j0=Math.max(1,(Math.min(ay,by)-W-1)|0),j1=Math.min(N-2,(Math.max(ay,by)+W+1)|0);
 for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const t=Math.max(0,Math.min(1,((i-ax)*mx+(j-ay)*my)/L2)),d=Math.hypot(i-(ax+mx*t),j-(ay+my*t));
  if(d<W&&inCup(i,j)){const k=idx(i,j);D[k]=Math.max(D[k],1.05*(1-(d/W)**2))}}
 milk=Math.max(0,milk-Math.sqrt(L2)/N*.05);$('milk').style.width=(milk*100)+'%';$('milkTxt').textContent=Math.round(milk*100)+'%'}
function addCut(a,b,dt){const ax=toG(a.x),ay=toG(a.y),bx=toG(b.x),by=toG(b.y),mx=bx-ax,my=by-ay,len=Math.hypot(mx,my);if(len<.01)return;
 const vx=mx/dt,vy=my/dt,W=.075*N/2,L2=len*len;
 const i0=Math.max(1,(Math.min(ax,bx)-W)|0),i1=Math.min(N-2,(Math.max(ax,bx)+W)|0),j0=Math.max(1,(Math.min(ay,by)-W)|0),j1=Math.min(N-2,(Math.max(ay,by)+W)|0);
 for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const t=Math.max(0,Math.min(1,((i-ax)*mx+(j-ay)*my)/L2)),d=Math.hypot(i-(ax+mx*t),j-(ay+my*t));
  if(d<W){const k=idx(i,j),f=(1-d/W)**1.4*.85;U[k]+=(vx*.55-U[k])*f;V[k]+=(vy*.55-V[k])*f;if(d<W*.12)D[k]*=.97}}}   // 가운데는 살짝 얇게 → 가는 선
function step(dt){
 for(let j=1;j<N-1;j++)for(let i=1;i<N-1;i++){const k=idx(i,j);if(!inCup(i,j)){D2[k]=0;continue}D2[k]=sample(D,i-U[k]*dt,j-V[k]*dt)}
 const t=D;D=D2;D2=t;const damp=Math.pow(.04,dt);for(let k=0;k<N*N;k++){U[k]*=damp;V[k]*=damp}}
function renderFoam(){const a=img.data,E=LATTES[latte].edge;
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*N+i,d=D[k];let al=Math.min(1,Math.max(0,(d-.18)/.3));al=al*al*(3-2*al);
  const w=Math.min(1,Math.max(0,(d-.3)/.35));               // 0=커피와 섞인 가장자리, 1=새하얀 거품
  const sh=i>0&&j>0&&i<N-1&&j<N-1?((D[k-1]-D[k+1])+(D[k-N]-D[k+N]))*60:0;   // 왼쪽 위에서 오는 빛 → 볼록한 느낌
  const r=E[0]+(252-E[0])*w+sh,g=E[1]+(246-E[1])*w+sh,b=E[2]+(236-E[2])*w+sh*.9;
  a[k*4]=r;a[k*4+1]=g;a[k*4+2]=b;a[k*4+3]=al*255}
 fx.putImageData(img,0,0)}
/* ================= 화면 그리기 ================= */
const cv=$('cv'),ctx=cv.getContext('2d');let S,R,CX,CY,baseC,wood;let tool='pour',milk=1,pouring=null,last=null,lastT=0,steam=[],playing=false;
document.querySelectorAll('.tool').forEach(t=>t.onclick=()=>{tool=t.dataset.t;document.querySelectorAll('.tool').forEach(x=>x.classList.remove('sel'));t.classList.add('sel')});
function makeWood(){wood=document.createElement('canvas');wood.width=wood.height=S;const w=wood.getContext('2d');
 const g=w.createLinearGradient(0,0,0,S);g.addColorStop(0,'#5a3820');g.addColorStop(.35,'#8a5a36');g.addColorStop(1,'#a8764b');w.fillStyle=g;w.fillRect(0,0,S,S);
 for(let i=0;i<90;i++){const y=Math.random()*S,a=.03+Math.random()*.07,p=y/S;w.strokeStyle=Math.random()<.5?`rgba(50,25,10,${a})`:`rgba(255,220,180,${a*.6})`;w.lineWidth=(.5+Math.random()*2)*(0.5+p);
  w.beginPath();w.moveTo(0,y);const k=(Math.random()-.5)*S*.04;w.bezierCurveTo(S*.3,y+k,S*.6,y-k,S,y+k*.5);w.stroke()}
 const L=w.createRadialGradient(S*.5,S*.45,S*.05,S*.5,S*.5,S*.85);L.addColorStop(0,'rgba(255,230,190,.28)');L.addColorStop(1,'rgba(20,8,2,.55)');w.fillStyle=L;w.fillRect(0,0,S,S)}
const K=.62;   // 위에서 비스듬히 본 각도 (1이면 바로 위)
function setupCup(){const w=cv.getBoundingClientRect().width;const DPR=Math.min(2,devicePixelRatio||1);S=cv.width=cv.height=Math.round(w*DPR);CX=S/2;CY=S*.4;R=S*.34;
 D.fill(0);U.fill(0);V.fill(0);makeWood();
 // 커피 표면 텍스처 (위에서 본 원형) → 그릴 때 비스듬히 눌러서 붙임
 baseC=document.createElement('canvas');baseC.width=baseC.height=512;const b=baseC.getContext('2d'),L=LATTES[latte],c=256,r=256;
 b.fillStyle=L.base[1];b.fillRect(0,0,512,512);   // 기포·무늬 없이 깔끔한 단색
 milk=1;$('milk').style.width='100%';$('milkTxt').textContent='100%';$('pop').style.display='none';$('hint').textContent='💡 '+TIPS[goal];playing=true}
function pos(e){const r=cv.getBoundingClientRect();return {x:((e.clientX-r.left)/r.width*S-CX)/R,y:((e.clientY-r.top)/r.height*S-CY)/(R*K)}}
cv.addEventListener('pointerdown',e=>{if(!playing)return;e.preventDefault();try{cv.setPointerCapture(e.pointerId)}catch(_){};const p=pos(e);last=p;lastT=performance.now();if(tool==='pour')pouring={p,t:0};else if(tool==='draw'&&milk>0)addDraw(p,p)});
cv.addEventListener('pointermove',e=>{if(!last||!playing)return;const p=pos(e);if(tool==='pour'&&pouring)pouring.p=p;else if(tool==='cut'){const now=performance.now();addCut(last,p,Math.max(8,now-lastT)/1000);lastT=now}else if(tool==='draw'&&milk>0)addDraw(last,p);last=p});
const up=()=>{pouring=null;last=null};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('lostpointercapture',up);cv.addEventListener('contextmenu',e=>e.preventDefault());
function draw(){ctx.clearRect(0,0,S,S);ctx.drawImage(wood,0,0);const H=R*.78,rb=R*.7;
 // 받침 접시
 ctx.fillStyle='rgba(15,6,2,.45)';ctx.beginPath();ctx.ellipse(CX+R*.06,CY+H+R*.14,R*1.6,R*1.6*K*.62,0,0,7);ctx.fill();
 let g=ctx.createLinearGradient(0,CY+H-R*.5,0,CY+H+R*.6);g.addColorStop(0,'#fbf8f3');g.addColorStop(1,'#d9d1c6');
 ctx.fillStyle=g;ctx.beginPath();ctx.ellipse(CX,CY+H+R*.05,R*1.55,R*1.55*K*.6,0,0,7);ctx.fill();
 ctx.strokeStyle='rgba(140,120,100,.3)';ctx.lineWidth=S*.003;ctx.beginPath();ctx.ellipse(CX,CY+H+R*.02,R*.95,R*.95*K*.6,0,0,7);ctx.stroke();
 // 컵 몸통 (원기둥, 왼쪽 밝고 오른쪽 어둡게)
 g=ctx.createLinearGradient(CX-R,0,CX+R,0);g.addColorStop(0,'#e9e3da');g.addColorStop(.28,'#ffffff');g.addColorStop(.62,'#efe9e1');g.addColorStop(1,'#bfb3a4');
 ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(CX-R*1.07,CY);ctx.bezierCurveTo(CX-R*1.07,CY+H*.7,CX-rb*1.05,CY+H,CX-rb,CY+H);
 ctx.ellipse(CX,CY+H,rb,rb*K*.55,0,Math.PI,0,true);ctx.bezierCurveTo(CX+rb*1.05,CY+H,CX+R*1.07,CY+H*.7,CX+R*1.07,CY);ctx.closePath();ctx.fill();
 // 손잡이
 ctx.strokeStyle='#e8e2d9';ctx.lineWidth=R*.14;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(CX+R*1.02,CY+H*.18);ctx.bezierCurveTo(CX+R*1.55,CY+H*.05,CX+R*1.55,CY+H*.75,CX+R*.95,CY+H*.7);ctx.stroke();
 ctx.strokeStyle='rgba(255,255,255,.8)';ctx.lineWidth=R*.035;ctx.beginPath();ctx.moveTo(CX+R*1.1,CY+H*.14);ctx.bezierCurveTo(CX+R*1.45,CY+H*.08,CX+R*1.47,CY+H*.5,CX+R*1.3,CY+H*.62);ctx.stroke();
 // 컵 입구 테두리
 g=ctx.createLinearGradient(0,CY-R*K,0,CY+R*K);g.addColorStop(0,'#d8cfc3');g.addColorStop(1,'#ffffff');ctx.fillStyle=g;ctx.beginPath();ctx.ellipse(CX,CY,R*1.07,R*1.07*K,0,0,7);ctx.fill();
 // 커피 표면 + 거품 (위에서 본 그림을 비스듬히 눌러서)
 ctx.save();ctx.beginPath();ctx.ellipse(CX,CY,R,R*K,0,0,7);ctx.clip();
 ctx.drawImage(baseC,CX-R,CY-R*K,R*2,R*2*K);renderFoam();ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
 ctx.globalAlpha=.35;ctx.drawImage(fc,CX-R+S*.002,CY-R*K+S*.006,R*2,R*2*K);ctx.globalAlpha=1;ctx.drawImage(fc,CX-R,CY-R*K,R*2,R*2*K);
 if(goal!=='free'&&playing){ctx.save();ctx.translate(CX,CY);ctx.scale(R,R*K);shape(ctx,goal);ctx.restore();ctx.strokeStyle='rgba(255,255,255,.2)';ctx.lineWidth=S*.003;ctx.stroke()}
 // 컵 안쪽 벽 그림자 + 표면 반사
 g=ctx.createLinearGradient(0,CY-R*K,0,CY-R*K*.45);g.addColorStop(0,'rgba(40,18,6,.45)');g.addColorStop(1,'rgba(40,18,6,0)');ctx.fillStyle=g;ctx.fillRect(CX-R,CY-R*K,R*2,R*K);
 g=ctx.createRadialGradient(CX-R*.35,CY-R*K*.3,0,CX-R*.35,CY-R*K*.3,R*.6);g.addColorStop(0,'rgba(255,255,255,.18)');g.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=g;ctx.fillRect(CX-R,CY-R*K,R*2,R*2*K);
 ctx.restore();
 ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=S*.006;ctx.beginPath();ctx.ellipse(CX,CY,R*1.035,R*1.035*K,0,Math.PI*1.05,Math.PI*1.55);ctx.stroke();
 // 스팀 피처 + 우유 줄기
 if(pouring&&milk>0){const px=CX+pouring.p.x*R,py=CY+pouring.p.y*R*K,tx=px+S*.11,ty=py-S*.3;
  g=ctx.createLinearGradient(px,0,px+S*.03,0);g.addColorStop(0,'rgba(255,253,248,.95)');g.addColorStop(.5,'#ffffff');g.addColorStop(1,'rgba(235,225,210,.95)');
  ctx.strokeStyle=g;ctx.lineWidth=S*.012;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(tx-S*.07,ty+S*.08);ctx.quadraticCurveTo(px+S*.005,py-S*.12,px,py);ctx.stroke();
  ctx.save();ctx.translate(tx,ty);ctx.rotate(-.55);
  g=ctx.createLinearGradient(-S*.09,0,S*.09,0);g.addColorStop(0,'#7d858e');g.addColorStop(.3,'#e9edf1');g.addColorStop(.5,'#ffffff');g.addColorStop(.75,'#b6bec7');g.addColorStop(1,'#6f7780');
  ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(-S*.075,-S*.11);ctx.lineTo(S*.075,-S*.11);ctx.lineTo(S*.09,S*.09);ctx.quadraticCurveTo(0,S*.11,-S*.09,S*.09);ctx.closePath();ctx.fill();
  ctx.fillStyle='#cfd5db';ctx.beginPath();ctx.moveTo(-S*.09,S*.06);ctx.lineTo(-S*.13,S*.1);ctx.lineTo(-S*.07,S*.09);ctx.fill();
  ctx.fillStyle='rgba(255,255,255,.55)';ctx.fillRect(-S*.04,-S*.1,S*.015,S*.17);
  ctx.strokeStyle='#8a929b';ctx.lineWidth=S*.014;ctx.beginPath();ctx.arc(S*.095,-S*.01,S*.045,-1.3,1.3);ctx.stroke();ctx.restore()}
 for(const s of steam){s.y-=S*.004;s.life-=.02;const r=S*.04*(1.4-s.life);const sg=ctx.createRadialGradient(s.x,s.y,0,s.x,s.y,r);sg.addColorStop(0,`rgba(255,255,255,${.2*s.life})`);sg.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=sg;ctx.fillRect(s.x-r,s.y-r,r*2,r*2)}
 steam=steam.filter(s=>s.life>0)}

/* ================= 게임 진행 ================= */
let G=null,tLeft=0;const ROUND=45;
function grade(){const M=document.createElement('canvas');M.width=M.height=N;const mg=M.getContext('2d');mg.translate(N/2,N/2);mg.scale(N/2,N/2);shape(mg,goal);mg.fillStyle='#000';mg.fill();
 const m=mg.getImageData(0,0,N,N).data;let inter=0,uni=0,white=0;for(let j=0;j<N;j++)for(let i=0;i<N;i++){if(!inCup(i,j))continue;const k=idx(i,j),w=D[k]>.4,t=m[k*4+3]>128;if(w)white++;if(w&&t)inter++;if(w||t)uni++}
 let total=0;for(let j=0;j<N;j++)for(let i=0;i<N;i++)if(inCup(i,j))total++;const cover=white/total;
 if(goal==='free')return {score:cover<.03?10:cover>.85?55:Math.round(78+Math.random()*20),white:white+999,cover};   // 자유: 적당히 그렸으면 손님이 만족
 return {score:uni?Math.round(Math.min(100,inter/uni*100*1.15)):0,white,cover}}
function fxPop(t,x,y){const e=document.createElement('div');e.className='fx';e.textContent=t;e.style.left=x+'px';e.style.top=y+'px';$('order').appendChild(e);setTimeout(()=>e.remove(),1500)}
function serve(timeout){if(!playing)return;playing=false;pouring=null;const {score,white}=grade();const pop=$('pop');
 const sc=white<120?Math.min(score,15):score;const st=sc>=80?'★★★':sc>=55?'★★☆':sc>=30?'★☆☆':'☆☆☆';
 if(mode==='game'){const c=G.list[G.i];const tier=sc>=80?'best':sc>=55?'good':sc>=30?'meh':'bad';const tip=sc>=90?1000:sc>=75?500:sc>=55?300:0;G.tips+=tip;G.scores.push(sc);
  let face,say;if(c.free){const pick=a=>a[Math.floor(Math.random()*a.length)];[face,say]=sc<=10?pick(FREE_REACT.none):sc<60?pick(FREE_REACT.messy):pick(FREE_REACT[c.free])}
  else [face,say]=REACT[tier][Math.floor(Math.random()*3)];const gu=$('guest');$('ghead').textContent=face;gu.className='guest '+(tier==='best'||tier==='good'?'happy':'sad');
  $('say').innerHTML=(timeout?'<small style="color:#c4581d">⏰ 너무 오래 기다렸어요… </small><br>':'')+say;
  const box=$('order').getBoundingClientRect();
  for(let i=0;i<(tier==='best'?6:tier==='good'?3:tier==='meh'?1:2);i++)setTimeout(()=>fxPop(tier==='bad'?'💦':tier==='meh'?'❓':'💖',box.width/2-60+Math.random()*120,40+Math.random()*30),i*160);
  if(tip)setTimeout(()=>fxPop('💰+'+tip.toLocaleString(),box.width/2-30,70),300);
  pop.innerHTML=`<div class="st">${st}</div><div class="sc">${sc}점</div><div class="tip">${tip?'💰 팁 +'+tip.toLocaleString()+'원':'팁을 못 받았어요…'}</div>
   <button class="btn" id="nextC" style="margin-top:6px;padding:12px 26px">${G.i<G.list.length-1?'다음 손님 →':'오늘 영업 마감 🌙'}</button>`;
  setTimeout(()=>{pop.style.display='flex'},900);
  $('nextC').onclick=()=>{gu.className='guest away';setTimeout(()=>{G.i++;G.i<G.list.length?nextCustomer():endGame()},450)};hud()}
 else{pop.innerHTML=`<div class="st">${goal==='free'?'☕✨':st}</div><div class="sc">${goal==='free'?'멋진 작품!':sc+'점'}</div><p>${LATTES[latte].name} · ${GOALS[goal]}</p>
   <div class="row" style="width:100%;margin-top:6px"><button class="btn light" id="again">다시 그리기</button><button class="btn" id="toPick">다른 라떼</button></div>
   <a id="save" download="latte-art.png" style="color:#6F4E37;font-weight:800;margin-top:6px">📸 사진으로 저장</a>`;
  pop.style.display='flex';$('again').onclick=setupCup;$('toPick').onclick=()=>show('sPick');setTimeout(()=>{$('save').href=cv.toDataURL('image/png')},30)}}
function hud(){if(mode==='game'){$('hudL').textContent=`손님 ${G.i+1} / ${G.list.length}`;$('hudR').textContent=`💰 ${G.tips.toLocaleString()}원`}else{$('hudL').textContent='🎨 연습 모드';$('hudR').textContent=''}}
function nextCustomer(){const c=G.list[G.i];latte=c.latte;goal=c.goal;const gu=$('guest');
 $('ghead').textContent=c.who[0];$('gbody').style.background=c.who[2];gu.className='guest away';
 $('say').innerHTML=c.free?`<b>${c.who[1]}</b><br>${LATTES[latte].name} 주세요! ${c.req}`:`<b>${c.who[1]}</b><br>${LATTES[latte].name}에 ${GOALS[goal]} 그려주세요!<canvas width="68" height="68" id="oic"></canvas>`;
 if(!c.free)icon($('oic'),latte,goal);requestAnimationFrame(()=>requestAnimationFrame(()=>{gu.className='guest'}));
 tLeft=ROUND;$('timerBox').style.display=c.free?'none':'block';   // 마음대로 그리는 손님은 시간 제한 없음
 hud();setupCup();if(c.free)$('hint').textContent='💡 시간 제한 없어요! ✏️ 그리기로 마음껏 그려 보세요'}
function startGame(){mode='game';const pool=[...CUST].sort(()=>Math.random()-.5).slice(0,3);const ls=Object.keys(LATTES),pick=a=>a[Math.floor(Math.random()*a.length)];
 const shapes=['heart','tulip','rosetta'].sort(()=>Math.random()-.5);const fr=pick(FREE_REQ);
 G={i:0,tips:0,scores:[],list:[{who:pool[0],latte:pick(ls),goal:'heart'},{who:pool[1],latte:pick(ls),goal:shapes.find(x=>x!=='heart')},{who:pool[2],latte:pick(ls),goal:'free',free:fr[0],req:fr[1]}]};
 $('order').style.display='block';$('timerBox').style.display='block';show('sPlay');setTimeout(nextCustomer,30)}
function endGame(){const avg=Math.round(G.scores.reduce((a,b)=>a+b,0)/G.scores.length);
 const rank=avg>=80?['👑','라떼아트 마스터']:avg>=60?['🥇','인기 바리스타']:avg>=40?['☕','성실한 바리스타']:['🔰','견습 바리스타'];
 $('sEnd').innerHTML=`<h2>오늘 영업 끝! 🌙</h2><div style="text-align:center;font-size:72px">${rank[0]}</div><div style="text-align:center;font-size:24px;font-weight:900">${rank[1]}</div>
  <div class="order" style="justify-content:space-around;font-weight:900"><span>평균 ${avg}점</span><span style="color:#2f8a5a">💰 팁 ${G.tips.toLocaleString()}원</span></div>
  <button class="btn" id="re">다시 영업하기</button><button class="btn light" id="home">처음으로</button>`;
 show('sEnd');$('re').onclick=startGame;$('home').onclick=()=>show('sMode')}
$('mGame').onclick=startGame;$('mFree').onclick=()=>{mode='free';show('sPick')};$('pickBack').onclick=()=>show('sMode');
$('go').onclick=()=>{$('order').style.display='none';$('timerBox').style.display='none';show('sPlay');hud();setTimeout(setupCup,30)};
$('undo').onclick=()=>{if(playing)setupCup()};$('done').onclick=()=>serve(false);

let lt=performance.now();
function loop(t){const dt=Math.min(.04,(t-lt)/1000);lt=t;
 if($('sPlay').classList.contains('on')&&baseC&&S){
  if(playing&&pouring&&milk>0){pouring.t+=dt;milk=Math.max(0,milk-dt*.09);$('milk').style.width=(milk*100)+'%';$('milkTxt').textContent=Math.round(milk*100)+'%';const p=pouring.p;
   if(p.x*p.x+p.y*p.y<1){addPour(p,pouring.t,dt);if(Math.random()<.4)steam.push({x:CX+p.x*R,y:CY+p.y*R*K,life:1})}}
  step(dt);draw();
  if(playing&&mode==='game'&&!G.list[G.i].free){tLeft-=dt;$('timer').style.width=Math.max(0,tLeft/ROUND*100)+'%';if(tLeft<=0)serve(true)}}
 requestAnimationFrame(loop)}
requestAnimationFrame(loop);
window.__latte={get D(){return D},serve,startGame,setupCup,grade,set goal(v){goal=v}};
</script></body></html>"""

components.html(GAME, height=1080, scrolling=False)
