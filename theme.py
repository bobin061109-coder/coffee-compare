"""앱 전체 공통 디자인: 움직이는 배경, 유리 카드, 3D 기울기, 페이지마다 3D 헤더.

사용법 (페이지 맨 위, set_page_config 바로 다음):
    import theme
    theme.page("🌤️", "날씨 맞춤 추천", "지금 날씨를 읽고 어울리는 음료를 골라요", scene="rain")
첫 화면(app.py)처럼 헤더가 따로 있으면 theme.style() 만 부르면 돼요.
"""
import html as _html

import streamlit as st
import streamlit.components.v1 as components

CSS = """
<style>
:root{--cp-espresso:#2a160b;--cp-brown:#6F4E37;--cp-caramel:#c8955a;--cp-cream:#FFF8EF;--cp-glow:#ffb36b}
.stApp{isolation:isolate;background:linear-gradient(160deg,#fbf4e8 0%,#f5e8d6 45%,#efdcc4 100%) fixed}
.stApp::before{content:"";position:fixed;inset:-25%;z-index:-1;pointer-events:none;filter:blur(30px);
  background:radial-gradient(circle at 18% 28%,#ffd59a88,transparent 32%),radial-gradient(circle at 82% 18%,#e7b98577,transparent 30%),
             radial-gradient(circle at 70% 82%,#c8955a55,transparent 34%),radial-gradient(circle at 28% 78%,#ffe7c788,transparent 30%);
  animation:cpDrift 26s ease-in-out infinite alternate}
@keyframes cpDrift{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(4%,-3%) rotate(8deg)}100%{transform:translate(-4%,3%) rotate(-6deg)}}
[data-testid="stHeader"]{background:transparent}
.block-container,[data-testid="stMainBlockContainer"]{padding-top:2.2rem}

/* 등장 애니메이션 */
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div{animation:cpRise .6s cubic-bezier(.2,.8,.2,1) both}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div:nth-child(2){animation-delay:.05s}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div:nth-child(3){animation-delay:.1s}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div:nth-child(4){animation-delay:.15s}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div:nth-child(5){animation-delay:.2s}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]>div:nth-child(n+6){animation-delay:.25s}
@keyframes cpRise{from{opacity:0;transform:translateY(18px) scale(.985)}to{opacity:1;transform:none}}

/* 유리 카드 + 3D 기울기 (기울기 값은 아래 스크립트가 마우스 위치로 넣어줘요) */
.cp-card,[data-testid="stMetric"],[data-testid="stExpander"] details,[data-testid="stAlert"]>div{
  background:rgba(255,252,246,.62)!important;-webkit-backdrop-filter:blur(14px) saturate(1.3);backdrop-filter:blur(14px) saturate(1.3);
  border:1px solid rgba(255,255,255,.85)!important;border-radius:20px!important;
  box-shadow:0 1px 0 #fff inset,0 18px 40px -22px rgba(62,39,35,.55),0 4px 12px -6px rgba(62,39,35,.18)!important;
  transform:perspective(900px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg)) translateY(var(--ty,0px));
  transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s;will-change:transform}
.cp-card:hover,[data-testid="stMetric"]:hover{--ty:-4px;box-shadow:0 1px 0 #fff inset,0 30px 60px -24px rgba(62,39,35,.6),0 0 0 1px #ffd59a88!important}
[data-testid="stMetric"]{padding:14px 16px}
[data-testid="stMetricValue"]{font-weight:900!important;background:linear-gradient(90deg,#6F4E37,#c8742f);-webkit-background-clip:text;background-clip:text;color:transparent!important}
.cp-card img,[data-testid="stImage"] img{border-radius:14px;transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.cp-card:hover img{transform:scale(1.06) translateZ(20px)}

/* 버튼: 눌리는 3D 버튼 */
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button,[data-testid="stLinkButton"]>a,[data-testid="stPageLink"] a{
  border:0!important;border-radius:999px!important;font-weight:800!important;color:#fff8ef!important;
  background:linear-gradient(135deg,#8a5a3c,#6F4E37 55%,#4E3626)!important;box-shadow:0 5px 0 #3a2618,0 12px 22px -10px #4E3626!important;
  transition:transform .12s,box-shadow .12s,filter .2s!important}
.stButton>button p,.stDownloadButton>button p,[data-testid="stLinkButton"]>a p,[data-testid="stPageLink"] a p,[data-testid="stPageLink"] a span{color:#fff8ef!important}
.stButton>button:hover,[data-testid="stLinkButton"]>a:hover,[data-testid="stPageLink"] a:hover{transform:translateY(-2px);filter:brightness(1.08)}
.stButton>button:active,[data-testid="stLinkButton"]>a:active{transform:translateY(4px)!important;box-shadow:0 1px 0 #3a2618!important}

/* 탭: 떠 있는 알약 */
[data-baseweb="tab-list"]{gap:8px;background:transparent}
[data-baseweb="tab"]{border-radius:999px!important;padding:8px 16px!important;background:rgba(255,255,255,.55)!important;
  border:1px solid #ffffffcc!important;transition:transform .2s,background .2s}
[data-baseweb="tab"]:hover{transform:translateY(-2px)}
[data-baseweb="tab"][aria-selected="true"]{background:linear-gradient(135deg,#8a5a3c,#6F4E37)!important;box-shadow:0 8px 18px -8px #6F4E37}
[data-baseweb="tab"][aria-selected="true"] p{color:#fff8ef!important}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none}

/* 사이드바 */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#fff8efcc,#f3e3cdcc)!important;-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
[data-testid="stSidebarNav"] a{border-radius:12px;transition:transform .2s,background .2s}
[data-testid="stSidebarNav"] a:hover{transform:translateX(4px);background:#ffffffaa}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:linear-gradient(135deg,#8a5a3c,#6F4E37)}
[data-testid="stSidebarNav"] a[aria-current="page"] span{color:#fff8ef!important}

/* 입력칸 */
[data-baseweb="select"]>div,[data-baseweb="input"],.stTextInput input{border-radius:14px!important}

/* 마우스 따라다니는 빛 */
#cp-glow{position:fixed;left:0;top:0;width:420px;height:420px;margin:-210px 0 0 -210px;border-radius:50%;pointer-events:none;z-index:0;
  background:radial-gradient(circle,#ffcf8f44,transparent 62%);transition:transform .18s ease-out;mix-blend-mode:multiply}
.element-container:has(iframe[height="0"]),[data-testid="stElementContainer"]:has(iframe[height="0"]){display:none}
@media (hover:none){#cp-glow{display:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""

# 부모 문서(앱 화면)에 붙는 스크립트: 카드 찾기 + 3D 기울기 + 마우스 빛
ENHANCER = r"""
<script>
(function(){
 try{
  const P=window.parent, D=P.document;
  if(P.__cpFx) return; P.__cpFx=true;
  const glow=D.createElement('div'); glow.id='cp-glow'; D.body.appendChild(glow);
  const SEL='.cp-card,[data-testid="stMetric"]';
  function mark(){
    D.querySelectorAll('[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stVerticalBlock"]').forEach(el=>{
      if(el.__cpChecked) return; el.__cpChecked=true;
      const cs=P.getComputedStyle(el);
      if(parseFloat(cs.borderTopWidth)>=1 && parseFloat(cs.borderTopLeftRadius)>2) el.classList.add('cp-card');
    });
  }
  let t=null; new P.MutationObserver(()=>{clearTimeout(t);t=setTimeout(mark,120)}).observe(D.body,{childList:true,subtree:true});
  mark();
  let cur=null;
  D.addEventListener('pointermove',e=>{
    glow.style.transform=`translate(${e.clientX}px,${e.clientY}px)`;
    const el=e.target.closest&&e.target.closest(SEL);
    if(cur&&cur!==el){cur.style.removeProperty('--rx');cur.style.removeProperty('--ry');}
    cur=el; if(!el) return;
    const r=el.getBoundingClientRect(), x=(e.clientX-r.left)/r.width-.5, y=(e.clientY-r.top)/r.height-.5;
    el.style.setProperty('--ry',(x*10).toFixed(2)+'deg'); el.style.setProperty('--rx',(-y*10).toFixed(2)+'deg');
  },{passive:true});
 }catch(err){}
})();
</script>
"""

SCENES = {"beans", "rain", "snow", "sun", "night", "steam", "water", "spark"}


def style():
    """CSS + 부모 문서 효과만 넣기 (헤더 없이)."""
    st.markdown(CSS, unsafe_allow_html=True)
    components.html(ENHANCER, height=0)


def page(emoji, title, subtitle="", scene="beans", height=190):
    """공통 스타일 + 3D 헤더 (회전하는 3D 큐브 + 장면 효과)."""
    st.markdown(CSS, unsafe_allow_html=True)
    scene = scene if scene in SCENES else "beans"
    doc = (HEADER.replace("__EMOJI__", _html.escape(emoji)).replace("__TITLE__", _html.escape(title))
           .replace("__SUB__", _html.escape(subtitle)).replace("__SCENE__", scene))
    components.html(doc + ENHANCER, height=height)


HEADER = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:transparent;font-family:-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;overflow:hidden}
.hd{position:relative;height:calc(100% - 8px);margin:2px 4px;border-radius:26px;overflow:hidden;color:#fff8ef;
  background:radial-gradient(700px 300px at 85% 0%,#8a5232,transparent 60%),linear-gradient(120deg,#2a160b,#4a2a17 55%,#6b3d22);
  box-shadow:0 18px 40px -18px #2a160bcc,inset 0 1px 0 #ffffff22}
.hd::before{content:"";position:absolute;inset:-40%;filter:blur(20px);
  background:radial-gradient(circle at 30% 40%,#ff9f6840,transparent 30%),radial-gradient(circle at 75% 60%,#ffd59a30,transparent 28%);
  animation:blob 12s ease-in-out infinite alternate}
@keyframes blob{to{transform:translate(12%,-8%) scale(1.15)}}
canvas{position:absolute;inset:0;width:100%;height:100%}
.txt{position:absolute;left:28px;top:50%;transform:translateY(-50%);max-width:62%;z-index:2}
h1{font-size:clamp(24px,3.6vw,40px);font-weight:900;letter-spacing:-1px;line-height:1.1;
  background:linear-gradient(90deg,#fff8ef,#ffd59a,#ff9f68,#fff8ef);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;
  animation:shine 6s linear infinite}
@keyframes shine{to{background-position:300% 0}}
p{margin-top:8px;font-size:clamp(12px,1.5vw,15px);opacity:.85;line-height:1.45}
.stage{position:absolute;right:7%;top:50%;width:120px;height:120px;margin-top:-60px;perspective:600px;z-index:2}
.tilt{width:100%;height:100%;transform-style:preserve-3d;transition:transform .3s ease-out}
.cube{position:absolute;inset:18px;transform-style:preserve-3d;animation:turn 9s linear infinite}
@keyframes turn{from{transform:rotateX(-18deg) rotateY(0)}to{transform:rotateX(-18deg) rotateY(360deg)}}
.f{position:absolute;inset:0;border-radius:18px;display:flex;align-items:center;justify-content:center;font-size:44px;
  background:linear-gradient(145deg,#ffffff38,#ffffff10);border:1px solid #ffffff55;-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);
  box-shadow:inset 0 0 20px #ffd59a33}
.f1{transform:translateZ(42px)}.f2{transform:rotateY(180deg) translateZ(42px)}.f3{transform:rotateY(90deg) translateZ(42px)}
.f4{transform:rotateY(-90deg) translateZ(42px)}.f5{transform:rotateX(90deg) translateZ(42px)}.f6{transform:rotateX(-90deg) translateZ(42px)}
.ring{position:absolute;inset:-10px;border-radius:50%;border:2px solid #ffd59a66;transform:rotateX(72deg);animation:orbit 5s linear infinite}
.ring.r2{inset:-26px;border-color:#ff9f6844;animation-duration:8s;animation-direction:reverse}
@keyframes orbit{to{transform:rotateX(72deg) rotateZ(360deg)}}
.ring::after{content:"";position:absolute;top:-6px;left:50%;width:10px;height:10px;border-radius:50%;background:#ffd59a;box-shadow:0 0 14px #ffd59a}
.shadow{position:absolute;left:15%;right:15%;bottom:-22px;height:14px;border-radius:50%;background:#0006;filter:blur(8px);animation:sh 3s ease-in-out infinite}
.float{position:absolute;inset:0;transform-style:preserve-3d;animation:bob 3s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-10px)}}@keyframes sh{50%{transform:scale(.8);opacity:.6}}
@media (max-width:560px){.txt{left:18px;max-width:64%}.stage{right:-6px;transform:scale(.62)}p{font-size:12px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body>
<div class="hd" id="hd"><canvas id="c"></canvas>
 <div class="txt"><h1>__TITLE__</h1><p>__SUB__</p></div>
 <div class="stage"><div class="tilt" id="tilt"><div class="float">
  <div class="ring"></div><div class="ring r2"></div>
  <div class="cube"><div class="f f1">__EMOJI__</div><div class="f f2">__EMOJI__</div><div class="f f3">☕</div>
   <div class="f f4">☕</div><div class="f f5"></div><div class="f f6"></div></div>
 </div><div class="shadow"></div></div></div>
</div>
<script>
const SCENE="__SCENE__", cv=document.getElementById('c'), g=cv.getContext('2d');
let W,H,D=Math.min(2,devicePixelRatio||1);
function rs(){W=cv.width=cv.clientWidth*D;H=cv.height=cv.clientHeight*D}rs();addEventListener('resize',rs);
const N={rain:120,snow:70,beans:16,sun:40,night:80,steam:26,water:30,spark:50}[SCENE]||30;
const P=[];function mk(i,init){return {x:Math.random()*W,y:init?Math.random()*H:(SCENE==='steam'||SCENE==='water'||SCENE==='spark'?H+10:-10),
 z:.3+Math.random()*.7,a:Math.random()*6.28,s:Math.random()}}
for(let i=0;i<N;i++)P.push(mk(i,true));
let t=0;
function draw(){t+=.016;g.clearRect(0,0,W,H);
 if(SCENE==='sun'){const gr=g.createRadialGradient(W*.8,H*.1,0,W*.8,H*.1,H*1.4);gr.addColorStop(0,'#ffd59a55');gr.addColorStop(1,'transparent');g.fillStyle=gr;g.fillRect(0,0,W,H);
   g.save();g.translate(W*.8,H*.1);g.rotate(t*.1);g.fillStyle='#ffd59a14';for(let i=0;i<12;i++){g.rotate(Math.PI/6);g.fillRect(0,-8*D,W,16*D)}g.restore()}
 for(const p of P){
  if(SCENE==='rain'){p.y+=(14+10*p.z)*D;p.x-=2*D;g.strokeStyle=`rgba(190,220,255,${.25+.4*p.z})`;g.lineWidth=1.2*D*p.z;
    g.beginPath();g.moveTo(p.x,p.y);g.lineTo(p.x-3*D,p.y-14*D*p.z);g.stroke()}
  else if(SCENE==='snow'){p.y+=(.6+1.2*p.z)*D;p.x+=Math.sin(t*1.5+p.a)*.6*D;g.fillStyle=`rgba(255,255,255,${.5+.5*p.z})`;g.beginPath();g.arc(p.x,p.y,(1.5+2.5*p.z)*D,0,7);g.fill()}
  else if(SCENE==='night'){g.fillStyle=`rgba(255,248,220,${.3+.7*Math.abs(Math.sin(t*2+p.a))})`;g.beginPath();g.arc(p.x,p.y,(.6+1.4*p.z)*D,0,7);g.fill()}
  else if(SCENE==='sun'||SCENE==='spark'){p.y-=(.3+.6*p.z)*D;p.x+=Math.sin(t+p.a)*.3*D;g.fillStyle=`rgba(255,213,154,${.3+.6*p.z})`;g.beginPath();g.arc(p.x,p.y,(1+2*p.z)*D,0,7);g.fill()}
  else if(SCENE==='steam'){p.y-=(.5+.8*p.z)*D;p.x+=Math.sin(t*1.2+p.a)*.8*D;const r=(14+30*(1-p.y/H))*D*p.z;const gr=g.createRadialGradient(p.x,p.y,0,p.x,p.y,r);
    gr.addColorStop(0,'rgba(255,255,255,.12)');gr.addColorStop(1,'transparent');g.fillStyle=gr;g.fillRect(p.x-r,p.y-r,r*2,r*2)}
  else if(SCENE==='water'){p.y-=(.6+1.2*p.z)*D;p.x+=Math.sin(t*2+p.a)*.5*D;g.strokeStyle=`rgba(180,225,255,${.3+.5*p.z})`;g.lineWidth=1.2*D;g.beginPath();g.arc(p.x,p.y,(3+6*p.z)*D,0,7);g.stroke()}
  else {p.y+=(.4+.8*p.z)*D;p.a+=.02;g.save();g.translate(p.x,p.y);g.rotate(p.a);const s=(6+8*p.z)*D;
    g.fillStyle=`rgba(${120+60*p.z},${70+30*p.z},40,${.35+.5*p.z})`;g.beginPath();g.ellipse(0,0,s,s*.7,0,0,7);g.fill();
    g.strokeStyle='rgba(40,20,10,.5)';g.lineWidth=1.2*D;g.beginPath();g.moveTo(-s*.8,0);g.quadraticCurveTo(0,s*.4,s*.8,0);g.stroke();g.restore()}
  if(p.y>H+20||p.y<-30||p.x<-30||p.x>W+30)Object.assign(p,mk(0,false),{x:Math.random()*W});
 }
 requestAnimationFrame(draw)}
draw();
const tilt=document.getElementById('tilt');
function mv(x,y){tilt.style.transform=`rotateY(${x*30}deg) rotateX(${-y*24}deg)`}
addEventListener('pointermove',e=>mv(e.clientX/innerWidth-.5,e.clientY/innerHeight-.5));
try{window.parent.document.addEventListener('pointermove',e=>mv(e.clientX/window.parent.innerWidth-.5,e.clientY/window.parent.innerHeight-.5),{passive:true})}catch(e){}
addEventListener('deviceorientation',e=>{if(e.gamma!=null)mv(e.gamma/60,(e.beta-45)/60)});
</script></body></html>"""
