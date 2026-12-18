# 產生 apps/*.html：四個示範 App（每個都是單一檔案，可以下載交給 AI 改）
# python3 make_apps.py
import pathlib
ROOT = pathlib.Path(__file__).parent
(ROOT / "apps").mkdir(exist_ok=True)

SHELL = r'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@｜示範 App（三關分級）</title>
<style>
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%}
body{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:#F6F2E8;color:#2B2A28;display:flex;flex-direction:column;user-select:none}
header{display:flex;align-items:center;gap:10px;padding:10px 16px;border-bottom:2px solid #E4DCCB;background:#FFFDF8}
header b{font-size:clamp(18px,3.2vmin,26px)}header .sp{flex:1}
button{font:inherit;cursor:pointer;border:2px solid #2B2A28;background:#fff;border-radius:14px;padding:8px 16px;font-weight:700;font-size:clamp(15px,2.6vmin,20px);color:inherit}
button:focus-visible{outline:4px solid #3B64A0;outline-offset:2px}
.lv button.on{background:#2B2A28;color:#fff}
main{flex:1;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;padding:2vmin 3vmin;gap:2vmin;text-align:center}
.steps{display:flex;gap:10px}
.steps i{width:clamp(18px,3.4vmin,30px);height:clamp(18px,3.4vmin,30px);border-radius:50%;border:2px solid #B9B09C;background:#fff}
.steps i.ok{background:#F2C14E;border-color:#C9962B}.steps i.now{border-color:#2B2A28;border-width:3px}
.ask{font-size:clamp(24px,5.2vmin,50px);font-weight:900;line-height:1.35}
.ask small{display:block;font-size:.5em;font-weight:700;color:#6B665C;margin-top:.3em}
.opts{display:flex;gap:3vmin;justify-content:center;align-items:flex-end;flex-wrap:wrap;width:100%}
.opt{font-size:clamp(54px,13vmin,130px);line-height:1;width:min(22vw,28vmin);aspect-ratio:1;display:grid;place-items:center;background:#fff;border:4px solid #2B2A28;border-radius:26px;padding:0;position:relative;transition:opacity .4s,transform .2s}
.opt .cap{position:absolute;left:0;right:0;bottom:5%;font-size:clamp(14px,2.8vmin,24px);font-weight:900}
.opt.no{opacity:.25;pointer-events:none}.opt.yes{border-color:#3F8A5B;background:#E5F3E9;transform:scale(1.06)}
.opt.hint{border-color:#3B64A0;box-shadow:0 0 0 8px #CFDCF0}
.row{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;align-items:center}
.msg{min-height:1.5em;font-size:clamp(20px,4vmin,38px);font-weight:900;color:#3F8A5B}
.end{font-size:clamp(28px,6vmin,60px);font-weight:900;line-height:1.5}.end .stars{font-size:1.3em;letter-spacing:.1em}
.big{font-size:clamp(70px,16vmin,160px);line-height:1;background:#fff;border:3px dashed #B9B09C;border-radius:24px;padding:1.2vmin 4vmin}
footer{padding:8px 16px;font-size:13px;color:#6B665C;text-align:center;border-top:1px solid #E4DCCB}
@@CSS@@
@media (max-height:560px){.ask small{display:none}footer{display:none}main{gap:1vmin;padding:1vmin 2vmin}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body>
<header><b>@@ICON@@ @@TITLE@@</b><span class="sp"></span><span class="lv" id="lv"></span><button id="snd" aria-pressed="true">🔊 聲音開</button></header>
<main id="app"></main>
<footer>示範 App：@@FOOT@@。沒有計時、答錯不扣分、聲音可以關。</footer>
<script>
const LV=@@LV@@, N=@@N@@, app=document.getElementById('app');
let lv=0,q=0,sound=true;
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
function say(t){ if(!sound||!('speechSynthesis' in window))return; try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='zh-TW';u.rate=.85;speechSynthesis.speak(u)}catch(e){} }
function head(){ return '<div class="steps">'+Array.from({length:N},(_,i)=>`<i class="${i<q?'ok':i===q?'now':''}"></i>`).join('')+'</div>' }
function nav(){ document.getElementById('lv').innerHTML=LV.map((t,i)=>`<button class="${i===lv?'on':''}" data-l="${i}" aria-label="${t}">${i+1}</button>`).join(' ');
  document.querySelectorAll('#lv button').forEach(b=>b.onclick=()=>{lv=+b.dataset.l;q=0;next()}) }
function next(){ nav(); if(q>=N) return finish(); round(lv) }
function done(text,wait){ const m=document.getElementById('msg'); if(m) m.textContent=text||'答對了！'; say(text||'答對了'); q++; setTimeout(next,wait||1600) }
function finish(){
  app.innerHTML=`<div class="end"><div class="stars">⭐⭐⭐</div>${LV[lv].split('　')[0]}完成了！</div>
  <div class="row"><button id="re">再玩一次</button>${lv<LV.length-1?'<button id="up">下一關 →</button>':''}<button id="stop">結束，收平板</button></div>`;
  say('完成了，你好棒');
  document.getElementById('re').onclick=()=>{q=0;next()};
  if(lv<LV.length-1) document.getElementById('up').onclick=()=>{lv++;q=0;next()};
  document.getElementById('stop').onclick=()=>{app.innerHTML='<div class="end">今天玩完了 👋<br><span style="font-size:.6em;color:#6B665C">把平板交給老師，回到教具</span></div><div class="row"><button onclick="q=0;lv=0;next()">重新開始</button></div>'} }
document.getElementById('snd').onclick=e=>{sound=!sound;e.currentTarget.textContent=sound?'🔊 聲音開':'🔇 聲音關';e.currentTarget.setAttribute('aria-pressed',sound);if(!sound&&window.speechSynthesis)speechSynthesis.cancel()};
@@JS@@
next();
</script>
</body></html>
'''

APPS = {}

# ── 疊疊杯：排序（3 → 4 → 5 個）
APPS["cups"] = dict(TITLE="疊疊杯", ICON="🥤", FOOT="排序機制；每一關多一個杯子", N=3,
LV='["第 1 關　3 個杯子","第 2 關　4 個杯子","第 3 關　5 個杯子"]',
CSS='''.cups{display:flex;gap:2.5vmin;align-items:flex-end;justify-content:center;min-height:25vmin}
.cup{border:4px solid #2B2A28;border-radius:10px 10px 18px 18px;padding:0;background:var(--k)}
.cup.no{opacity:.3}
.tower{display:flex;flex-direction:column-reverse;align-items:center;min-height:24vmin;justify-content:flex-start;border-bottom:6px solid #2B2A28;padding:0 6vmin}
.tower div{border:4px solid #2B2A28;border-radius:10px 10px 4px 4px;background:var(--k);margin-top:-4px}''',
JS=r'''const COL=['#D94B4B','#E9A23B','#F2D54E','#58A869','#4C7BC9'];
function round(l){ const n=3+l; const sizes=Array.from({length:n},(_,i)=>n-i); let step=0;
  app.innerHTML=head()+`<div class="ask">從最大的開始，一個一個疊上去<small>${LV[l]}</small></div>
   <div class="tower" id="tw" aria-label="疊好的杯子"></div><div class="cups">${shuffle(sizes).map(s=>`<button class="cup" data-s="${s}" style="--k:${COL[s-1]};width:${8+s*4.4}vmin;height:${7+s*3.4}vmin" aria-label="第 ${n-s+1} 大的杯子"></button>`).join('')}</div><div class="msg" id="msg"></div>`;
  say('從最大的開始疊');
  app.querySelectorAll('.cup').forEach(el=>el.onclick=()=>{ const s=+el.dataset.s;
    if(s===sizes[step]){ step++; el.style.visibility='hidden'; document.getElementById('tw').insertAdjacentHTML('beforeend',`<div style="--k:${COL[s-1]};width:${8+s*4.4}vmin;height:${3.5+s*1.3}vmin"></div>`);
      if(step===n) done('疊好了！好高！',2000); else say('再來，下一個') }
    else { el.classList.add('no'); say('找更大的'); setTimeout(()=>el.classList.remove('no'),1000) } }) }''')

# ── 放進哪一個籃子：組合／分類（2 類 → 3 類 → 相近的 3 類）
APPS["sort"] = dict(TITLE="放進哪一個籃子", ICON="🧺", FOOT="組合（分類）機制；類別越來越多、越來越像", N=6,
LV='["第 1 關　分 2 類","第 2 關　分 3 類","第 3 關　很像的 3 類"]',
CSS='''.bk{font-size:clamp(34px,8vmin,80px)!important;width:min(26vw,32vmin)!important;aspect-ratio:1.25!important;border-style:dashed!important}''',
JS=r'''const SETS=[
 {b:[['🍽️','吃的'],['🚗','車子']],i:[['🍎','吃的'],['🍌','吃的'],['🍙','吃的'],['🚌','車子'],['🚒','車子'],['🚜','車子'],['🍪','吃的'],['🚕','車子']]},
 {b:[['🍽️','吃的'],['🚗','車子'],['🐶','動物']],i:[['🍎','吃的'],['🍞','吃的'],['🚌','車子'],['🚓','車子'],['🐱','動物'],['🐰','動物'],['🐘','動物'],['🍇','吃的'],['🚑','車子']]},
 {b:[['🍎','水果'],['🥕','蔬菜'],['🍪','點心']],i:[['🍌','水果'],['🍇','水果'],['🍓','水果'],['🥦','蔬菜'],['🌽','蔬菜'],['🍆','蔬菜'],['🍩','點心'],['🍰','點心'],['🍬','點心']]}];
let bag=[];
function round(l){ if(q===0||!bag.length) bag=shuffle(SETS[l].i); const it=bag[q%bag.length];
  app.innerHTML=head()+`<div class="ask">這個要放哪裡？<small>${LV[l]}</small></div><div class="big">${it[0]}</div>
   <div class="opts">${SETS[l].b.map(b=>`<button class="opt bk" data-k="${b[1]}" aria-label="${b[1]}">${b[0]}<span class="cap">${b[1]}</span></button>`).join('')}</div><div class="msg" id="msg"></div>`;
  say('這個要放哪裡');
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el.dataset.k===it[1]){ el.classList.add('yes'); done('對了，是'+it[1]) } else { el.classList.add('no'); say('再想想看') } }) }''')

# ── 猜猜我是誰：線索（線索全給 2 選 1 → 一個一個給 3 選 1 → 只給一個、4 選 1）
APPS["clue"] = dict(TITLE="猜猜我是誰", ICON="🔍", FOOT="線索機制；線索越來越少、選項越來越多", N=4,
LV='["第 1 關　三個線索，2 選 1","第 2 關　線索一個一個給，3 選 1","第 3 關　一個線索，4 選 1"]',
CSS='''.clues{display:flex;flex-direction:column;gap:1.4vmin;min-height:20vmin;justify-content:center}
.opt{font-size:clamp(44px,10vmin,100px)!important;width:min(18vw,22vmin)!important}
.clues{min-height:0!important}
.clues div{font-size:clamp(17px,3.3vmin,32px);font-weight:900;background:#fff;border:3px solid #2B2A28;border-radius:16px;padding:.3em 1em}''',
JS=r'''const A=[['🐝','蜜蜂',['我會飛','我身上有黃色和黑色的條紋','我會採花蜜']],['🕷️','蜘蛛',['我有八隻腳','我會吐絲','我會結網']],['🐞','瓢蟲',['我是紅色的','我身上有黑點點','我小小的、圓圓的']],
 ['🦋','蝴蝶',['我有漂亮的翅膀','我喜歡花','我是毛毛蟲變的']],['🐜','螞蟻',['我很小','我喜歡排隊走路','我喜歡甜甜的東西']],['🐌','蝸牛',['我走得很慢','我背著一個殼','下雨天我會出來']],
 ['🐸','青蛙',['我是綠色的','我會跳','我會呱呱叫']],['🐟','魚',['我住在水裡','我會游泳','我沒有腳']]];
let bag=[];
function round(l){ if(q===0||!bag.length) bag=shuffle(A); const t=bag[q%bag.length]; const nopt=2+l;
  const opts=shuffle([t,...shuffle(A.filter(x=>x!==t)).slice(0,nopt-1)]); let shown=l===0?3:1;
  app.innerHTML=head()+`<div class="ask">猜猜我是誰？<small>${LV[l]}</small></div><div class="clues" id="cl"></div>
   <div class="opts">${opts.map(o=>`<button class="opt" data-k="${o[1]}" aria-label="${o[1]}">${o[0]}<span class="cap">${o[1]}</span></button>`).join('')}</div>
   <div class="row">${l===1?'<button id="more">💡 再給一個線索</button>':''}<button id="again">🔊 再聽一次</button></div><div class="msg" id="msg"></div>`;
  const draw=()=>{document.getElementById('cl').innerHTML=t[2].slice(0,shown).map(c=>`<div>${c}</div>`).join('')};
  const read=()=>say(t[2].slice(0,shown).join('。')+'。猜猜我是誰'); draw(); read();
  document.getElementById('again').onclick=read;
  if(l===1) document.getElementById('more').onclick=e=>{ if(shown<3){shown++;draw();say(t[2][shown-1])} if(shown>=3)e.currentTarget.disabled=true };
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el.dataset.k===t[1]){ el.classList.add('yes'); done('答對了，我是'+t[1]) } else { el.classList.add('no'); say('不是喔，再猜猜看') } }) }''')

# ── 聖誕點點貼：一對一對應 → 指定顏色 → 指定數量
APPS["dots"] = dict(TITLE="聖誕點點貼", ICON="🎄", FOOT="一對一對應 → 顏色 → 數量；每一關只多一個要求", N=3,
LV='["第 1 關　每個圈圈貼一個","第 2 關　貼指定的顏色","第 3 關　貼指定的數量"]',
CSS='''.tree{position:relative;width:min(60vw,52vmin);aspect-ratio:1/1.05;background:#3F8A5B;clip-path:polygon(50% 0,100% 88%,60% 88%,60% 100%,40% 100%,40% 88%,0 88%)}
.wrap{position:relative;width:min(60vw,52vmin);aspect-ratio:1/1.05}
.wrap .tree{position:absolute;inset:0;width:auto}
.dot{position:absolute;width:13%;aspect-ratio:1;border-radius:50%;border:4px dashed #fff;background:rgba(255,255,255,.25);padding:0;transform:translate(-50%,-50%)}
.dot.on{border-style:solid;border-color:#2B2A28;background:var(--k)}
.pal button{width:clamp(48px,9vmin,84px);aspect-ratio:1;border-radius:50%;padding:0;background:var(--k)}
.pal button.on{box-shadow:0 0 0 6px #2B2A28}''',
JS=r'''const POS=[[50,22],[40,40],[60,40],[32,58],[50,58],[68,58],[24,76],[42,76],[58,76],[76,76]];
const COL={紅色:'#D94B4B',黃色:'#F2D54E',藍色:'#4C7BC9'};
function round(l){ const names=Object.keys(COL); let cur=names[0], target, need, slots;
  if(l===0){ slots=3+q; need=slots; target=null }
  else if(l===1){ slots=4+q; need=slots; target=shuffle(names)[0]; cur=null }
  else { slots=8; need=[3,5,6][q%3]; target=null }
  const pos=shuffle(POS).slice(0,slots);
  const ask=l===0?'每個圈圈貼一個貼紙':l===1?`全部貼「${target}」的貼紙`:`只貼 ${need} 個，貼好按「貼好了」`;
  app.innerHTML=head()+`<div class="ask">${ask}<small>${LV[l]}</small></div>
   <div class="wrap"><div class="tree"></div>${pos.map((p,i)=>`<button class="dot" data-i="${i}" style="left:${p[0]}%;top:${p[1]}%" aria-label="圈圈"></button>`).join('')}</div>
   <div class="row pal">${l===1?names.map(n=>`<button data-c="${n}" style="--k:${COL[n]}" aria-label="${n}"></button>`).join(''):''}${l===2?'<button id="ok">貼好了</button>':''}</div><div class="msg" id="msg"></div>`;
  say(ask);
  const count=()=>app.querySelectorAll('.dot.on').length;
  app.querySelectorAll('.pal button[data-c]').forEach(b=>b.onclick=()=>{cur=b.dataset.c;app.querySelectorAll('.pal button').forEach(x=>x.classList.toggle('on',x===b));say(cur)});
  app.querySelectorAll('.dot').forEach(d=>d.onclick=()=>{
    if(l===1){ if(!cur){say('先選顏色');return} if(cur!==target){say('要貼'+target+'的喔');return} }
    if(l===2&&d.classList.contains('on')){ d.classList.remove('on'); return }
    if(d.classList.contains('on')) return;
    d.classList.add('on'); d.style.setProperty('--k',COL[cur||names[0]]); const c=count(); say(String(c));
    if(l<2&&c===need) done(`貼了 ${c} 個，貼滿了！`,2000) });
  if(l===2) document.getElementById('ok').onclick=()=>{ const c=count(); if(c===need) done(`剛剛好 ${c} 個！`,2000); else { document.getElementById('msg').textContent=''; say(c<need?'還不夠，再貼':'太多了，點一下可以拿掉') } } }''')

for name, a in APPS.items():
    s = SHELL
    for k, v in a.items():
        s = s.replace(f"@@{k}@@", str(v))
    assert "@@" not in s, name
    (ROOT / "apps" / f"{name}.html").write_text(s)
    print("apps/" + name + ".html", len(s))
