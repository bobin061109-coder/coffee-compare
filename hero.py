"""첫 화면 3D 인트로 (움직이는 컵 + 실시간 숫자 + 뉴스 띠)."""
import csv
import html
import json
from datetime import date, timedelta
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent


def _rows(name):
    try:
        with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error, UnicodeError):
        return []


def _stats():
    menus = [r for r in _rows("menus.csv") if (r.get("data_verified") or "").lower() == "true"]
    names = {(r.get("brand"), r.get("menu_name")) for r in menus}
    caf = set()
    new = []
    cut = date.today() - timedelta(days=60)
    for r in menus:
        try:
            if float(r.get("caffeine_mg") or "x") > 0:
                caf.add((r["brand"], r["menu_name"]))
        except ValueError:
            pass
        try:
            d = date.fromisoformat((r.get("released_at") or "")[:10])
            if d >= cut:
                new.append((d, r["brand"], r["menu_name"]))
        except ValueError:
            pass
    new = sorted(set(new), reverse=True)
    events = _rows("events.csv")
    news = [f"🆕 {b} {n}" for _, b, n in new[:8]]
    news += [f"📣 {e.get('brand', '')} {e.get('title', '')[:40]}" for e in events[:8]]
    if not news:
        news = ["☕ 매일 아침 공식 사이트에서 메뉴와 이벤트를 자동으로 모아요"]
    ticker = "   ·   ".join(html.escape(x) for x in news)
    return len(names), len(caf), len(events), len({(b, n) for _, b, n in new}), ticker + "   ·   " + ticker


def show_hero(height=440):
    m, c, e, n, ticker = _stats()
    page = (HERO_HTML.replace("__MENUS__", str(m)).replace("__CAF__", str(c))
            .replace("__EVENTS__", str(e)).replace("__NEW__", str(n)).replace("__TICKER__", ticker))
    components.html(page, height=height)


HERO_HTML = r'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;overflow:hidden;font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
.hero{position:relative;height:100%;border-radius:28px;overflow:hidden;
  background:radial-gradient(1200px 600px at 80% 20%,#6b3f22 0%,transparent 60%),
             radial-gradient(900px 500px at 10% 90%,#c8955a55 0%,transparent 60%),
             linear-gradient(135deg,#1d120b,#3a2416 45%,#160d08);
  color:#fff8ef;perspective:1100px}
.hero:before{content:"";position:absolute;inset:-50%;background:conic-gradient(from 0deg,#ffb86b10,#ff7b5410,#ffd59a14,#ffb86b10);
  animation:spin 18s linear infinite;filter:blur(40px)}
@keyframes spin{to{transform:rotate(360deg)}}
canvas#fx{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.copy{position:absolute;left:6%;top:50%;transform:translateY(-50%);max-width:52%;z-index:3}
.tag{display:inline-flex;gap:8px;align-items:center;padding:6px 12px;border-radius:999px;
  background:#ffffff14;border:1px solid #ffffff2a;font-size:13px;letter-spacing:.3px;backdrop-filter:blur(6px)}
.dot{width:8px;height:8px;border-radius:50%;background:#5dff9b;box-shadow:0 0 12px #5dff9b;animation:pulse 1.6s infinite}
@keyframes pulse{50%{opacity:.35;transform:scale(.7)}}
h1{font-size:clamp(34px,5.4vw,64px);line-height:1.02;margin:14px 0 10px;font-weight:900;letter-spacing:-1.5px}
h1 .grad{background:linear-gradient(90deg,#ffd59a,#ff9f68,#ffd59a);background-size:200% 100%;
  -webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 4s linear infinite}
@keyframes shine{to{background-position:-200% 0}}
p.sub{font-size:clamp(14px,1.6vw,18px);color:#f3e2cf;opacity:.9}
.stats{display:flex;gap:12px;margin-top:20px;flex-wrap:wrap}
.stat{padding:12px 16px;border-radius:16px;background:#ffffff12;border:1px solid #ffffff22;backdrop-filter:blur(8px);
  min-width:104px;transform:translateY(20px);opacity:0;animation:up .8s forwards}
.stat:nth-child(2){animation-delay:.15s}.stat:nth-child(3){animation-delay:.3s}.stat:nth-child(4){animation-delay:.45s}
@keyframes up{to{transform:none;opacity:1}}
.stat b{display:block;font-size:26px;font-weight:900;color:#ffd59a}
.stat span{font-size:12px;opacity:.85}
/* 3D cup */
.stage{position:absolute;right:7%;top:50%;width:300px;height:340px;transform:translateY(-50%);transform-style:preserve-3d;z-index:2}
.tilt{width:100%;height:100%;transform-style:preserve-3d;transition:transform .15s ease-out}
.float{width:100%;height:100%;transform-style:preserve-3d;animation:bob 4s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-14px)}}
.cup{position:absolute;left:50%;top:52%;transform-style:preserve-3d;animation:turn 9s linear infinite}
@keyframes turn{from{transform:scale3d(.8,.8,.8) rotateX(-14deg) rotateY(0)}to{transform:scale3d(.8,.8,.8) rotateX(-14deg) rotateY(360deg)}}
.face{position:absolute;left:-14px;top:-100px;width:28px;height:200px;backface-visibility:hidden;
  background:linear-gradient(180deg,#fff,#efe4d6 70%,#d9c4ab)}
.band{position:absolute;left:0;right:0;top:70px;height:56px;background:linear-gradient(180deg,#8b4a24,#5e2f14)}
.ring{position:absolute;left:-112px;top:-112px;width:224px;height:224px;border-radius:50%}
.liquid{transform:rotateX(90deg) translateZ(98px);background:radial-gradient(circle at 40% 40%,#c98b55,#6a3a1c 60%,#3b1d0c);
  box-shadow:inset 0 0 18px #00000088}
.rim{transform:rotateX(90deg) translateZ(100px);border:8px solid #fffaf2}
.base{transform:rotateX(90deg) translateZ(-100px);background:#cdb79c}
.handle{position:absolute;left:-2px;top:-62px;width:76px;height:116px;border:18px solid #efe3d3;border-left:none;
  border-radius:0 64px 64px 0;box-shadow:inset -4px 0 8px #0002}
.shadow{position:absolute;left:50%;top:86%;width:220px;height:40px;margin-left:-110px;border-radius:50%;
  background:radial-gradient(#00000088,transparent 70%);animation:shad 4s ease-in-out infinite}
@keyframes shad{50%{transform:scale(.85);opacity:.6}}
.bean{position:absolute;width:26px;height:36px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#9a5b2e,#3b1d0c 70%);
  box-shadow:inset -3px -3px 6px #0006;transform-style:preserve-3d}
.bean:after{content:"";position:absolute;left:47%;top:12%;width:3px;height:76%;border-radius:3px;background:#1d0e05;transform:rotate(8deg)}
.b1{left:-20px;top:40px;animation:orb 7s linear infinite}
.b2{left:250px;top:30px;animation:orb 9s linear infinite reverse}
.b3{left:40px;top:270px;animation:orb 11s linear infinite}
@keyframes orb{0%{transform:translateZ(60px) rotate(0)}50%{transform:translateZ(-80px) translateY(-20px) rotate(180deg)}100%{transform:translateZ(60px) rotate(360deg)}}
.ticker{position:absolute;left:0;right:0;bottom:0;height:38px;overflow:hidden;background:#00000040;border-top:1px solid #ffffff1a;z-index:4}
.ticker div{display:inline-block;white-space:nowrap;padding-top:9px;font-size:14px;animation:roll 28s linear infinite;color:#ffe7c7}
@keyframes roll{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media (max-width:760px){.copy{max-width:92%;top:38%}.stage{right:-40px;top:72%;transform:translateY(-50%) scale(.6);opacity:.55}
  .stats{gap:8px}.stat{min-width:84px;padding:8px 10px}.stat b{font-size:20px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body>
<div class="hero" id="hero">
  <canvas id="fx"></canvas>
  <div class="copy">
    <span class="tag"><i class="dot"></i> 매일 아침 공식 사이트에서 자동 업데이트</span>
    <h1>오늘 마실 커피,<br><span class="grad">데이터가 골라줄게</span></h1>
    <p class="sub">컴포즈 · 메가MGC · 빽다방 메뉴를 한눈에 비교하고, 내 워치 데이터로 맞춤 추천까지.</p>
    <div class="stats">
      <div class="stat"><b data-n="__MENUS__">0</b><span>비교 가능한 메뉴</span></div>
      <div class="stat"><b data-n="__CAF__">0</b><span>카페인 공개 음료</span></div>
      <div class="stat"><b data-n="__EVENTS__">0</b><span>모은 이벤트 소식</span></div>
      <div class="stat"><b data-n="__NEW__">0</b><span>최근 60일 신메뉴</span></div>
    </div>
  </div>
  <div class="stage"><div class="tilt" id="tilt"><div class="float">
    <div class="shadow"></div>
    <div class="cup" id="cup">
      <div class="ring base"></div><div class="ring liquid"></div><div class="ring rim"></div>
    </div>
    <i class="bean b1"></i><i class="bean b2"></i><i class="bean b3"></i>
  </div></div></div>
  <div class="ticker"><div id="tick">__TICKER__</div></div>
</div>
<script>
// 컵 몸통: 원통을 24조각 면으로 만들기
const cup=document.getElementById('cup'), N=24, R=100;
for(let i=0;i<N;i++){const f=document.createElement('div');f.className='face';
  const a=360/N*i; f.style.transform=`rotateY(${a}deg) translateZ(${R}px)`;
  const shade=0.72+0.28*Math.cos(a*Math.PI/180); f.style.filter=`brightness(${shade})`;
  if(i%N===0){} const band=document.createElement('div');band.className='band';f.appendChild(band);
  cup.appendChild(f);}
const h=document.createElement('div');h.className='handle';
h.style.transform=`rotateY(-90deg) translateZ(${R-4}px) rotateY(90deg)`;cup.appendChild(h);
// 숫자 올라가는 효과
document.querySelectorAll('[data-n]').forEach(el=>{const to=+el.dataset.n||0;let t0=null;
  const step=ts=>{t0??=ts;const p=Math.min(1,(ts-t0)/1400);el.textContent=Math.round(to*(1-Math.pow(1-p,3))).toLocaleString();
    if(p<1)requestAnimationFrame(step)};requestAnimationFrame(step)});
// 기울이면 따라 움직이기 (마우스·터치)
const hero=document.getElementById('hero'),tilt=document.getElementById('tilt');
function move(x,y){const r=hero.getBoundingClientRect();const dx=(x-r.left)/r.width-.5,dy=(y-r.top)/r.height-.5;
  tilt.style.transform=`rotateY(${dx*30}deg) rotateX(${-dy*24}deg)`}
hero.addEventListener('mousemove',e=>move(e.clientX,e.clientY));
hero.addEventListener('touchmove',e=>move(e.touches[0].clientX,e.touches[0].clientY),{passive:true});
hero.addEventListener('mouseleave',()=>tilt.style.transform='');
// 김 + 반짝이 입자
const c=document.getElementById('fx'),g=c.getContext('2d');let W,H,parts=[];
function size(){W=c.width=hero.clientWidth*devicePixelRatio;H=c.height=hero.clientHeight*devicePixelRatio}
size();addEventListener('resize',size);
function spawn(){const st=document.querySelector('.stage').getBoundingClientRect(),hr=hero.getBoundingClientRect();
  const cx=(st.left-hr.left+st.width/2)*devicePixelRatio,cy=(st.top-hr.top+st.height*.33)*devicePixelRatio;
  parts.push({x:cx+(Math.random()-.5)*120*devicePixelRatio,y:cy,vx:(Math.random()-.5)*.3,vy:-(.6+Math.random()*.8),
    r:(14+Math.random()*22)*devicePixelRatio,a:.0,life:0,kind:'steam'});
  if(Math.random()<.25)parts.push({x:Math.random()*W,y:H*(.2+Math.random()*.7),vx:0,vy:-.15,r:(1+Math.random()*2)*devicePixelRatio,a:0,life:0,kind:'spark'})}
function draw(){g.clearRect(0,0,W,H);if(parts.length<140)spawn();
  for(const p of parts){p.life++;p.x+=p.vx*devicePixelRatio+Math.sin(p.life/20)*.4;p.y+=p.vy*devicePixelRatio;
    if(p.kind==='steam'){p.r+=.12;p.a=Math.min(.16,p.life/200)*Math.max(0,1-p.life/320);
      const gr=g.createRadialGradient(p.x,p.y,0,p.x,p.y,p.r);gr.addColorStop(0,`rgba(255,244,230,${p.a})`);gr.addColorStop(1,'rgba(255,244,230,0)');
      g.fillStyle=gr;g.beginPath();g.arc(p.x,p.y,p.r,0,7);g.fill()}
    else{p.a=Math.sin(Math.min(1,p.life/240)*Math.PI);g.fillStyle=`rgba(255,213,154,${p.a*.9})`;g.beginPath();g.arc(p.x,p.y,p.r,0,7);g.fill()}}
  parts=parts.filter(p=>p.life<(p.kind==='steam'?320:240));requestAnimationFrame(draw)}
draw();
// 뉴스 띠 두 번 이어 붙이기(끊김 없이 흐르게)
const tk=document.getElementById('tick');tk.innerHTML=tk.innerHTML+'&nbsp;&nbsp;&nbsp;&nbsp;'+tk.innerHTML;
</script></body></html>
'''
