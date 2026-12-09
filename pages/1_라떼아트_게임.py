import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="라떼아트 게임", page_icon="🎨", layout="centered")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme  # noqa: E402

theme.page("🎨", "라떼아트 게임", "라떼를 고르고, 우유를 부어서 하트·튤립·로제타를 그려 보세요", scene="steam", height=170)

GAME = r"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;-webkit-touch-callout:none}
body{font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;background:transparent;color:#3E2723;overflow:hidden}
.wrap{max-width:460px;margin:0 auto;padding:4px 8px}
.screen{display:none;flex-direction:column;gap:14px;align-items:stretch}
.screen.on{display:flex}
h2{font-size:22px;font-weight:900;text-align:center;margin-top:6px}
.sub{text-align:center;color:#8a6a55;font-size:14px;margin-top:-6px}
.lattes{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.latte{border:2px solid #f1e4cf;background:#fffaf0;border-radius:22px;padding:12px 6px 10px;text-align:center;cursor:pointer;transition:transform .2s,border-color .2s,box-shadow .2s}
.latte:hover{transform:translateY(-4px) rotateX(8deg)}
.latte.sel{border-color:#6F4E37;box-shadow:0 14px 26px -14px #3e2723}
.latte .cupi{width:74px;height:74px;margin:0 auto 6px;border-radius:50%;border:7px solid #fff;box-shadow:0 8px 14px -6px #0005,inset 0 0 12px #0004}
.latte b{font-size:14px}
.goals{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.goal{border:2px solid #f1e4cf;background:#fffaf0;border-radius:16px;padding:8px 4px;text-align:center;cursor:pointer;font-size:13px;font-weight:800}
.goal.sel{border-color:#6F4E37;background:#f6ead8}
.goal canvas{width:44px;height:44px;display:block;margin:0 auto 4px}
.btn{border:0;border-radius:999px;padding:14px;font-size:17px;font-weight:900;background:linear-gradient(135deg,#8a5a3c,#6F4E37);color:#fff8ef;cursor:pointer;box-shadow:0 5px 0 #3a2618}
.btn:active{transform:translateY(4px);box-shadow:0 1px 0 #3a2618}
.btn.light{background:#f3e6d4;color:#6F4E37;box-shadow:0 5px 0 #d9c4a6}
.stage{position:relative;perspective:900px}
#cv{width:100%;aspect-ratio:1;display:block;touch-action:none;transform-style:preserve-3d;transition:transform .5s}
.tools{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.tool{border:2px solid #f1e4cf;background:#fffaf0;border-radius:18px;padding:10px;text-align:center;cursor:pointer}
.tool b{display:block;font-size:15px}.tool small{font-size:11.5px;color:#8a6a55}
.tool.sel{border-color:#6F4E37;background:#f6ead8}
.row{display:flex;gap:10px}.row>*{flex:1}
.milk{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:800;color:#8a6a55}
.milk .bar{flex:1;height:10px;border-radius:10px;background:#efe2cf;overflow:hidden}.milk .bar i{display:block;height:100%;width:100%;background:linear-gradient(90deg,#fff,#f3e2c6);border-right:2px solid #d9c4a6;transition:width .1s}
.result{display:none;text-align:center;background:#fffaf0;border:1px solid #f1e4cf;border-radius:22px;padding:16px;box-shadow:0 16px 30px -20px #3e2723}
.result .sc{font-size:46px;font-weight:900;color:#6F4E37}.result .st{font-size:26px;letter-spacing:4px}
.result p{font-size:14px;color:#8a6a55;margin-top:4px}
.spin{animation:spin 1.2s cubic-bezier(.2,.8,.2,1)}
@keyframes spin{from{transform:rotateY(0) rotateX(0)}50%{transform:rotateY(180deg) rotateX(20deg) scale(.9)}to{transform:rotateY(360deg)}}
.hint{text-align:center;font-size:12.5px;color:#8a6a55}
</style></head><body><div class="wrap">

<div class="screen on" id="s1">
  <h2>어떤 라떼를 만들까요?</h2><div class="sub">고른 라떼 색 위에 우유 거품으로 그려요</div>
  <div class="lattes" id="lattes"></div>
  <h2 style="font-size:18px;margin-top:4px">무엇을 그릴까요?</h2>
  <div class="goals" id="goals"></div>
  <button class="btn" id="go">라떼 만들기 시작 ☕</button>
</div>

<div class="screen" id="s2">
  <div class="milk">🥛 우유 <div class="bar"><i id="milk"></i></div></div>
  <div class="stage"><canvas id="cv"></canvas></div>
  <div class="tools">
    <div class="tool sel" data-t="pour"><b>🥛 붓기</b><small>꾹 누르면 거품이 퍼져요 · 좌우로 흔들면 무늬</small></div>
    <div class="tool" data-t="cut"><b>〰️ 가르기</b><small>쭉 그으면 거품이 끌려가요 (하트 끝)</small></div>
  </div>
  <div class="row"><button class="btn light" id="undo">↶ 처음부터</button><button class="btn" id="done">완성! 평가받기</button></div>
  <div class="hint" id="hint"></div>
  <div class="result" id="res"></div>
  <button class="btn light" id="back" style="display:none">다른 라떼 만들기</button>
</div>
</div>
<script>
const LATTES={   // 실제 라떼처럼 우유가 섞인 차분한 색
  cafe:{name:'카페라떼',base:['#c49a6c','#a8784b','#7d5232'],dot:'#8f6440'},
  choco:{name:'초코라떼',base:['#9a6b55','#7b4f3d','#583427'],dot:'#6a4434'},
  matcha:{name:'말차라떼',base:['#b9c28c','#9aa76a','#77854a'],dot:'#8c9a5c'}};
const GOALS={heart:'하트',tulip:'튤립',rosetta:'로제타',free:'자유'};
let latte='cafe',goal='heart';
const $=id=>document.getElementById(id);
// 라떼 고르기 카드
for(const [k,v] of Object.entries(LATTES)){const d=document.createElement('div');d.className='latte'+(k===latte?' sel':'');
 d.innerHTML=`<div class="cupi" style="background:radial-gradient(circle at 40% 35%,${v.base[0]},${v.base[1]} 60%,${v.base[2]})"></div><b>${v.name}</b>`;
 d.onclick=()=>{latte=k;document.querySelectorAll('.latte').forEach(x=>x.classList.remove('sel'));d.classList.add('sel')};$('lattes').appendChild(d)}
for(const [k,v] of Object.entries(GOALS)){const d=document.createElement('div');d.className='goal'+(k===goal?' sel':'');
 const c=document.createElement('canvas');c.width=c.height=88;d.appendChild(c);d.append(v);
 if(k!=='free'){const g=c.getContext('2d');g.fillStyle='#6F4E37';g.beginPath();g.arc(44,44,42,0,7);g.fill();g.save();g.translate(44,44);g.scale(42,42);shape(g,k);g.fillStyle='#fff8ec';g.fill();g.restore()}
 else{const g=c.getContext('2d');g.fillStyle='#6F4E37';g.beginPath();g.arc(44,44,42,0,7);g.fill();g.fillStyle='#fff8ec';g.font='900 30px sans-serif';g.textAlign='center';g.fillText('?',44,55)}
 d.onclick=()=>{goal=k;document.querySelectorAll('.goal').forEach(x=>x.classList.remove('sel'));d.classList.add('sel')};$('goals').appendChild(d)}

// 도안 모양 (반지름 1 기준 좌표)
function shape(g,k){g.beginPath();
 if(k==='heart'){g.moveTo(0,.62);g.bezierCurveTo(-.25,.4,-.72,.12,-.62,-.22);g.bezierCurveTo(-.54,-.52,-.16,-.56,0,-.28);g.bezierCurveTo(.16,-.56,.54,-.52,.62,-.22);g.bezierCurveTo(.72,.12,.25,.4,0,.62)}
 else if(k==='tulip'){for(const [y,r] of [[-.36,.26],[-.02,.33],[.34,.4]]){g.moveTo(r,y);g.ellipse(0,y,r,r*.62,0,0,Math.PI*2)}g.rect(-.035,-.62,.07,1.2)}
 else if(k==='rosetta'){for(let i=0;i<8;i++){const y=-.5+i*.135,w=.12+i*.055;g.moveTo(w,y);g.ellipse(0,y,w,.07,0,0,Math.PI*2)}g.rect(-.03,-.6,.06,1.2)}
}

// ---------------- 게임 화면 ----------------
// 거품은 수천 개의 작은 우유 입자로 계산해요.
//  · 붓기: 붓는 곳에서 입자가 생기고, 이미 있던 거품을 바깥으로 밀어냄 (진짜 라떼처럼 동그랗게 퍼짐)
//  · 가르기: 손가락이 지나가는 길의 거품을 그 방향으로 끌고 감 → 하트 끝, 로제타 줄기
//  · 그리기: 작은 캔버스에 입자를 찍고 크게 늘려서 부드럽고 크리미한 거품으로 보이게 함
const cv=$('cv'),ctx=cv.getContext('2d');let S,R,CX,CY,baseC,wood,P=[],foam,fctx,FN=110;
let tool='pour',milk=1,pouring=null,last=null,lastT=0,steam=[];const MAXP=4200;
document.querySelectorAll('.tool').forEach(t=>t.onclick=()=>{tool=t.dataset.t;document.querySelectorAll('.tool').forEach(x=>x.classList.remove('sel'));t.classList.add('sel')});
const sprite=document.createElement('canvas');sprite.width=sprite.height=16;{const g=sprite.getContext('2d'),gr=g.createRadialGradient(8,8,0,8,8,8);
 gr.addColorStop(0,'rgba(255,250,240,1)');gr.addColorStop(.5,'rgba(255,249,238,.9)');gr.addColorStop(1,'rgba(255,248,236,0)');g.fillStyle=gr;g.fillRect(0,0,16,16)}
function makeWood(){wood=document.createElement('canvas');wood.width=wood.height=S;const w=wood.getContext('2d');
 // 카페 원목 카운터 (나뭇결) + 위에서 내려오는 조명
 const g=w.createLinearGradient(0,0,S,S);g.addColorStop(0,'#a8764b');g.addColorStop(1,'#7a4f2e');w.fillStyle=g;w.fillRect(0,0,S,S);
 for(let i=0;i<70;i++){const y=Math.random()*S,a=.04+Math.random()*.08;w.strokeStyle=Math.random()<.5?`rgba(60,30,12,${a})`:`rgba(255,220,180,${a*.7})`;
  w.lineWidth=1+Math.random()*S*.006;w.beginPath();w.moveTo(0,y);const k=(Math.random()-.5)*S*.06;
  w.bezierCurveTo(S*.3,y+k,S*.6,y-k,S,y+k*.5);w.stroke()}
 for(let i=0;i<5;i++){const x=Math.random()*S,y=Math.random()*S;w.strokeStyle='rgba(60,30,12,.12)';w.lineWidth=S*.003;
  for(let r=S*.01;r<S*.05;r+=S*.008){w.beginPath();w.ellipse(x,y,r*2.4,r,0,0,7);w.stroke()}}   // 옹이
 const L=w.createRadialGradient(S*.45,S*.35,S*.1,S*.5,S*.5,S*.8);L.addColorStop(0,'rgba(255,236,200,.25)');L.addColorStop(1,'rgba(30,12,4,.45)');w.fillStyle=L;w.fillRect(0,0,S,S)}
function setup(){const w=cv.getBoundingClientRect().width;const D=Math.min(2,devicePixelRatio||1);S=cv.width=cv.height=Math.round(w*D);
 CX=CY=S/2;R=S*.3;P=[];foam=document.createElement('canvas');foam.width=foam.height=FN;fctx=foam.getContext('2d');makeWood();
 baseC=document.createElement('canvas');baseC.width=baseC.height=S;const b=baseC.getContext('2d'),L=LATTES[latte];
 const gr=b.createRadialGradient(CX-R*.15,CY-R*.2,R*.05,CX,CY,R);gr.addColorStop(0,L.base[0]);gr.addColorStop(.7,L.base[1]);gr.addColorStop(1,L.base[2]);
 b.fillStyle=gr;b.beginPath();b.arc(CX,CY,R,0,7);b.fill();
 for(let i=0;i<900;i++){const a=Math.random()*7,r=Math.sqrt(Math.random())*R;b.fillStyle=L.dot+'14';b.beginPath();b.arc(CX+Math.cos(a)*r,CY+Math.sin(a)*r,S*(.004+Math.random()*.01),0,7);b.fill()}
 milk=1;$('milk').style.width='100%';$('res').style.display='none';$('back').style.display='none';
 $('hint').textContent=goal==='heart'?'팁: 가운데에 꾹 눌러 동그랗게 키운 뒤, ‘가르기’로 위에서 아래로 한 번에 쭉!':goal==='tulip'?'팁: 아래→가운데→위 순서로 동그라미 3개, 마지막에 가르기로 아래까지 쭉':
   goal==='rosetta'?'팁: 붓기로 아래에서 위로 좌우로 흔들며 올라가고, 가르기로 세로선 한 번':'마음대로 그려 보세요!'}
function pos(e){const r=cv.getBoundingClientRect();return {x:((e.clientX-r.left)/r.width*S-CX)/R,y:((e.clientY-r.top)/r.height*S-CY)/R}}   // 컵 안 좌표(-1~1)
cv.addEventListener('pointerdown',e=>{e.preventDefault();try{cv.setPointerCapture(e.pointerId)}catch(_){};const p=pos(e);last=p;lastT=performance.now();if(tool==='pour')pouring={p,t:0}});
cv.addEventListener('pointermove',e=>{if(!last)return;const p=pos(e);if(tool==='pour'&&pouring)pouring.p=p;else if(tool==='cut')cut(last,p);last=p});
const up=()=>{pouring=null;last=null};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('lostpointercapture',up);
cv.addEventListener('contextmenu',e=>e.preventDefault());

function pourStep(dt){if(!pouring||milk<=0)return;pouring.t+=dt;milk=Math.max(0,milk-dt*.1);$('milk').style.width=(milk*100)+'%';
 const p=pouring.p;if(p.x*p.x+p.y*p.y>1)return;
 const push=.9*dt*(0.6+Math.min(1,pouring.t));
 for(const q of P){const dx=q.x-p.x,dy=q.y-p.y,d=Math.hypot(dx,dy)+1e-4;if(d<.6){const f=push*(1-d/.6)/d;q.vx+=dx*f*3;q.vy+=dy*f*3}}   // 새 거품이 옛 거품을 밀어냄
 const n=Math.round(170*dt*(1+Math.min(1.2,pouring.t)));
 for(let i=0;i<n&&P.length<MAXP;i++){const a=Math.random()*7,r=Math.random()*.05;P.push({x:p.x+Math.cos(a)*r,y:p.y+Math.sin(a)*r,vx:Math.cos(a)*.15,vy:Math.sin(a)*.15})}
 if(Math.random()<.4)steam.push({x:CX+p.x*R,y:CY+p.y*R,life:1})}
function cut(a,b){const now=performance.now(),dt=Math.max(8,now-lastT)/1000;lastT=now;const mx=b.x-a.x,my=b.y-a.y,len=Math.hypot(mx,my);if(len<1e-4)return;
 const vx=mx/dt,vy=my/dt,W=.09;
 for(const q of P){ // 선분까지 거리
  const t=Math.max(0,Math.min(1,((q.x-a.x)*mx+(q.y-a.y)*my)/(len*len))),cx=a.x+mx*t,cy=a.y+my*t,d=Math.hypot(q.x-cx,q.y-cy);
  if(d<W){const f=(1-d/W)**1.5*.55;q.vx+=(vx-q.vx)*f;q.vy+=(vy-q.vy)*f}}}
function physics(dt){const k=Math.pow(.02,dt);   // 마찰: 1초면 거의 멈춤
 for(const q of P){q.x+=q.vx*dt;q.y+=q.vy*dt;q.vx*=k;q.vy*=k;const r=Math.hypot(q.x,q.y);if(r>.97){q.x*=.97/r;q.y*=.97/r;q.vx*=.3;q.vy*=.3}}}
function renderFoam(){fctx.clearRect(0,0,FN,FN);const h=FN/2,sz=FN*.1;
 for(const q of P)fctx.drawImage(sprite,h+q.x*h-sz/2,h+q.y*h-sz/2,sz,sz)}
function draw(){ctx.clearRect(0,0,S,S);ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';ctx.drawImage(wood,0,0);
 // 받침 접시 (그림자 + 도자기)
 ctx.fillStyle='rgba(25,10,3,.35)';ctx.beginPath();ctx.ellipse(CX+S*.025,CY+S*.035,S*.43,S*.42,0,0,7);ctx.fill();
 let g=ctx.createRadialGradient(CX-S*.12,CY-S*.14,S*.05,CX,CY,S*.43);g.addColorStop(0,'#fdfbf8');g.addColorStop(1,'#e4ddd3');ctx.fillStyle=g;ctx.beginPath();ctx.arc(CX,CY,S*.42,0,7);ctx.fill();
 ctx.strokeStyle='rgba(150,130,110,.25)';ctx.lineWidth=S*.003;ctx.beginPath();ctx.arc(CX,CY,S*.38,0,7);ctx.stroke();
 // 티스푼
 ctx.save();ctx.translate(CX+S*.3,CY+S*.26);ctx.rotate(-.75);ctx.fillStyle='#c9ccd1';ctx.beginPath();ctx.ellipse(0,0,S*.028,S*.042,0,0,7);ctx.fill();ctx.fillRect(-S*.006,S*.035,S*.012,S*.13);
 ctx.fillStyle='rgba(255,255,255,.6)';ctx.beginPath();ctx.ellipse(-S*.008,-S*.01,S*.008,S*.018,0,0,7);ctx.fill();ctx.restore();
 // 손잡이 + 컵
 ctx.fillStyle='rgba(25,10,3,.25)';ctx.beginPath();ctx.ellipse(CX+R*1.42,CY+R*.12,R*.26,R*.13,0,0,7);ctx.fill();
 ctx.fillStyle='#f6f2ec';ctx.beginPath();ctx.ellipse(CX+R*1.38,CY+R*.04,R*.26,R*.13,0,0,7);ctx.fill();
 g=ctx.createRadialGradient(CX-R*.35,CY-R*.4,R*.2,CX,CY,R*1.18);g.addColorStop(0,'#ffffff');g.addColorStop(.8,'#efe9e1');g.addColorStop(1,'#cdc3b6');
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(CX,CY,R*1.16,0,7);ctx.fill();
 // 라떼 + 거품
 ctx.save();ctx.beginPath();ctx.arc(CX,CY,R,0,7);ctx.clip();ctx.drawImage(baseC,0,0);
 renderFoam();
 ctx.globalAlpha=.35;ctx.drawImage(foam,CX-R+S*.004,CY-R+S*.006,R*2,R*2);ctx.globalCompositeOperation='multiply';ctx.globalAlpha=.25;ctx.drawImage(foam,CX-R+S*.004,CY-R+S*.006,R*2,R*2);   // 거품 가장자리 살짝 그늘
 ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;ctx.drawImage(foam,CX-R,CY-R,R*2,R*2);
 if(goal!=='free'&&$('res').style.display!=='block'){ctx.save();ctx.translate(CX,CY);ctx.scale(R,R);shape(ctx,goal);ctx.restore();ctx.strokeStyle='rgba(255,255,255,.22)';ctx.lineWidth=S*.003;ctx.stroke()}
 g=ctx.createRadialGradient(CX,CY,R*.8,CX,CY,R);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(40,20,8,.3)');ctx.fillStyle=g;ctx.fillRect(0,0,S,S);ctx.restore();
 ctx.strokeStyle='rgba(255,255,255,.85)';ctx.lineWidth=S*.007;ctx.beginPath();ctx.arc(CX,CY,R*1.09,Math.PI*1.1,Math.PI*1.45);ctx.stroke();
 // 스팀 피처 + 우유 줄기
 if(pouring&&milk>0){const px=CX+pouring.p.x*R,py=CY+pouring.p.y*R;ctx.strokeStyle='rgba(255,250,240,.92)';ctx.lineWidth=S*.011;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(px+S*.05,py-S*.14);ctx.quadraticCurveTo(px+S*.015,py-S*.07,px,py);ctx.stroke();
  ctx.save();ctx.translate(px+S*.085,py-S*.19);ctx.rotate(-.65);const mg=ctx.createLinearGradient(-S*.05,0,S*.05,0);mg.addColorStop(0,'#aeb4bb');mg.addColorStop(.45,'#f2f4f6');mg.addColorStop(1,'#9aa1a9');
  ctx.fillStyle=mg;ctx.beginPath();ctx.moveTo(-S*.045,-S*.07);ctx.lineTo(S*.045,-S*.07);ctx.lineTo(S*.055,S*.06);ctx.lineTo(-S*.055,S*.06);ctx.closePath();ctx.fill();
  ctx.beginPath();ctx.moveTo(-S*.045,S*.06);ctx.lineTo(-S*.07,S*.085);ctx.lineTo(-S*.03,S*.06);ctx.fill();ctx.restore()}
 for(const s of steam){s.y-=S*.004;s.life-=.02;const r=S*.04*(1.4-s.life);const sg=ctx.createRadialGradient(s.x,s.y,0,s.x,s.y,r);sg.addColorStop(0,`rgba(255,255,255,${.2*s.life})`);sg.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=sg;ctx.fillRect(s.x-r,s.y-r,r*2,r*2)}
 steam=steam.filter(s=>s.life>0)}
let lt=performance.now();function loop(t){const dt=Math.min(.05,(t-lt)/1000);lt=t;if($("s2").classList.contains("on")&&baseC&&S){pourStep(dt);physics(dt);draw()}requestAnimationFrame(loop)}requestAnimationFrame(loop);

// 평가: 그린 거품 모양과 도안이 얼마나 겹치는지 (겹친 넓이 ÷ 합친 넓이)
function grade(){const N=FN;renderFoam();const A=fctx.getImageData(0,0,N,N).data;
 const m=document.createElement('canvas');m.width=m.height=N;const mg=m.getContext('2d');mg.translate(N/2,N/2);mg.scale(N/2,N/2);shape(mg,goal);mg.fillStyle='#000';mg.fill();
 const M=mg.getImageData(0,0,N,N).data;let inter=0,uni=0,white=0;
 for(let i=0;i<N*N;i++){const x=i%N-N/2,y=Math.floor(i/N)-N/2;if(x*x+y*y>(N/2)*(N/2))continue;const w=A[i*4+3]>170,t=M[i*4+3]>128;if(w)white++;if(w&&t)inter++;if(w||t)uni++}
 return {score:uni?Math.round(Math.min(100,inter/uni*100*1.35)):0,white}}
$('done').onclick=()=>{const r=$('res');let html;
 if(goal==='free'){html=`<div class="st">☕✨</div><div class="sc">멋진 작품!</div><p>${LATTES[latte].name} 자유 라떼아트 완성</p>`}
 else{const {score,white}=grade();const st=score>=80?'★★★':score>=55?'★★☆':score>=30?'★☆☆':'☆☆☆';
  const msg=white<150?'우유를 조금 더 부어 보세요!':score>=80?'바리스타 데뷔해도 되겠어요!':score>=55?'모양이 꽤 닮았어요 👏':'도안 점선을 따라 다시 도전!';
  html=`<div class="st">${st}</div><div class="sc">${score}점</div><p>${LATTES[latte].name} · ${GOALS[goal]} — ${msg}</p>`}
 html+=`<p style="margin-top:8px"><a id="save" download="latte-art.png" style="color:#6F4E37;font-weight:800">📸 사진으로 저장</a></p>`;
 r.innerHTML=html;r.style.display='block';$('back').style.display='block';
 cv.classList.remove('spin');void cv.offsetWidth;cv.classList.add('spin');
 setTimeout(()=>{draw();$('save').href=cv.toDataURL('image/png')},50)};
$('undo').onclick=()=>setup();
$('go').onclick=()=>{baseC=null;$('s1').classList.remove('on');$('s2').classList.add('on');setTimeout(setup,30)};
$('back').onclick=()=>{$('s2').classList.remove('on');$('s1').classList.add('on')};
window.__latte={get P(){return P},setup,grade};
</script></body></html>"""

components.html(GAME, height=960, scrolling=False)
