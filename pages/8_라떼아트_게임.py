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
const LATTES={
  cafe:{name:'카페라떼',base:['#9a5a2b','#6b3816','#4a240c'],dot:'#b9773f'},
  choco:{name:'초코라떼',base:['#6a3b26','#47251a','#2e160e'],dot:'#7d4a33'},
  matcha:{name:'말차라떼',base:['#8fc256','#5f9332','#3f6b1e'],dot:'#a6d16b'}};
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
const cv=$('cv'),ctx=cv.getContext('2d');let S,R,CX,CY,art,actx,baseC;let tool='pour',milk=1,pouring=null,last=null,steam=[];
document.querySelectorAll('.tool').forEach(t=>t.onclick=()=>{tool=t.dataset.t;document.querySelectorAll('.tool').forEach(x=>x.classList.remove('sel'));t.classList.add('sel')});
function setup(){const w=cv.getBoundingClientRect().width;const D=Math.min(2,devicePixelRatio||1);S=cv.width=cv.height=Math.round(w*D);
 CX=CY=S/2;R=S*.32;
 art=document.createElement('canvas');art.width=art.height=S;actx=art.getContext('2d');
 baseC=document.createElement('canvas');baseC.width=baseC.height=S;const b=baseC.getContext('2d'),L=LATTES[latte];
 const gr=b.createRadialGradient(CX-R*.2,CY-R*.25,R*.05,CX,CY,R);gr.addColorStop(0,L.base[0]);gr.addColorStop(.65,L.base[1]);gr.addColorStop(1,L.base[2]);
 b.fillStyle=gr;b.beginPath();b.arc(CX,CY,R,0,7);b.fill();
 for(let i=0;i<260;i++){const a=Math.random()*7,r=Math.sqrt(Math.random())*R*.95;b.fillStyle=L.dot+'33';b.beginPath();b.arc(CX+Math.cos(a)*r,CY+Math.sin(a)*r,Math.random()*S*.012,0,7);b.fill()}
 milk=1;$('milk').style.width='100%';$('res').style.display='none';$('back').style.display='none';
 $('hint').textContent=goal==='heart'?'팁: 가운데에 꾹 눌러 동그랗게 만든 뒤, ‘가르기’로 위에서 아래로 쭉!':goal==='tulip'?'팁: 위·가운데·아래에 순서대로 동그라미 3개, 마지막에 가르기로 세로선':
   goal==='rosetta'?'팁: 붓기 상태로 아래→위로 좌우로 흔들며 올라가고, 가르기로 세로선':'마음대로 그려 보세요!'}
function pos(e){const r=cv.getBoundingClientRect();return {x:(e.clientX-r.left)/r.width*S,y:(e.clientY-r.top)/r.height*S}}
cv.addEventListener('pointerdown',e=>{e.preventDefault();try{cv.setPointerCapture(e.pointerId)}catch(_){};const p=pos(e);last=p;if(tool==='pour')pouring={p,t:0}});
cv.addEventListener('pointermove',e=>{if(!last)return;const p=pos(e);if(tool==='pour'&&pouring){pouring.p=p}else if(tool==='cut'){cut(last,p)}last=p});
const up=()=>{pouring=null;last=null};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('lostpointercapture',up);
cv.addEventListener('contextmenu',e=>e.preventDefault());

function pourStep(dt){if(!pouring||milk<=0)return;pouring.t+=dt;milk=Math.max(0,milk-dt*.11);$('milk').style.width=(milk*100)+'%';
 const p=pouring.p,r=S*(.02+.075*Math.min(1,Math.sqrt(pouring.t*.9)));
 // 거품: 가운데는 진하고 가장자리는 부드럽게, 붓는 동안 점점 넓어짐
 const g=actx.createRadialGradient(p.x,p.y,0,p.x,p.y,r);g.addColorStop(0,'rgba(255,250,240,.55)');g.addColorStop(.75,'rgba(255,248,236,.35)');g.addColorStop(1,'rgba(255,248,236,0)');
 actx.fillStyle=g;actx.beginPath();actx.arc(p.x,p.y,r,0,7);actx.fill();
 if(Math.random()<.5)steam.push({x:p.x+(Math.random()-.5)*r,y:p.y,life:1})}
// 가르기: 지나간 자리의 거품을 앞으로 끌고 가고, 가는 선을 남겨요 (진짜 라떼아트의 '컷')
const tmp=document.createElement('canvas');
function cut(a,b){const d=Math.hypot(b.x-a.x,b.y-a.y);if(d<1)return;const n=Math.ceil(d/(S*.006)),s=S*.03;tmp.width=tmp.height=Math.ceil(s*2);const t=tmp.getContext('2d');
 let px=a.x,py=a.y;
 for(let i=1;i<=n;i++){const x=a.x+(b.x-a.x)*i/n,y=a.y+(b.y-a.y)*i/n;
  t.clearRect(0,0,tmp.width,tmp.height);t.drawImage(art,px-s,py-s,s*2,s*2,0,0,s*2,s*2);
  actx.save();actx.globalAlpha=.85;actx.beginPath();actx.arc(x,y,s*.8,0,7);actx.clip();actx.drawImage(tmp,x-s,y-s);actx.restore();px=x;py=y}
 actx.save();actx.globalCompositeOperation='destination-out';actx.strokeStyle='rgba(0,0,0,.55)';actx.lineWidth=S*.008;actx.lineCap='round';
 actx.beginPath();actx.moveTo(a.x,a.y);actx.lineTo(b.x,b.y);actx.stroke();actx.restore()}

function draw(){ctx.clearRect(0,0,S,S);
 // 받침 접시 + 그림자 (위에서 내려다본 3D 느낌)
 ctx.fillStyle='rgba(60,30,15,.25)';ctx.beginPath();ctx.ellipse(CX+S*.02,CY+S*.035,S*.48,S*.47,0,0,7);ctx.fill();
 let g=ctx.createRadialGradient(CX-S*.1,CY-S*.12,S*.05,CX,CY,S*.48);g.addColorStop(0,'#ffffff');g.addColorStop(1,'#e9e1d6');ctx.fillStyle=g;ctx.beginPath();ctx.arc(CX,CY,S*.47,0,7);ctx.fill();
 ctx.strokeStyle='#d8cdbf';ctx.lineWidth=S*.004;ctx.beginPath();ctx.arc(CX,CY,S*.43,0,7);ctx.stroke();
 // 손잡이
 ctx.fillStyle='#f4efe8';ctx.beginPath();ctx.ellipse(CX+R*1.2,CY+R*.05,R*.28,R*.14,0,0,7);ctx.fill();ctx.strokeStyle='#d8cdbf';ctx.stroke();
 // 컵 테두리
 g=ctx.createRadialGradient(CX-R*.3,CY-R*.35,R*.2,CX,CY,R*1.13);g.addColorStop(0,'#ffffff');g.addColorStop(.85,'#f1ebe3');g.addColorStop(1,'#cfc4b6');
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(CX,CY,R*1.12,0,7);ctx.fill();
 // 라떼 + 거품
 ctx.save();ctx.beginPath();ctx.arc(CX,CY,R,0,7);ctx.clip();ctx.drawImage(baseC,0,0);ctx.drawImage(art,0,0);
 // 도안 가이드 (점선)
 if(goal!=='free'&&$('res').style.display!=='block'){ctx.save();ctx.translate(CX,CY);ctx.scale(R,R);shape(ctx,goal);ctx.restore();ctx.setLineDash([S*.012,S*.012]);ctx.strokeStyle='rgba(255,255,255,.45)';ctx.lineWidth=S*.004;ctx.stroke();ctx.setLineDash([])}
 // 안쪽 그림자
 g=ctx.createRadialGradient(CX,CY,R*.82,CX,CY,R);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.28)');ctx.fillStyle=g;ctx.fillRect(0,0,S,S);ctx.restore();
 // 반사광
 ctx.strokeStyle='rgba(255,255,255,.8)';ctx.lineWidth=S*.008;ctx.beginPath();ctx.arc(CX,CY,R*1.06,Math.PI*1.1,Math.PI*1.45);ctx.stroke();
 // 우유 피처 + 줄기
 if(pouring&&milk>0){const p=pouring.p;ctx.strokeStyle='rgba(255,250,240,.9)';ctx.lineWidth=S*.012;ctx.beginPath();ctx.moveTo(p.x+S*.06,p.y-S*.16);ctx.quadraticCurveTo(p.x+S*.02,p.y-S*.08,p.x,p.y);ctx.stroke();
  ctx.save();ctx.translate(p.x+S*.09,p.y-S*.2);ctx.rotate(-.6);ctx.fillStyle='#d9dde2';ctx.beginPath();ctx.roundRect(-S*.05,-S*.07,S*.1,S*.13,S*.02);ctx.fill();
  ctx.fillStyle='#eef1f4';ctx.fillRect(-S*.04,-S*.06,S*.03,S*.11);ctx.restore()}
 // 김
 for(const s of steam){s.y-=S*.004;s.life-=.02;const r=S*.04*(1.4-s.life);const sg=ctx.createRadialGradient(s.x,s.y,0,s.x,s.y,r);sg.addColorStop(0,`rgba(255,255,255,${.25*s.life})`);sg.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=sg;ctx.fillRect(s.x-r,s.y-r,r*2,r*2)}
 steam=steam.filter(s=>s.life>0)}
let lt=performance.now();function loop(t){const dt=Math.min(.05,(t-lt)/1000);lt=t;if($("s2").classList.contains("on")&&art&&S){pourStep(dt);draw()}requestAnimationFrame(loop)}requestAnimationFrame(loop);

// 평가: 그린 거품 모양과 도안이 얼마나 겹치는지 (겹친 넓이 ÷ 합친 넓이)
function grade(){const N=80,a=document.createElement('canvas');a.width=a.height=N;const ag=a.getContext('2d');ag.drawImage(art,CX-R,CY-R,R*2,R*2,0,0,N,N);
 const m=document.createElement('canvas');m.width=m.height=N;const mg=m.getContext('2d');mg.translate(N/2,N/2);mg.scale(N/2,N/2);shape(mg,goal);mg.fillStyle='#000';mg.fill();
 const A=ag.getImageData(0,0,N,N).data,M=mg.getImageData(0,0,N,N).data;let inter=0,uni=0,white=0;
 for(let i=0;i<N*N;i++){const x=i%N-N/2,y=Math.floor(i/N)-N/2;if(x*x+y*y>(N/2)*(N/2))continue;const w=A[i*4+3]>110,t=M[i*4+3]>128;if(w)white++;if(w&&t)inter++;if(w||t)uni++}
 return {score:uni?Math.round(Math.min(100,inter/uni*100*1.35)):0,white}}
$('done').onclick=()=>{const r=$('res');let html;
 if(goal==='free'){html=`<div class="st">☕✨</div><div class="sc">멋진 작품!</div><p>${LATTES[latte].name} 자유 라떼아트 완성</p>`}
 else{const {score,white}=grade();const st=score>=80?'★★★':score>=55?'★★☆':score>=30?'★☆☆':'☆☆☆';
  const msg=white<50?'우유를 조금 더 부어 보세요!':score>=80?'바리스타 데뷔해도 되겠어요!':score>=55?'모양이 꽤 닮았어요 👏':'도안 점선을 따라 다시 도전!';
  html=`<div class="st">${st}</div><div class="sc">${score}점</div><p>${LATTES[latte].name} · ${GOALS[goal]} — ${msg}</p>`}
 html+=`<p style="margin-top:8px"><a id="save" download="latte-art.png" style="color:#6F4E37;font-weight:800">📸 사진으로 저장</a></p>`;
 r.innerHTML=html;r.style.display='block';$('back').style.display='block';
 cv.classList.remove('spin');void cv.offsetWidth;cv.classList.add('spin');
 setTimeout(()=>{draw();$('save').href=cv.toDataURL('image/png')},50)};
$('undo').onclick=()=>setup();
$('go').onclick=()=>{art=null;$('s1').classList.remove('on');$('s2').classList.add('on');setTimeout(setup,30)};
$('back').onclick=()=>{$('s2').classList.remove('on');$('s1').classList.add('on')};
window.__latte={get art(){return art},setup,grade,cut,set tool(v){tool=v}};
</script></body></html>"""

components.html(GAME, height=960, scrolling=False)
