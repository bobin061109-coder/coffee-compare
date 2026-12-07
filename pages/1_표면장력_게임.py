import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="표면장력 게임", page_icon="💧", layout="centered")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402

theme.page("☕", "표면장력 버티기 3D", "돌아가며 커피를 따르고, 넘치게 만든 사람이 탈락! 봇과 1:1~1:3 대결", scene="steam", height=170)

GAME_HTML = r"""
<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
html,body{height:100%;background:transparent;font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;overflow:hidden}
#wrap{position:relative;width:100%;max-width:440px;margin:0 auto;aspect-ratio:9/16;max-height:780px;border-radius:28px;overflow:hidden;
  touch-action:none;cursor:pointer;background:#1b0f08;box-shadow:0 24px 50px -20px #2a160bcc}
canvas{position:absolute;inset:0;width:100%;height:100%}
.pill{position:absolute;display:flex;align-items:center;gap:6px;background:rgba(20,10,5,.45);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);
  border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:8px 15px;color:#fff3e2;font-weight:800;font-size:13px}
#turn{top:14px;left:50%;transform:translateX(-50%);font-size:15px;white-space:nowrap}
#players{position:absolute;top:58px;left:50%;transform:translateX(-50%);display:flex;gap:8px;justify-content:center;max-width:94%}
.chip{display:flex;flex-direction:column;align-items:center;gap:2px;background:rgba(255,255,255,.12);border-radius:14px;padding:6px 10px;
  font-size:11px;font-weight:800;color:#f3dcc0;min-width:52px;border:2px solid transparent;transition:transform .25s}
.chip.active{border-color:#ffd59a;background:rgba(255,213,154,.22);transform:translateY(-3px) scale(1.06)}
.chip.dead{opacity:.35;text-decoration:line-through}
.chip .ico{font-size:18px}
#hint{bottom:18px;left:50%;transform:translateX(-50%);font-size:13px;text-align:center;width:max-content;max-width:90%;line-height:1.4}
#meter{position:absolute;right:14px;top:120px;width:14px;height:42%;border-radius:10px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);overflow:hidden}
#meter i{position:absolute;left:0;right:0;bottom:0;height:0;background:linear-gradient(0deg,#7fd68a,#ffd166 60%,#ff5a3c);transition:height .1s}
#meterLbl{position:absolute;right:6px;top:100px;font-size:10px;font-weight:800;color:#f3dcc0}
#flash{position:absolute;top:36%;left:50%;transform:translate(-50%,0) scale(.6);font-size:30px;font-weight:900;color:#7fe39a;opacity:0;pointer-events:none;
  text-shadow:0 4px 18px rgba(0,0,0,.6);transition:opacity .15s,transform .3s cubic-bezier(.2,1.6,.4,1);white-space:nowrap}
#flash.on{opacity:1;transform:translate(-50%,0) scale(1)}
.screen{position:absolute;inset:0;display:flex;flex-direction:column;gap:16px;align-items:center;justify-content:center;padding:26px;text-align:center;
  background:radial-gradient(600px 400px at 50% 20%,rgba(110,60,30,.92),rgba(27,15,8,.96));color:#fff3e2;z-index:5}
#rps,#over{display:none}
h2{font-size:26px;font-weight:900;letter-spacing:-.5px;color:#fff8ef}
h2 .g{background:linear-gradient(90deg,#fff8ef,#ffd59a,#ff9f68);-webkit-background-clip:text;background-clip:text;color:transparent}
p{font-size:13.5px;color:#f3dcc0;line-height:1.55}
.btn{background:linear-gradient(135deg,#ffd59a,#ff9f68);color:#2a160b;border:none;border-radius:999px;padding:14px 34px;font-size:16px;font-weight:900;
  cursor:pointer;box-shadow:0 6px 0 #b8643a,0 14px 30px -10px #ff9f68;animation:pulse 1.6s ease-in-out infinite}
.btn:active{transform:translateY(4px);box-shadow:0 2px 0 #b8643a}
@keyframes pulse{50%{filter:brightness(1.1);transform:scale(1.04)}}
.opts{display:flex;gap:10px}
.opt{background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:18px;padding:14px 20px;font-size:19px;font-weight:900;color:#fff3e2;cursor:pointer;transition:.2s}
.opt.sel{border-color:#ffd59a;background:rgba(255,213,154,.22);transform:translateY(-3px)}
.rps-btns{display:flex;gap:14px}
.rps-btns div{font-size:40px;cursor:pointer;background:rgba(255,255,255,.12);border:2px solid rgba(255,255,255,.2);border-radius:22px;padding:10px 14px;transition:transform .15s}
.rps-btns div:hover{transform:translateY(-4px) rotate(-6deg)}
.rps-btns div:active{transform:scale(.9)}
#rpsResult{font-size:19px;font-weight:800;min-height:28px;color:#fff3e2}
.mini{font-size:11.5px;opacity:.75}
</style></head><body>
<div id="wrap">
  <canvas id="c"></canvas>
  <div id="turn" class="pill">준비중</div>
  <div id="players"></div>
  <div id="meterLbl">위험</div><div id="meter"><i id="meterFill"></i></div>
  <div id="hint" class="pill">짧게 탭 = 찔끔 · 꾹 누르기 = 콸콸 (떼면 멈춤)</div>
  <div id="flash"></div>
  <div id="start" class="screen">
    <h2>☕ <span class="g">표면장력 버티기</span></h2>
    <p>돌아가며 컵에 커피를 따라요. <b>넘치게 만든 사람이 탈락!</b><br>
       컵 가장자리까지는 금방 차고, 그 위로는 커피가 동그랗게 부풀어요.<br>버틸 수 있는 한계는 매판 랜덤이에요.</p>
    <p class="mini">💡 링이 초록색일 때 탭하면 <b>Perfect!</b> 표면장력이 조금 세져요</p>
    <p style="font-weight:900;color:#fff8ef">봇 몇 명과 할까요?</p>
    <div class="opts" id="opts"><div class="opt sel" data-n="1">1</div><div class="opt" data-n="2">2</div><div class="opt" data-n="3">3</div></div>
    <button class="btn" id="startBtn">다음</button>
  </div>
  <div id="rps" class="screen">
    <h2>✊✌️🖐️ <span class="g">가위바위보</span></h2>
    <p>이기면 내가 먼저! (비기면 다시)</p>
    <div id="rpsResult"></div>
    <div class="rps-btns" id="rpsBtns"><div data-m="0">✊</div><div data-m="1">✌️</div><div data-m="2">🖐️</div></div>
  </div>
  <div id="over" class="screen"><h2 id="ot">게임 종료</h2><p id="op"></p><button class="btn" id="rb">다시 하기</button></div>
</div>
<script>
const cv=document.getElementById('c'),ctx=cv.getContext('2d'),wrap=document.getElementById('wrap');
let W=430,H=764,DPR=1;
function resize(){const r=wrap.getBoundingClientRect();DPR=Math.min(2,devicePixelRatio||1);cv.width=r.width*DPR;cv.height=r.height*DPR;W=r.width;H=r.height;ctx.setTransform(DPR,0,0,DPR,0,0)}
new ResizeObserver(resize).observe(wrap);resize();
const $=id=>document.getElementById(id);
const turnEl=$('turn'),playersEl=$('players'),hintEl=$('hint'),flash=$('flash'),startScreen=$('start'),rpsScreen=$('rps'),
      rpsResult=$('rpsResult'),over=$('over'),op=$('op'),ot=$('ot'),meterFill=$('meterFill');

let botCount=1;
document.querySelectorAll('#opts .opt').forEach(o=>o.addEventListener('click',()=>{
  document.querySelectorAll('#opts .opt').forEach(x=>x.classList.remove('sel'));o.classList.add('sel');botCount=parseInt(o.dataset.n)}));

let S=null,firstIdx=0;
const randCap=()=>0.15+Math.random()*1.35;
function buildPlayers(){const ps=[{name:'나',ico:'🙂',bot:false,dead:false}],ic=['🤖','👻','🐱'];
  for(let i=0;i<botCount;i++)ps.push({name:'봇'+(i+1),ico:ic[i],bot:true,dead:false});return ps}

const RPS=['✊','✌️','🖐️'];
document.querySelectorAll('#rpsBtns div').forEach(b=>b.addEventListener('click',()=>{
  const me=parseInt(b.dataset.m),bot=Math.floor(Math.random()*3);
  if(me===bot){rpsResult.textContent='나 '+RPS[me]+' vs 봇 '+RPS[bot]+' → 비겼어요! 다시';return}
  const win=(me===0&&bot===1)||(me===1&&bot===2)||(me===2&&bot===0);
  firstIdx=win?0:1;rpsResult.textContent='나 '+RPS[me]+' vs 봇 '+RPS[bot]+' → '+(win?'내가 먼저! 🎉':'봇이 먼저!');
  setTimeout(startGame,900)}));

function startGame(){
  S={players:buildPlayers(),cur:firstIdx,fill:0,bulge:0,capacity:randCap(),t:0,ripple:0,ripples:[],drops:[],spill:0,puddle:0,shake:0,
     over:false,acting:false,pour:null};
  rpsScreen.style.display='none';over.style.display='none';renderPlayers();nextPrompt()}

function renderPlayers(){playersEl.innerHTML='';S.players.forEach((p,i)=>{const d=document.createElement('div');
  d.className='chip'+(i===S.cur?' active':'')+(p.dead?' dead':'');d.innerHTML='<span class="ico">'+p.ico+'</span>'+p.name;playersEl.appendChild(d)})}
const alive=()=>S.players.filter(p=>!p.dead);
const ringPhase=()=>(Math.sin(S.t*3.0)+1)/2;

function applyWater(amount,timed){
  if(S.fill<1){const room=1-S.fill,used=Math.min(room,amount*.9);S.fill+=used;const rest=amount*.9-used;if(rest>0)S.bulge+=rest*.28}
  else S.bulge+=amount*.28;
  S.ripple=1;
  if(timed){if(ringPhase()>.72){S.capacity+=.05;showFlash('Perfect! 표면장력 ↑','#7fe39a')}}
}
function addRipple(){S.ripples.push({r:0,a:1})}

function resolveTurn(){
  if(S.over)return;
  if(S.bulge>S.capacity){
    S.players[S.cur].dead=true;renderPlayers();showFlash('🌊 넘쳤다!','#ff7a5c');S.spill=1;S.shake=1;
    const left=alive();
    if(left.length<=1){S.acting=true;setTimeout(()=>finish(left[0]),900);return}
    setTimeout(()=>{S.fill=0;S.bulge=0;S.capacity=randCap();S.spill=0;S.puddle=0;advance();S.acting=false;nextPrompt()},1100);
    return;
  }
  advance();S.acting=false;nextPrompt();
}
function advance(){do{S.cur=(S.cur+1)%S.players.length}while(S.players[S.cur].dead)}

function nextPrompt(){
  if(S.over)return;const p=S.players[S.cur];renderPlayers();
  if(p.bot){turnEl.textContent=p.ico+' '+p.name+' 차례…';hintEl.textContent='봇이 고민 중이에요 🤔';S.acting=true;setTimeout(botStart,700+Math.random()*700)}
  else{turnEl.textContent='🙂 내 차례!';hintEl.textContent='짧게 탭 = 찔끔 · 꾹 누르기 = 콸콸 (떼면 멈춤)';S.acting=false}
}
function botStart(){
  if(S.over)return;const head=S.capacity-S.bulge;let target;
  if(head<.25)target=.04+Math.random()*.05;else if(head<.6)target=.1+Math.random()*.12;else target=.2+Math.random()*.3;
  if(Math.random()<.12)target+=.25;
  S.pour={who:'bot',poured:0,target,timed:Math.random()<.5,rate:.9};
  turnEl.textContent=S.players[S.cur].ico+' '+S.players[S.cur].name+' 따르는 중… ☕';
}
function finish(winner){
  S.over=true;
  if(winner&&!winner.bot){ot.innerHTML='🏆 <span class="g">승리!</span>';op.textContent='끝까지 버텼어요! 오늘의 바리스타 ☕'}
  else if(winner){ot.innerHTML='😵 <span class="g">패배…</span>';op.textContent=winner.ico+' '+winner.name+'이(가) 최후에 살아남았어요'}
  else{ot.innerHTML='<span class="g">게임 종료</span>';op.textContent='모두 넘쳤어요'}
  over.style.display='flex';
}
let flashT=null;
function showFlash(txt,color){flash.textContent=txt;flash.style.color=color;flash.classList.add('on');clearTimeout(flashT);flashT=setTimeout(()=>flash.classList.remove('on'),700)}

/* ---------- 조작: 꾹 누르기 멈춤 버그 수정 ----------
   예전엔 꾹 누르는 도중 넘치면 턴이 안 넘어가서 게임이 멈췄어요.
   이제 넘치면 바로 턴을 마치고, 손가락이 화면 밖으로 나가거나(취소) 길게 눌러 메뉴가 뜨는 경우도 모두 '뗀 것'으로 처리해요. */
let downT=0,held=false,holdTimer=null,pressing=false;
function myTurn(){return S&&!S.over&&!S.acting&&!S.players[S.cur].bot}
function onDown(e){
  if(e.target.closest('.screen'))return;
  e.preventDefault();
  if(!myTurn()||S.pour)return;
  pressing=true;try{wrap.setPointerCapture(e.pointerId)}catch(_){}
  downT=performance.now();held=false;
  holdTimer=setTimeout(()=>{if(!pressing||!myTurn())return;held=true;S.pour={who:'human',poured:0,target:999,timed:false,rate:.9};turnEl.textContent='🙂 따르는 중… ☕'},180);
}
function release(){
  if(!pressing)return;pressing=false;clearTimeout(holdTimer);
  if(!S||S.over||S.players[S.cur].bot)return;
  if(held){if(S.pour&&S.pour.who==='human'){S.pour=null;finalizeHuman()}}
  else if(!S.acting&&!S.pour&&performance.now()-downT<400){applyWater(.06,true);addRipple();finalizeHuman()}
  held=false;
}
function finalizeHuman(){if(S.acting)return;S.acting=true;hintEl.textContent='결과 확인 중…';setTimeout(resolveTurn,480)}
wrap.addEventListener('pointerdown',onDown);
wrap.addEventListener('pointerup',e=>{if(!e.target.closest('.screen'))e.preventDefault();release()});
wrap.addEventListener('pointercancel',release);
wrap.addEventListener('lostpointercapture',release);
wrap.addEventListener('contextmenu',e=>e.preventDefault());
window.addEventListener('blur',release);
document.addEventListener('visibilitychange',()=>{if(document.hidden)release()});
$('startBtn').addEventListener('click',e=>{e.stopPropagation();startScreen.style.display='none';rpsResult.textContent='';rpsScreen.style.display='flex'});
$('rb').addEventListener('click',e=>{e.stopPropagation();over.style.display='none';startScreen.style.display='flex'});

/* ---------- 3D 시점: 마우스/폰 기울기로 컵을 보는 각도가 바뀌어요 ---------- */
let viewX=0,viewY=0,tx=0,ty=0;
wrap.addEventListener('pointermove',e=>{const r=wrap.getBoundingClientRect();tx=(e.clientX-r.left)/r.width-.5;ty=(e.clientY-r.top)/r.height-.5});
addEventListener('deviceorientation',e=>{if(e.gamma!=null){tx=Math.max(-.5,Math.min(.5,e.gamma/50));ty=Math.max(-.5,Math.min(.5,(e.beta-50)/60))}});

let last=performance.now();
function loop(now){
  const d=Math.min(.05,(now-last)/1000);last=now;
  viewX+=(tx-viewX)*Math.min(1,d*4);viewY+=(ty-viewY)*Math.min(1,d*4);
  if(S&&!S.over){
    S.t+=d;S.ripple=Math.max(0,S.ripple-2.2*d);S.shake=Math.max(0,S.shake-1.6*d);
    if(S.spill>0)S.puddle=Math.min(1,S.puddle+d*1.4);
    if(S.pour){
      const step=S.pour.rate*d;applyWater(step,false);S.pour.poured+=step;
      if(Math.random()<.35)addRipple();
      for(let i=0;i<2;i++)S.drops.push({x:(Math.random()-.5)*14,y:0,vx:(Math.random()-.5)*60,vy:-60-Math.random()*90,life:.5});
      if(S.pour.poured>=S.pour.target||S.bulge>S.capacity){
        const p=S.pour;S.pour=null;
        if(p.who==='bot'){
          if(p.timed&&ringPhase()>.72){S.capacity+=.05;showFlash('봇 Perfect!','#7fe39a')}
          S.acting=true;setTimeout(resolveTurn,420);
        }else{held=false;pressing=false;clearTimeout(holdTimer);finalizeHuman()}   // ← 멈춤 버그 수정
      }
    }
    for(const r of S.ripples){r.r+=d*1.4;r.a-=d*1.3}S.ripples=S.ripples.filter(r=>r.a>0);
    for(const p of S.drops){p.x+=p.vx*d;p.y+=p.vy*d;p.vy+=520*d;p.life-=d}S.drops=S.drops.filter(p=>p.life>0);
  }
  const risk=S?Math.min(1,S.bulge/Math.max(.05,S.capacity)):0;
  meterFill.style.height=(risk*100).toFixed(0)+'%';
  draw(risk);requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

/* ---------- 그리기 ---------- */
const bokeh=Array.from({length:18},()=>({x:Math.random(),y:Math.random()*.55,r:10+Math.random()*40,a:.05+Math.random()*.12,s:Math.random()*6}));
function draw(risk){
  ctx.setTransform(DPR,0,0,DPR,0,0);ctx.clearRect(0,0,W,H);
  const t=S?S.t:performance.now()/1000;
  if(S&&S.shake){ctx.translate((Math.random()-.5)*10*S.shake,(Math.random()-.5)*8*S.shake)}
  // 배경: 카페 조명 보케
  const bg=ctx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#3a2112');bg.addColorStop(.55,'#24140a');bg.addColorStop(1,'#140a05');
  ctx.fillStyle=bg;ctx.fillRect(-20,-20,W+40,H+40);
  for(const b of bokeh){const x=b.x*W+Math.sin(t*.3+b.s)*12-viewX*30,y=b.y*H+Math.cos(t*.25+b.s)*8;
    const g=ctx.createRadialGradient(x,y,0,x,y,b.r);g.addColorStop(0,`rgba(255,200,130,${b.a})`);g.addColorStop(1,'rgba(255,200,130,0)');ctx.fillStyle=g;ctx.fillRect(x-b.r,y-b.r,b.r*2,b.r*2)}

  // 3D 시점
  const pitch=.26+viewY*.16;            // 위에서 내려다보는 정도
  const cx=W*.5+viewX*16, gw=W*.5, gh=H*.36, topY=H*.43, botY=topY+gh;
  const rTop=gw/2, rBot=gw*.38, eT=rTop*pitch, eB=rBot*pitch;
  const lean=viewX*10;                  // 좌우로 볼 때 컵이 살짝 기울어 보이게

  // 테이블
  const tbY=botY+eB*.2;
  const tg=ctx.createLinearGradient(0,tbY-60,0,H);tg.addColorStop(0,'#6b4027');tg.addColorStop(1,'#2a160b');
  ctx.fillStyle=tg;ctx.beginPath();ctx.moveTo(-20,tbY-40);ctx.lineTo(W+20,tbY-40);ctx.lineTo(W+20,H+20);ctx.lineTo(-20,H+20);ctx.fill();
  ctx.strokeStyle='rgba(255,220,180,.06)';ctx.lineWidth=1;
  for(let i=0;i<9;i++){const y=tbY-30+i*i*7;ctx.beginPath();ctx.moveTo(0,y);ctx.bezierCurveTo(W*.3,y+4,W*.7,y-4,W,y+2);ctx.stroke()}
  // 그림자 + 넘친 커피 웅덩이
  ctx.fillStyle='rgba(0,0,0,.45)';ctx.beginPath();ctx.ellipse(cx+18,botY+6,rBot*1.6,eB*1.5+8,0,0,7);ctx.fill();
  if(S&&S.puddle>0){const pr=rBot*(1.2+1.6*S.puddle);const pg=ctx.createRadialGradient(cx,botY+4,0,cx,botY+4,pr);
    pg.addColorStop(0,'rgba(70,35,15,.95)');pg.addColorStop(.8,'rgba(90,45,20,.85)');pg.addColorStop(1,'rgba(90,45,20,0)');
    ctx.fillStyle=pg;ctx.beginPath();ctx.ellipse(cx,botY+6,pr,pr*pitch*1.3+6,0,0,7);ctx.fill()}

  // 컵 몸통 외곽선 함수
  const L=(y)=>{const k=(y-topY)/(botY-topY);return cx+lean*(1-k)-(rTop+(rBot-rTop)*k)};
  const R=(y)=>{const k=(y-topY)/(botY-topY);return cx+lean*(1-k)+(rTop+(rBot-rTop)*k)};
  const RAD=(y)=>{const k=(y-topY)/(botY-topY);return rTop+(rBot-rTop)*k};

  // 컵 뒤쪽 유리
  ctx.fillStyle='rgba(255,255,255,.05)';ctx.beginPath();ctx.moveTo(L(topY),topY);ctx.lineTo(L(botY),botY);ctx.ellipse(cx,botY,rBot,eB,0,Math.PI,0,true);
  ctx.lineTo(R(topY),topY);ctx.ellipse(cx+lean,topY,rTop,eT,0,0,Math.PI,true);ctx.fill();
  ctx.strokeStyle='rgba(255,255,255,.18)';ctx.lineWidth=1.5;ctx.beginPath();ctx.ellipse(cx+lean,topY,rTop,eT,0,Math.PI,0);ctx.stroke();

  if(S){
    const fill=S.fill, wy=botY-(botY-topY)*fill, wr=RAD(wy), we=wr*pitch, wcx=cx+lean*(1-(wy-topY)/(botY-topY));
    const wob=Math.sin(S.t*7)*S.ripple*4;
    // 커피 몸통 (원기둥: 왼쪽 밝게, 오른쪽 어둡게)
    if(fill>0.002){
      const bodyG=ctx.createLinearGradient(L(wy),0,R(wy),0);
      bodyG.addColorStop(0,'rgba(150,80,35,.92)');bodyG.addColorStop(.3,'rgba(110,55,22,.95)');bodyG.addColorStop(.75,'rgba(62,28,10,.97)');bodyG.addColorStop(1,'rgba(40,18,6,.98)');
      ctx.fillStyle=bodyG;ctx.beginPath();ctx.moveTo(L(wy)+3,wy);ctx.lineTo(L(botY)+3,botY);ctx.ellipse(cx,botY,rBot-3,eB-1,0,Math.PI,0,true);
      ctx.lineTo(R(wy)-3,wy);ctx.ellipse(wcx,wy,wr-3,we,0,0,Math.PI,false);ctx.fill();
      // 크레마 윗면
      const dome=S.bulge>.003?Math.min(1.25,S.bulge/Math.max(.3,S.capacity))*gh*.17:0;
      const topG=ctx.createRadialGradient(wcx-wr*.3,wy-we*.4-dome,4,wcx,wy-dome*.5,wr*1.1);
      topG.addColorStop(0,'#e9b98a');topG.addColorStop(.45,'#b8733f');topG.addColorStop(1,'#6e3a18');
      if(dome>0){
        // 표면장력 돔 (반타원체)
        ctx.fillStyle=topG;ctx.beginPath();ctx.ellipse(wcx,wy,wr-2,we,0,0,Math.PI,false);
        ctx.bezierCurveTo(wcx-wr*1.02,wy-dome*1.25+wob,wcx+wr*1.02,wy-dome*1.25+wob,wcx+wr-2,wy);ctx.fill();
        // 돔 하이라이트
        const hl=ctx.createRadialGradient(wcx-wr*.35,wy-dome*.85,1,wcx-wr*.35,wy-dome*.85,wr*.45);
        hl.addColorStop(0,'rgba(255,255,255,.55)');hl.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=hl;ctx.fillRect(wcx-wr,wy-dome*1.6,wr*2,dome*1.6+we);
        if(risk>.72){const a=Math.min(1,(risk-.72)*3.5)*(.6+.4*Math.sin(S.t*18));ctx.strokeStyle=`rgba(255,90,60,${a})`;ctx.lineWidth=3;ctx.shadowColor='#ff5a3c';ctx.shadowBlur=14;
          ctx.beginPath();ctx.moveTo(wcx-wr+2,wy);ctx.bezierCurveTo(wcx-wr*1.02,wy-dome*1.25+wob,wcx+wr*1.02,wy-dome*1.25+wob,wcx+wr-2,wy);ctx.stroke();ctx.shadowBlur=0}
      }else{
        ctx.fillStyle=topG;ctx.beginPath();ctx.ellipse(wcx,wy+wob*.3,wr-3,we,0,0,7);ctx.fill();
      }
      // 물결 링
      ctx.save();ctx.beginPath();ctx.ellipse(wcx,wy-dome*.6,wr-4,we+dome*.4,0,0,7);ctx.clip();
      for(const r of S.ripples){ctx.strokeStyle=`rgba(255,235,210,${r.a*.5})`;ctx.lineWidth=1.5;ctx.beginPath();ctx.ellipse(wcx,wy-dome*.7,wr*r.r,we*r.r,0,0,7);ctx.stroke()}
      ctx.restore();
    }
    // 넘쳐 흐르는 커피 줄기
    if(S.spill>0){ctx.fillStyle='rgba(95,48,20,.92)';
      for(const [sx,sw] of [[-.8,.12],[-.2,.1],[.55,.14],[.9,.08]]){const x=wcx+sx*rTop, h=(botY-topY)*Math.min(1,S.puddle*1.2);
        ctx.beginPath();ctx.moveTo(x-sw*rTop,topY);ctx.quadraticCurveTo(x,topY+h*.5,x-sw*rTop*.6,topY+h);ctx.lineTo(x+sw*rTop*.6,topY+h);ctx.quadraticCurveTo(x+sw*rTop*.3,topY+h*.5,x+sw*rTop,topY);ctx.fill()}}
  }
  // 컵 앞쪽 유리 + 반사광
  ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=2.2;
  ctx.beginPath();ctx.moveTo(L(topY),topY);ctx.lineTo(L(botY),botY);ctx.ellipse(cx,botY,rBot,eB,0,Math.PI,0,true);ctx.lineTo(R(topY),topY);ctx.stroke();
  ctx.beginPath();ctx.ellipse(cx+lean,topY,rTop,eT,0,0,Math.PI);ctx.stroke();
  ctx.fillStyle='rgba(255,255,255,.08)';ctx.beginPath();ctx.ellipse(cx,botY-4,rBot*.92,eB*.8,0,0,7);ctx.fill();
  const sh=ctx.createLinearGradient(L(topY),0,cx,0);sh.addColorStop(0,'rgba(255,255,255,0)');sh.addColorStop(.25,'rgba(255,255,255,.28)');sh.addColorStop(.4,'rgba(255,255,255,0)');
  ctx.fillStyle=sh;ctx.beginPath();ctx.moveTo(L(topY)+8,topY+eT*.6);ctx.lineTo(L(botY)+8,botY-6);ctx.lineTo(L(botY)+22,botY-4);ctx.lineTo(L(topY)+28,topY+eT*.8);ctx.fill();
  ctx.fillStyle='rgba(255,255,255,.12)';ctx.fillRect(R(topY)-26-viewX*10,topY+eT,5,gh*.7);

  // 주전자 + 커피 줄기
  const kx=cx+40-viewX*20, ky=topY-H*.2;
  const pourOn=S&&S.pour, tilt=pourOn?-.55:-.15;
  ctx.save();ctx.translate(kx,ky);ctx.rotate(tilt);
  const kg=ctx.createLinearGradient(-30,0,40,0);kg.addColorStop(0,'#e8e2da');kg.addColorStop(.4,'#ffffff');kg.addColorStop(1,'#8d8880');
  ctx.fillStyle=kg;ctx.beginPath();ctx.moveTo(-26,-30);ctx.lineTo(30,-30);ctx.quadraticCurveTo(44,10,30,34);ctx.lineTo(-26,34);ctx.quadraticCurveTo(-40,10,-26,-30);ctx.fill();
  ctx.strokeStyle='#cfc8be';ctx.lineWidth=6;ctx.beginPath();ctx.moveTo(-26,10);ctx.quadraticCurveTo(-66,-6,-62,-34);ctx.stroke();   // 주둥이
  ctx.strokeStyle='#5a3a26';ctx.lineWidth=7;ctx.beginPath();ctx.arc(40,4,18,-1.2,1.2);ctx.stroke();                            // 손잡이
  ctx.fillStyle='#5a3a26';ctx.fillRect(-14,-38,36,8);ctx.restore();
  if(pourOn){
    const sx=kx-62*Math.cos(tilt)+34*Math.sin(tilt), sy=ky-62*Math.sin(tilt)-34*Math.cos(tilt)+6;
    const wy=botY-(botY-topY)*S.fill - (S.bulge>.003?Math.min(1.25,S.bulge/Math.max(.3,S.capacity))*gh*.17:0);
    const sg=ctx.createLinearGradient(sx,sy,cx,wy);sg.addColorStop(0,'rgba(120,60,25,.95)');sg.addColorStop(1,'rgba(80,38,14,.95)');
    ctx.strokeStyle=sg;ctx.lineCap='round';ctx.lineWidth=7+Math.sin(S.t*40)*1.2;
    ctx.beginPath();ctx.moveTo(sx,sy);ctx.quadraticCurveTo(sx-6,(sy+wy)/2,cx,wy);ctx.stroke();
    ctx.fillStyle='rgba(150,80,35,.9)';for(const p of S.drops){ctx.beginPath();ctx.arc(cx+p.x,wy+p.y,2.2,0,7);ctx.fill()}
  }
  // 타이밍 링 (초록일 때 탭하면 Perfect)
  if(S&&!S.players[S.cur].bot&&!S.acting&&!S.over&&!S.pour){
    const ph=ringPhase(),rr=26+ph*12,ry=topY-eT-70,on=ph>.72;
    ctx.save();ctx.translate(cx,ry);ctx.scale(1,.45+.1*Math.sin(S.t*2));
    ctx.beginPath();ctx.arc(0,0,rr,0,7);ctx.strokeStyle=on?'rgba(127,227,154,.95)':'rgba(255,213,154,.5)';ctx.lineWidth=5;
    if(on){ctx.shadowColor='#7fe39a';ctx.shadowBlur=20}ctx.stroke();ctx.restore();
    ctx.fillStyle=on?'#7fe39a':'#f3dcc0';ctx.font='800 12px sans-serif';ctx.textAlign='center';ctx.fillText(on?'지금 탭!':'타이밍',cx,ry+4);
  }
  // 김
  for(let i=0;i<3;i++){const x=cx-30+i*30+Math.sin(t*1.3+i)*8,y=topY-eT-20-((t*30+i*40)%90);
    const g=ctx.createRadialGradient(x,y,0,x,y,26);g.addColorStop(0,'rgba(255,255,255,.08)');g.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=g;ctx.fillRect(x-26,y-26,52,52)}
}
window.__surf={get S(){return S},startGame,release};
</script></body></html>
"""

components.html(GAME_HTML, height=800, scrolling=False)
st.caption("화면을 마우스로 움직이거나 폰을 기울이면 컵을 보는 각도가 바뀌어요 · 오른쪽 막대는 넘칠 위험도예요")
