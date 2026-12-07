"""🎮 카페인 러너 3D — 진짜 메뉴 카페인 값으로 하는 달리기 게임."""
import json
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

sys.path.append(str(Path(__file__).resolve().parent.parent))
from menudata import load_menus  # noqa: E402

GAME_HTML = r'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;overflow:hidden;background:#120a06;font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#fff8ef;user-select:none}
#wrap{position:relative;width:100%;height:100%;border-radius:24px;overflow:hidden}
canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none}
.hud{position:absolute;left:0;right:0;top:0;display:flex;gap:10px;padding:12px;align-items:center;z-index:3;pointer-events:none}
.pill{background:#0008;border:1px solid #ffffff26;backdrop-filter:blur(6px);border-radius:14px;padding:8px 12px;font-weight:800;font-size:15px;white-space:nowrap}
.gauge{flex:1;height:22px;background:#0008;border:1px solid #ffffff26;border-radius:12px;position:relative;overflow:hidden}
.zone{position:absolute;top:0;bottom:0;background:#5dff9b33;border-left:2px solid #5dff9b;border-right:2px solid #5dff9b}
.fill{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,#ffd59a,#ff8a4c);transition:width .15s}
.glbl{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;text-shadow:0 1px 2px #000}
.overlay{position:absolute;inset:0;z-index:5;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
  background:radial-gradient(800px 500px at 50% 30%,#4a2a17ee,#120a06f2);padding:20px;text-align:center}
.overlay h1{font-size:clamp(30px,5vw,52px);font-weight:900;letter-spacing:-1px}
.overlay h1 span{background:linear-gradient(90deg,#ffd59a,#ff8a4c);-webkit-background-clip:text;background-clip:text;color:transparent}
.overlay p{opacity:.88;max-width:560px;line-height:1.5}
.modes{display:flex;gap:12px;flex-wrap:wrap;justify-content:center}
.mode{width:170px;padding:14px;border-radius:18px;background:#ffffff12;border:2px solid #ffffff22;cursor:pointer;transition:.2s;text-align:left}
.mode:hover,.mode.on{transform:translateY(-4px);border-color:#ffd59a;background:#ffd59a22}
.mode b{display:block;font-size:17px;margin:4px 0}.mode small{opacity:.8}
.go{margin-top:6px;padding:14px 34px;border:0;border-radius:999px;font-size:18px;font-weight:900;color:#2a160b;cursor:pointer;
  background:linear-gradient(90deg,#ffd59a,#ff9f68);box-shadow:0 8px 30px #ff9f6866;animation:pulse 1.6s infinite}
@media (max-width:560px){.overlay{gap:10px;padding:14px;justify-content:flex-start;padding-top:22px;overflow:auto}
 .overlay p{font-size:13px}.modes{gap:6px;flex-wrap:nowrap}.mode{width:auto;flex:1;padding:8px;text-align:center}
 .mode b{font-size:13px}.mode small{font-size:10.5px;display:block}.go{padding:12px 28px;font-size:16px}
 .pill{padding:6px 8px;font-size:13px}.hud{gap:6px;padding:8px}.glbl{font-size:10.5px}}
@keyframes pulse{50%{transform:scale(1.06)}}
.keys{font-size:13px;opacity:.7}
.result{max-width:520px;width:100%;background:#ffffff10;border:1px solid #ffffff22;border-radius:20px;padding:18px;text-align:left}
.result .big{font-size:46px;font-weight:900;color:#ffd59a;text-align:center}
.result ul{margin:8px 0 0 18px;font-size:14px;opacity:.9}
.toast{position:absolute;left:50%;top:22%;transform:translateX(-50%);z-index:4;font-weight:900;font-size:22px;padding:8px 16px;border-radius:14px;
  background:#000a;opacity:0;transition:opacity .2s;pointer-events:none;white-space:nowrap}
</style></head><body>
<div id="wrap">
  <canvas id="c"></canvas>
  <div class="hud" id="hud" style="display:none">
    <div class="pill" id="clock">09:00</div>
    <div class="gauge"><div class="zone" id="zone"></div><div class="fill" id="fill"></div><div class="glbl" id="glbl">카페인 0mg</div></div>
    <div class="pill" id="score">0점</div>
  </div>
  <div class="toast" id="toast"></div>
  <div class="overlay" id="start">
    <h1>☕ 카페인 <span>러너 3D</span></h1>
    <p>하루(09시→24시)를 달리면서 <b>진짜 메뉴</b>를 먹어요. 컵에 적힌 카페인(mg)은 공식 사이트 값이에요.<br>
       몸속 카페인을 <b style="color:#5dff9b">초록 구간</b>에 맞추면 점수가 올라가고, <b style="color:#ff6b6b">400mg</b>을 넘으면 게임 오버!</p>
    <div class="modes" id="modes"></div>
    <button class="go" id="go">달리기 시작!</button>
    <div class="keys">← → 키 · A D 키 · 화면 좌우 터치 · 밀어서 이동</div>
  </div>
  <div class="overlay" id="end" style="display:none"></div>
</div>
<script>
const DRINKS = __DATA__;   // [{n:이름, b:브랜드, c:카페인mg, k:kcal}]
const BRAND = {"메가MGC커피":"#e9b02e","빽다방":"#4b6fb3","컴포즈커피":"#c8961e"};
const MODES = [
  {id:"allnighter", e:"😵", t:"밤샘 다음 날", d:"졸려 죽겠다! 100~250mg 유지", lo:100, hi:250},
  {id:"normal", e:"🙂", t:"평범한 하루", d:"적당히 깨어 있기 60~180mg", lo:60, hi:180},
  {id:"rested", e:"😴", t:"푹 잔 날", d:"카페인은 조금만 0~80mg", lo:0, hi:80},
];
let mode = MODES[1];
const md = document.getElementById('modes');
MODES.forEach(m=>{const el=document.createElement('div');el.className='mode'+(m===mode?' on':'');
  el.innerHTML=`<div style="font-size:28px">${m.e}</div><b>${m.t}</b><small>${m.d}</small>`;
  el.onclick=()=>{mode=m;[...md.children].forEach(x=>x.classList.remove('on'));el.classList.add('on')};md.appendChild(el)});

const cv=document.getElementById('c'), g=cv.getContext('2d');
let W,H,DPR;
function resize(){DPR=Math.min(2,devicePixelRatio||1);W=cv.width=cv.clientWidth*DPR;H=cv.height=cv.clientHeight*DPR}
resize(); addEventListener('resize',resize);

// ---------- 3D 투영 ----------
const CAM_H=1.4, FOCAL=1.0, LANE_W=1.25;
function proj(x,y,z){ // 월드(x 좌우, y 위, z 앞쪽 거리) → 화면
  const s=FOCAL/z, horizon=H*0.38;
  return {x:W/2 + x*s*W*0.42, y:horizon + (CAM_H-y)*s*H*0.62, s};
}

// ---------- 게임 상태 ----------
let st, running=false, last=0;
function reset(){
  st={t:0, day:60, lane:0, px:0, caf:0, score:0, items:[], parts:[], floats:[], eaten:[], maxCaf:0, spawnT:0,
      speed:9, dist:0, over:null, shake:0, blur:0, inZone:0};
}
function spawn(){
  const lane=[-1,0,1][Math.floor(Math.random()*3)];
  const r=Math.random();
  if(r<0.14){st.items.push({lane,z:60,kind:"water"});return}
  if(r<0.22){st.items.push({lane,z:60,kind:"pillow"});return}
  const d=DRINKS[Math.floor(Math.random()*DRINKS.length)];
  st.items.push({lane,z:60,kind:"drink",d});
}
function toast(msg,color){const t=document.getElementById('toast');t.textContent=msg;t.style.color=color||'#fff';t.style.opacity=1;
  clearTimeout(t._h);t._h=setTimeout(()=>t.style.opacity=0,1500)}

// ---------- 조작 ----------
function moveLane(d){if(!running)return;st.lane=Math.max(-1,Math.min(1,st.lane+d))}
addEventListener('keydown',e=>{if(['ArrowLeft','a','A'].includes(e.key))moveLane(-1);if(['ArrowRight','d','D'].includes(e.key))moveLane(1)});
let tx=null;
cv.addEventListener('pointerdown',e=>{tx=e.clientX});
cv.addEventListener('pointerup',e=>{if(tx===null)return;const dx=e.clientX-tx;
  if(Math.abs(dx)>30)moveLane(dx>0?1:-1);else moveLane(e.clientX<cv.clientWidth/2?-1:1);tx=null});

// ---------- 그리기 도우미 ----------
function drawCup(x,y,s,color,label,sub){ // 3D 느낌 컵 (원기둥 + 뚜껑 + 빨대)
  const w=150*s*DPR, h=190*s*DPR; if(w<2)return;
  g.save(); g.translate(x,y);
  g.fillStyle='rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(0,0,w*.62,w*.16,0,0,7); g.fill(); // 그림자
  const grd=g.createLinearGradient(-w/2,0,w/2,0);
  grd.addColorStop(0,'#cfc3b4');grd.addColorStop(.35,'#ffffff');grd.addColorStop(1,'#a99a88');
  g.fillStyle=grd; g.beginPath(); g.moveTo(-w*.42,0); g.lineTo(-w*.5,-h); g.lineTo(w*.5,-h); g.lineTo(w*.42,0);
  g.ellipse(0,0,w*.42,w*.1,0,0,Math.PI); g.fill();
  g.fillStyle=color; g.fillRect(-w*.47,-h*.68,w*.94,h*.3); // 브랜드 띠
  g.fillStyle='#fff'; g.beginPath(); g.ellipse(0,-h,w*.52,w*.13,0,0,7); g.fill(); // 뚜껑
  g.fillStyle='#e8ddd0'; g.beginPath(); g.ellipse(0,-h-w*.06,w*.4,w*.1,0,0,7); g.fill();
  g.strokeStyle=color; g.lineWidth=Math.max(1,w*.06); g.beginPath(); g.moveTo(w*.08,-h-w*.06); g.lineTo(w*.2,-h-w*.55); g.stroke(); // 빨대
  if(s>0.09&&label){g.fillStyle='#fff';g.font=`900 ${Math.max(9,w*.2)}px sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillText(label,0,-h*.53);
    if(sub&&s>0.16){g.font=`700 ${Math.max(8,w*.11)}px sans-serif`;g.fillStyle='#3a2416';
      const t=sub.length>9?sub.slice(0,9)+'…':sub; g.fillText(t,0,-h*.2)}}
  g.restore();
}
function drawWater(x,y,s){const r=70*s*DPR;g.save();g.translate(x,y);
  g.fillStyle='rgba(0,0,0,.3)';g.beginPath();g.ellipse(0,0,r*.8,r*.2,0,0,7);g.fill();
  const gr=g.createRadialGradient(-r*.3,-r*1.4,r*.1,0,-r,r*1.2);gr.addColorStop(0,'#e8fbff');gr.addColorStop(1,'#3aa8ff');
  g.fillStyle=gr;g.beginPath();g.moveTo(0,-r*2.3);g.bezierCurveTo(r*1.1,-r*1.1,r*.9,0,0,0);g.bezierCurveTo(-r*.9,0,-r*1.1,-r*1.1,0,-r*2.3);g.fill();g.restore()}
function drawPillow(x,y,s){const w=170*s*DPR,h=90*s*DPR;g.save();g.translate(x,y);
  g.fillStyle='rgba(0,0,0,.3)';g.beginPath();g.ellipse(0,0,w*.5,w*.12,0,0,7);g.fill();
  g.fillStyle='#e9e4ff';g.beginPath();g.roundRect(-w/2,-h*1.2,w,h,h*.45);g.fill();
  g.fillStyle='#b8a9ff';g.font=`900 ${Math.max(9,h*.5)}px sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText('Zz',0,-h*.7);g.restore()}

function sky(hour){ // 시간 따라 하늘색 변화 (아침 → 노을 → 밤)
  const k=(hour-9)/15;
  const K=[[0,[120,190,255],[255,226,190]],[.45,[90,170,250],[255,236,200]],[.7,[255,120,90],[255,190,120]],[.85,[90,50,120],[255,140,110]],[1,[20,16,48],[60,40,80]]];
  let i=0; while(i<K.length-2&&k>K[i+1][0])i++;
  const f=Math.min(1,Math.max(0,(k-K[i][0])/(K[i+1][0]-K[i][0])));
  const mix=(a,b)=>a.map((v,j)=>Math.round(v+(b[j]-v)*f)).join(',');
  const gr=g.createLinearGradient(0,0,0,H*.38);
  gr.addColorStop(0,`rgb(${mix(K[i][1],K[i+1][1])})`);gr.addColorStop(1,`rgb(${mix(K[i][2],K[i+1][2])})`);
  g.fillStyle=gr;g.fillRect(0,0,W,H*.38);
  // 해·달
  const sx=W*(.15+.7*k), sy=H*(.32-.22*Math.sin(Math.PI*Math.min(1,k*1.2)));
  g.fillStyle=k<.8?'#fff3c4':'#f4f1ff';g.beginPath();g.arc(sx,sy,H*.05,0,7);g.fill();
  // 빌딩 실루엣 (멀리서 천천히 흐름)
  g.fillStyle=k<.8?'#b9805a':'#1d1428';
  for(let i=0;i<26;i++){const bw=W/16, bx=((i*bw*1.3 - st.dist*2)%(W*2.2)+W*2.2)%(W*2.2)-W*.6;
    const bh=H*(.05+((i*37)%11)/100); g.fillRect(bx,H*.38-bh,bw,bh);
    if(k>.7){g.fillStyle='#ffd59a';for(let j=0;j<3;j++)g.fillRect(bx+bw*.2+j*bw*.25,H*.38-bh*.7,bw*.08,bw*.08);g.fillStyle=k<.8?'#b9805a':'#1d1428'}}
}
function road(){
  const horizon=H*.38;
  const gr=g.createLinearGradient(0,horizon,0,H); gr.addColorStop(0,'#4a3326'); gr.addColorStop(1,'#1d120b');
  g.fillStyle=gr; g.fillRect(0,horizon,W,H-horizon);
  // 도로 판
  const L=[-1.5*LANE_W,1.5*LANE_W];
  const n=proj(L[0],0,60), f=proj(L[1],0,60), a=proj(L[0],0,1.2), b=proj(L[1],0,1.2);
  g.fillStyle='#6b4a36'; g.beginPath(); g.moveTo(n.x,n.y); g.lineTo(f.x,f.y); g.lineTo(b.x,b.y); g.lineTo(a.x,a.y); g.fill();
  // 줄무늬 (속도감)
  for(let i=0;i<40;i++){const z=1.2+((i*1.6 - st.dist)%64+64)%64; if(z>60)continue;
    for(const lx of [-.5*LANE_W,.5*LANE_W]){const p1=proj(lx-.05,0,z),p2=proj(lx+.05,0,z),p3=proj(lx+.05,0,z+.8),p4=proj(lx-.05,0,z+.8);
      g.fillStyle=`rgba(255,226,190,${Math.min(.8,3/z)})`;g.beginPath();g.moveTo(p1.x,p1.y);g.lineTo(p2.x,p2.y);g.lineTo(p3.x,p3.y);g.lineTo(p4.x,p4.y);g.fill()}}
  // 길가 원두 가로등
  for(let i=0;i<12;i++){const z=1.5+((i*5.5 - st.dist)%66+66)%66; if(z>60)continue;
    for(const sx of [-2.4*LANE_W,2.4*LANE_W]){const b0=proj(sx,0,z),t0=proj(sx,2.6,z);
      g.strokeStyle='#2a1a10';g.lineWidth=Math.max(1,.12*b0.s*W*.42);g.beginPath();g.moveTo(b0.x,b0.y);g.lineTo(t0.x,t0.y);g.stroke();
      const r=.35*t0.s*W*.42;g.fillStyle='#7b4a26';g.beginPath();g.ellipse(t0.x,t0.y,r*.75,r,0,0,7);g.fill();
      g.fillStyle=`rgba(255,213,154,${Math.min(.35,1.5/z)})`;g.beginPath();g.arc(t0.x,t0.y,r*2.2,0,7);g.fill()}}
}

// ---------- 루프 ----------
function update(dt){
  st.t+=dt; st.dist+=st.speed*dt;
  const hour=9+15*Math.min(1,st.t/st.day);
  // 몸속 카페인: 반감기 5시간 → 게임 속 1시간 = 4초
  const gameHours=dt*15/st.day;
  st.caf*=Math.pow(.5,gameHours/5);
  st.speed=9+st.t*.06;
  st.spawnT-=dt; if(st.spawnT<=0){spawn(); st.spawnT=Math.max(.38,1.05-st.t*.008)}
  st.px+= (st.lane*LANE_W-st.px)*Math.min(1,dt*14);
  for(const it of st.items){it.z-=st.speed*dt;
    if(!it.hit&&it.z<2.2&&it.z>1.2&&it.lane===st.lane){it.hit=true; eat(it)}}
  st.items=st.items.filter(i=>i.z>.9&&!i.hit);
  const inZone=st.caf>=mode.lo&&st.caf<=mode.hi;
  if(inZone){st.score+=dt*10; st.inZone+=dt}
  st.maxCaf=Math.max(st.maxCaf,st.caf);
  st.shake=st.caf>mode.hi?Math.min(1,(st.caf-mode.hi)/120):0;
  st.blur=(st.caf<mode.lo&&st.t>5)?Math.min(1,(mode.lo-st.caf)/Math.max(40,mode.lo)):0;
  if(st.caf>400){finish("over")}
  if(st.t>=st.day){finish("day")}
  // HUD
  const hh=Math.floor(hour), mm=Math.floor((hour-hh)*60/10)*10;
  document.getElementById('clock').textContent=`${String(hh).padStart(2,'0')}:${String(mm).padStart(2,'0')}`;
  document.getElementById('score').textContent=`${Math.round(st.score)}점`;
  document.getElementById('fill').style.width=Math.min(100,st.caf/400*100)+'%';
  document.getElementById('glbl').textContent=`카페인 ${Math.round(st.caf)}mg ${inZone?'✅ 딱 좋아':st.caf>mode.hi?'⚡ 너무 많아':'😪 졸려'}`;
  for(const p of st.parts){p.x+=p.vx;p.y+=p.vy;p.vy+=.25*DPR;p.life-=dt}
  st.parts=st.parts.filter(p=>p.life>0);
  for(const f of st.floats){f.y-=22*dt*DPR;f.life-=dt}
  st.floats=st.floats.filter(f=>f.life>0);
}
function burst(x,y,color){for(let i=0;i<22;i++)st.parts.push({x,y,vx:(Math.random()-.5)*12*DPR,vy:-Math.random()*10*DPR,life:.7,color})}
function eat(it){
  const p=proj(it.lane*LANE_W,0,1.8);
  if(it.kind==="drink"){const c=it.d.c; st.caf+=c; st.eaten.push(it.d);
    if(st.caf>=mode.lo&&st.caf<=mode.hi)st.score+=30;
    burst(p.x,p.y-60*DPR,BRAND[it.d.b]||'#ffd59a');
    st.floats.push({x:p.x,y:p.y-120*DPR,txt:`+${c}mg ${it.d.n}`,col:'#ffd59a',life:1.8});
    if(st.caf>320)toast('⚠️ 400mg에 가까워요!','#ff6b6b')}
  else if(it.kind==="water"){st.score+=15;burst(p.x,p.y-60*DPR,'#7fd0ff');st.floats.push({x:p.x,y:p.y-120*DPR,txt:'💧 물 한 잔 +15점',col:'#9fdcff',life:1.6})}
  else {st.caf*=.7;burst(p.x,p.y-60*DPR,'#b8a9ff');st.floats.push({x:p.x,y:p.y-120*DPR,txt:'😴 쪽잠! 카페인 -30%',col:'#cfc4ff',life:1.8})}
}
function render(){
  g.save();
  if(st.shake){g.translate((Math.random()-.5)*14*st.shake*DPR,(Math.random()-.5)*10*st.shake*DPR)}
  const hour=9+15*Math.min(1,st.t/st.day);
  sky(hour); road();
  // 먼 것부터 그리기
  const items=[...st.items].sort((a,b)=>b.z-a.z);
  for(const it of items){const p=proj(it.lane*LANE_W,0,it.z);
    if(it.kind==="drink")drawCup(p.x,p.y,p.s,BRAND[it.d.b]||'#c8955a',`${it.d.c}mg`,it.d.n);
    else if(it.kind==="water")drawWater(p.x,p.y,p.s); else drawPillow(p.x,p.y,p.s)}
  // 플레이어 (달리는 컵 캐릭터)
  const pp=proj(st.px,0,1.6), bob=Math.sin(st.t*14)*6*DPR;
  drawCup(pp.x,pp.y+bob*.3,pp.s*1.05,'#6f4e37','나','');
  const w=150*pp.s*1.05*DPR,h=190*pp.s*1.05*DPR;
  g.fillStyle='#2a160b'; // 눈
  const eyeY=pp.y-h*.84+bob*.3, sleepy=st.blur>.5;
  for(const ex of [-w*.15,w*.15]){g.beginPath(); if(sleepy){g.fillRect(pp.x+ex-w*.06,eyeY,w*.12,w*.025)}else{g.arc(pp.x+ex,eyeY,w*.05,0,7);g.fill()}}
  g.strokeStyle='#2a160b';g.lineWidth=Math.max(2,w*.03);g.beginPath();g.arc(pp.x,eyeY+w*.08,w*.08,0.1*Math.PI,.9*Math.PI);g.stroke();
  for(const sd of [-1,1]){g.strokeStyle='#6f4e37';g.lineWidth=w*.07;g.beginPath(); // 다리
    g.moveTo(pp.x+sd*w*.18,pp.y);g.lineTo(pp.x+sd*w*.18+Math.sin(st.t*14+(sd>0?Math.PI:0))*w*.16,pp.y+w*.28);g.stroke()}
  for(const p of st.parts){g.fillStyle=p.color;g.globalAlpha=Math.max(0,p.life/.7);g.beginPath();g.arc(p.x,p.y,5*DPR,0,7);g.fill()}
  g.globalAlpha=1;
  for(const f of st.floats){g.globalAlpha=Math.min(1,f.life*1.5);g.fillStyle=f.col;g.font=`900 ${18*DPR}px sans-serif`;g.textAlign='center';
    g.strokeStyle='#000a';g.lineWidth=4*DPR;g.strokeText(f.txt,f.x,f.y);g.fillText(f.txt,f.x,f.y)}
  g.globalAlpha=1;
  // 졸리면 화면이 어두워지고 눈꺼풀이 내려와요
  if(st.blur>0){g.fillStyle=`rgba(10,5,2,${st.blur*.45})`;g.fillRect(0,0,W,H);
    const lid=H*.18*st.blur*(0.6+0.4*Math.sin(st.t*2)); g.fillStyle='#0c0603';g.fillRect(0,0,W,lid);g.fillRect(0,H-lid,W,lid)}
  if(st.shake>0){g.fillStyle=`rgba(255,60,60,${st.shake*.18})`;g.fillRect(0,0,W,H)}
  g.restore();
}
function loop(ts){if(!running)return;const dt=Math.min(.05,(ts-last)/1000||0);last=ts;update(dt);if(running)render();requestAnimationFrame(loop)}
function idle(ts){if(running)return;st.dist+=.05;render();requestAnimationFrame(idle)}

function finish(why){
  if(!running)return; running=false;
  const left=Math.round(st.caf), sleepOK=left<50;
  const zonePct=Math.round(st.inZone/Math.max(1,st.t)*100);
  const top=Object.values(st.eaten.reduce((m,d)=>{(m[d.n]??={...d,cnt:0}).cnt++;return m},{})).sort((a,b)=>b.cnt-a.cnt).slice(0,5);
  const grade=why==="over"?"💥 카페인 과다":zonePct>70?"🏆 카페인 마스터":zonePct>45?"👍 꽤 잘했어요":"😵 컨디션 관리 실패";
  const end=document.getElementById('end'); end.style.display='flex'; document.getElementById('hud').style.display='none';
  end.innerHTML=`<h1>${grade}</h1>
   <div class="result"><div class="big">${Math.round(st.score)}점</div>
   <p>${why==="over"?"몸속 카페인이 <b style='color:#ff6b6b'>400mg</b>을 넘었어요. 하루 권고량 초과!":`하루 끝! 초록 구간을 <b>${zonePct}%</b> 시간 동안 지켰어요.`}</p>
   <p>🌙 자정에 남은 카페인 <b>${left}mg</b> → ${sleepOK?"푹 잘 수 있어요 😴":"잠들기 어려울 수 있어요 👀"}</p>
   <p>☕ 최고 카페인 ${Math.round(st.maxCaf)}mg · 마신 음료 ${st.eaten.length}잔</p>
   ${top.length?`<ul>${top.map(d=>`<li>${d.b} ${d.n} (${d.c}mg)${d.cnt>1?` ×${d.cnt}`:''}</li>`).join('')}</ul>`:''}</div>
   <button class="go" id="again">다시 달리기</button>`;
  document.getElementById('again').onclick=start;
  requestAnimationFrame(idle);
}
function start(){
  reset(); running=true; last=performance.now();
  document.getElementById('start').style.display='none'; document.getElementById('end').style.display='none';
  document.getElementById('hud').style.display='flex';
  const z=document.getElementById('zone'); z.style.left=(mode.lo/400*100)+'%'; z.style.width=((mode.hi-mode.lo)/400*100)+'%';
  requestAnimationFrame(loop);
}
document.getElementById('go').onclick=start;
reset(); requestAnimationFrame(idle);
window.__game={get st(){return st}, start, finish};
</script></body></html>
'''

st.set_page_config(page_title="카페인 러너 3D", page_icon="🎮", layout="wide")
st.markdown("## 🎮 카페인 러너 3D")
st.caption("컵에 적힌 숫자는 공식 사이트에서 자동으로 모은 실제 카페인(mg)이에요. "
           "게임 속 몸속 카페인은 반감기 5시간으로 줄어들고, 성인 하루 권고량 400mg을 넘으면 끝나요.")

seen, drinks = set(), []
for r in load_menus():
    key = (r["brand"], r["menu_name"])
    if r.get("caffeine") and r["caffeine"] > 0 and key not in seen:
        seen.add(key)
        drinks.append({"n": r["menu_name"], "b": r["brand"], "c": int(round(r["caffeine"])), "k": 0})

if not drinks:
    st.warning("카페인 정보가 있는 메뉴를 아직 못 불러왔어요. data/menus.csv를 확인해 주세요.")
    st.stop()

components.html(GAME_HTML.replace("__DATA__", json.dumps(drinks, ensure_ascii=False)), height=620)
st.caption(f"게임에 나오는 음료 {len(drinks)}종 · ← → 키 또는 화면 좌우를 눌러 차선을 바꿔요 · 💧 물은 점수, 😴 베개는 카페인 -30%")
