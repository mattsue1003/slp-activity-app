# 產生五個示範 App：demo.html（毛毛蟲吃水果）＋ apps/*.html
# 每個都是單一檔案（圖片內嵌），可以下載交給 AI 改。圖片是 Gemini 生圖後切好的 img/obj/*.webp
# python3 make_obj.py && python3 make_apps.py
import pathlib, base64, json, re
ROOT = pathlib.Path(__file__).parent
(ROOT / "apps").mkdir(exist_ok=True)

def uri(name):
    return "data:image/webp;base64," + base64.b64encode((ROOT / "img" / "obj" / f"{name}.webp").read_bytes()).decode()

SHELL = r'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>@@TITLE@@｜示範 App（三關分級，老師可調難度）</title>
<style>
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%}
body{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:#F6F2E8;color:#2B2A28;display:flex;flex-direction:column;user-select:none}
img{-webkit-user-drag:none;user-select:none;pointer-events:none}
header{display:flex;align-items:center;gap:8px;padding:8px 14px;border-bottom:2px solid #E4DCCB;background:#FFFDF8;flex-wrap:wrap}
header b{font-size:clamp(18px,3.2vmin,26px);display:flex;align-items:center;gap:8px}header b img{height:1.5em;width:1.5em;object-fit:contain}header .sp{flex:1}
button{font:inherit;cursor:pointer;border:2px solid #2B2A28;background:#fff;border-radius:14px;padding:8px 14px;font-weight:700;font-size:clamp(15px,2.6vmin,20px);color:inherit}
button:focus-visible{outline:4px solid #3B64A0;outline-offset:2px}
.lv button.on,.seg button.on{background:#2B2A28;color:#fff}
main{flex:1;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;padding:2vmin 3vmin;gap:2vmin;text-align:center}
.steps{display:flex;gap:10px}
.steps i{width:clamp(18px,3.4vmin,30px);height:clamp(18px,3.4vmin,30px);border-radius:50%;border:2px solid #B9B09C;background:#fff}
.steps i.ok{background:#F2C14E;border-color:#C9962B}.steps i.now{border-color:#2B2A28;border-width:3px}
.ask{font-size:clamp(24px,5.2vmin,50px);font-weight:900;line-height:1.35}
.ask small{display:block;font-size:.5em;font-weight:700;color:#6B665C;margin-top:.3em}
.opts{display:flex;gap:3vmin;justify-content:center;align-items:flex-end;flex-wrap:wrap;width:100%}
.opt{width:min(22vw,28vmin);aspect-ratio:1;display:grid;place-items:center;background:#fff;border:4px solid #2B2A28;border-radius:26px;padding:0;position:relative;transition:opacity .4s,transform .2s;overflow:hidden}
.opt>img{width:80%;height:80%;object-fit:contain}
.opt.c>img{width:68%;height:68%;margin-bottom:16%}
.opt .cap{position:absolute;left:0;right:0;bottom:4%;font-size:clamp(14px,2.8vmin,24px);font-weight:900}
.opt.no{opacity:.25;pointer-events:none}.opt.yes{border-color:#3F8A5B;box-shadow:0 0 0 8px #BFE3CB;transform:scale(1.06)}
.hint{border-color:#3B64A0!important;box-shadow:0 0 0 8px #CFDCF0}
.row{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;align-items:center}
.msg{min-height:1.5em;font-size:clamp(20px,4vmin,38px);font-weight:900;color:#3F8A5B}
.end{font-size:clamp(28px,6vmin,60px);font-weight:900;line-height:1.5}.end .stars{display:flex;justify-content:center;gap:1vmin}.end .stars img{width:12vmin;height:12vmin}
.end .tn{font-size:.42em;font-weight:700;color:#6B665C;margin-top:.4em}
.go{background:#2B2A28;color:#fff}
.big{width:min(30vw,26vmin);aspect-ratio:1;background:#fff;border:3px dashed #B9B09C;border-radius:24px;display:grid;place-items:center}.big img{width:82%;height:82%;object-fit:contain}
footer{padding:8px 16px;font-size:13px;color:#6B665C;text-align:center;border-top:1px solid #E4DCCB}
#set{position:fixed;inset:0;background:rgba(43,42,40,.55);display:none;align-items:center;justify-content:center;padding:3vmin;z-index:9}
#set.on{display:flex}
#set .card{background:#FFFDF8;border:3px solid #2B2A28;border-radius:22px;padding:clamp(16px,3vmin,30px);width:min(640px,100%);max-height:100%;overflow:auto;display:flex;flex-direction:column;gap:clamp(10px,2vmin,18px);text-align:left}
#set h2{font-size:clamp(20px,3.6vmin,28px)}#set p{font-size:clamp(13px,2.1vmin,16px);color:#6B665C;line-height:1.5}
#fields{display:flex;flex-direction:column;gap:clamp(8px,1.6vmin,14px)}
#set .f{display:flex;align-items:center;gap:12px;flex-wrap:wrap}#set .f>span{flex:1 1 9em;font-weight:900;font-size:clamp(15px,2.6vmin,20px)}
.seg{display:flex;gap:6px;flex-wrap:wrap}.seg button{padding:6px 12px}
@@CSS@@
@media (max-height:560px){.ask small{display:none}footer{display:none}main{gap:1vmin;padding:1vmin 2vmin}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head>
<body>
<header><b><img src="@@ICON@@" alt="">@@TITLE@@</b><span class="sp"></span><span class="lv" id="lv"></span><button id="snd" aria-pressed="true">聲音：開</button><button id="tch">老師設定</button></header>
<main id="app"></main>
<footer>示範 App：@@FOOT@@。沒有計時、答錯不扣分、聲音可以關；難度在「老師設定」調整。</footer>
<div id="set" role="dialog" aria-label="老師設定"><div class="card">
  <h2>老師設定：依孩子調整難度</h2>
  <p>一次只調一個。設定會記在這台平板上。</p>
  <div id="fields"></div>
  <div class="row" style="justify-content:flex-end"><button id="reset">回到預設</button><button id="close" class="go">好了，開始</button></div>
</div></div>
<script>
/* ===== 圖片：用 Gemini 生圖後切好的（要換圖，把這裡換成你的圖） ===== */
const IMG=@@IMG@@;
const pic=(n,alt)=>`<img src="${IMG[n]}" alt="${alt==null?n:alt}">`;
/* ===== 關卡與老師設定 ===== */
const ID='@@ID@@', LV=@@LV@@, app=document.getElementById('app');
const DEF={n:@@N@@,opts:0,hint:2,auto:1,cap:1}, HAS=@@HAS@@;   // HAS：這個 App 用得到哪些設定
let CFG=Object.assign({},DEF); try{Object.assign(CFG,JSON.parse(localStorage.getItem('slpapp-'+ID)||'{}'))}catch(e){}
let lv=0,q=0,sound=true,errs=0,miss=0,N=CFG.n;
const FIELDS=[
 ['n','每一關幾題',[[3,'3 題'],[5,'5 題'],[8,'8 題']]],
 ['opts','選項數量',[[0,'照關卡'],[2,'2 個'],[3,'3 個'],[4,'4 個']]],
 ['hint','答錯幾次後，亮出答案',[[1,'1 次'],[2,'2 次'],[0,'不提示']]],
 ['cap','圖片下方顯示名稱',[[1,'顯示'],[0,'不顯示']]],
 ['auto','幾乎全對時，自動進下一關',[[1,'開'],[0,'關']]]].filter(f=>HAS.includes(f[0]));
function drawSet(){ document.getElementById('fields').innerHTML=FIELDS.map(([k,t,os])=>`<div class="f"><span>${t}</span><div class="seg">${os.map(([v,l])=>`<button data-k="${k}" data-v="${v}" class="${CFG[k]==v?'on':''}">${l}</button>`).join('')}</div></div>`).join('');
  document.querySelectorAll('#fields button').forEach(b=>b.onclick=()=>{CFG[b.dataset.k]=+b.dataset.v;try{localStorage.setItem('slpapp-'+ID,JSON.stringify(CFG))}catch(e){};drawSet()}) }
document.getElementById('tch').onclick=()=>{drawSet();document.getElementById('set').classList.add('on')};
document.getElementById('close').onclick=()=>{document.getElementById('set').classList.remove('on');q=0;next()};
document.getElementById('reset').onclick=()=>{CFG=Object.assign({},DEF);try{localStorage.removeItem('slpapp-'+ID)}catch(e){};drawSet()};
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const nopt=d=>CFG.opts||d;                      // 選項數量：老師有指定就用老師的
const card=(n,k,extra)=>`<button class="opt ${CFG.cap?'c':''} ${extra||''}" data-k="${k||n}" aria-label="${n}">${pic(n)}${CFG.cap?`<span class="cap">${n}</span>`:''}</button>`;
function say(t){ if(!sound||!('speechSynthesis' in window))return; try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='zh-TW';u.rate=.85;speechSynthesis.speak(u)}catch(e){} }
function head(){ return '<div class="steps">'+Array.from({length:N},(_,i)=>`<i class="${i<q?'ok':i===q?'now':''}"></i>`).join('')+'</div>' }
function nav(){ document.getElementById('lv').innerHTML=LV.map((t,i)=>`<button class="${i===lv?'on':''}" data-l="${i}" aria-label="${t}">${i+1}</button>`).join(' ');
  document.querySelectorAll('#lv button').forEach(b=>b.onclick=()=>{lv=+b.dataset.l;q=0;next()}) }
function next(){ N=Math.min(CFG.n,typeof MAXN==='number'?MAXN:99); if(q===0) errs=0; miss=0; nav(); if(q>=N) return finish(); round(lv) }
function done(text,wait){ const m=document.getElementById('msg'); if(m) m.textContent=text||'答對了！'; say(text||'答對了'); q++; setTimeout(next,wait||1600) }
/* 答錯：不扣分；錯到老師設定的次數，就把正確答案亮起來 */
function wrong(el,answer,text,fade){ errs++; miss++; if(el){ el.classList.add('no'); if(fade) setTimeout(()=>el.classList.remove('no'),1000) } say(text||'再找找看');
  if(CFG.hint&&miss>=CFG.hint&&answer) answer.classList.add('hint') }
function finish(){ const good=errs<=1, hard=errs>=N, last=lv>=LV.length-1;
  const tip=good?(last?'最後一關也過了，可以換新的題目。':'幾乎全對，可以試下一關。'):hard?(lv>0?'這一關偏難，建議回上一關，或到老師設定調簡單。':'這一關偏難，到老師設定把選項減少、提示提早。'):'再玩一次，會更穩。';
  app.innerHTML=`<div class="end"><div class="stars">${pic('星星','').repeat(3)}</div>${LV[lv].split('　')[0]}完成了！@@FIN@@<div class="tn">給老師：這一關答錯 ${errs} 次。${tip}</div></div>
  <div class="row"><button id="re" class="${!good&&!hard?'go':''}">再玩一次</button>${hard&&lv>0?'<button id="dn" class="go">← 回上一關</button>':''}${!last?`<button id="up" class="${good?'go':''}">下一關 →</button>`:''}<button id="stop">結束，收平板</button></div>`;
  say('完成了，你好棒');
  let t=null; if(good&&!last&&CFG.auto) t=setTimeout(()=>{lv++;q=0;next()},4000);
  const go=f=>()=>{clearTimeout(t);f()};
  document.getElementById('re').onclick=go(()=>{q=0;next()});
  if(!last) document.getElementById('up').onclick=go(()=>{lv++;q=0;next()});
  if(hard&&lv>0) document.getElementById('dn').onclick=go(()=>{lv--;q=0;next()});
  document.getElementById('stop').onclick=go(()=>{app.innerHTML='<div class="end">今天玩完了<br><span style="font-size:.6em;color:#6B665C">把平板交給老師，回到教具</span></div><div class="row"><button onclick="q=0;lv=0;next()">重新開始</button></div>'}) }
document.getElementById('snd').onclick=e=>{sound=!sound;e.currentTarget.textContent=sound?'聲音：開':'聲音：關';e.currentTarget.setAttribute('aria-pressed',sound);if(!sound&&window.speechSynthesis)speechSynthesis.cancel()};
/* ===== 這個 App 自己的玩法 ===== */
@@JS@@
next();
</script>
</body></html>
'''

APPS = {}

# ── 毛毛蟲吃水果：配對 → 聽指令 → 排順序
APPS["fruit"] = dict(OUT="demo.html", TITLE="毛毛蟲吃水果", ICON="毛毛蟲", FOOT="同一本繪本、三個級別", N=5,
HAS=["n", "opts", "hint", "cap", "auto"], FIN='<div class="fin">${pic("毛毛蟲","")}<span>→</span>${pic("蝴蝶","")}</div>',
PICS="蘋果 梨子 草莓 橘子 香蕉 葡萄 西瓜 毛毛蟲 蝴蝶 星星".split(),
LV='["第 1 關　找一樣的","第 2 關　聽指令","第 3 關　排順序"]',
CSS='''.fin{display:flex;justify-content:center;align-items:center;gap:2vmin}.fin img{width:13vmin;height:13vmin;object-fit:contain}
.who{display:flex;align-items:center;justify-content:center;gap:2vmin}.who img{width:14vmin;height:14vmin;object-fit:contain}
.opt .many{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:2%;width:86%;margin-bottom:16%}.opt .many img{width:30%;height:auto}
.opt.picked{background:#FFF3D0;border-color:#C9962B;pointer-events:none}
.opt .ord{position:absolute;top:5%;left:6%;width:1.7em;height:1.7em;border-radius:50%;background:#2B2A28;color:#fff;font-size:clamp(16px,3.4vmin,30px);display:grid;place-items:center;font-weight:900}''',
JS=r'''const F=['蘋果','梨子','草莓','橘子','香蕉','葡萄','西瓜'];
function round(l){ [match,listen,order][l]() }
// 第 1 關：看著範例找一樣的（預設 2 選 1）
function match(){ const set=shuffle(F).slice(0,nopt(2)), a=set[0];
  app.innerHTML=head()+`<div class="ask">找一樣的<small>${LV[0]}</small></div><div class="big">${pic(a)}</div>
  <div class="opts">${shuffle(set).map(o=>card(o)).join('')}</div><div class="msg" id="msg"></div>`;
  say('找一樣的'); const ans=app.querySelector(`.opt[data-k="${a}"]`);
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el===ans){el.classList.add('yes');done(a+'，答對了')} else wrong(el,ans) }) }
// 第 2 關：沒有範例，聽指令選（預設 3 選 1）
function listen(){ const set=shuffle(F).slice(0,nopt(3)), t=set[0], line='毛毛蟲想吃'+t;
  app.innerHTML=head()+`<div class="who">${pic('毛毛蟲','')}<div class="ask">毛毛蟲想吃「${t}」<small>${LV[1]}</small></div></div>
  <div class="opts">${shuffle(set).map(o=>card(o)).join('')}</div>
  <div class="row"><button id="again">再聽一次</button><button id="hintb">給我提示</button></div><div class="msg" id="msg"></div>`;
  say(line); const ans=app.querySelector(`.opt[data-k="${t}"]`);
  document.getElementById('again').onclick=()=>say(line);
  document.getElementById('hintb').onclick=()=>ans.classList.add('hint');
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el===ans){el.classList.add('yes');done('毛毛蟲吃到'+t+'了')} else wrong(el,ans) }) }
// 第 3 關：從少排到多（預設 3 張），排完請孩子說一次
function order(){ const n=Math.min(nopt(3),4), fs=shuffle(F).slice(0,n); const seq=fs.map((f,i)=>({n:i+1,f})); let step=0;
  app.innerHTML=head()+`<div class="ask">毛毛蟲先吃哪一個？從少排到多<small>${LV[2]}</small></div>
  <div class="opts">${shuffle(seq).map(o=>`<button class="opt" data-n="${o.n}" aria-label="${o.n} 個${o.f}"><span class="many">${pic(o.f,'').repeat(o.n)}</span><span class="cap">${o.n} 個${o.f}</span></button>`).join('')}</div><div class="msg" id="msg"></div>`;
  say('毛毛蟲先吃哪一個？從少排到多');
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(+el.dataset.n===step+1){ step++; miss=0; app.querySelectorAll('.hint').forEach(x=>x.classList.remove('hint')); el.classList.add('picked'); el.insertAdjacentHTML('afterbegin',`<span class="ord">${step}</span>`);
      if(step===n) done('排好了！說說看：先吃…再吃…最後吃…',3200); else say(seq[step-1].n+'個'+seq[step-1].f) }
    else wrong(el,app.querySelector(`.opt[data-n="${step+1}"]`),'再想想看',true) }) }''')

# ── 疊疊杯：排序（3 → 4 → 5 個）
APPS["cups"] = dict(TITLE="疊疊杯", ICON="紅杯", FOOT="排序機制；每一關多一個杯子", N=3, HAS=["n", "hint", "auto"], FIN="",
PICS="紅杯 橘杯 黃杯 綠杯 藍杯 星星".split(),
LV='["第 1 關　3 個杯子","第 2 關　4 個杯子","第 3 關　5 個杯子"]',
CSS='''.cups{display:flex;gap:2.5vmin;align-items:flex-end;justify-content:center;min-height:25vmin}
.cup{border:0;background:none;padding:0;border-radius:18px;transition:opacity .3s}.cup img{width:100%;display:block}
.cup.no{opacity:.3}.cup.hint{box-shadow:0 0 0 8px #CFDCF0;background:#CFDCF0}
.tower{display:flex;flex-direction:column-reverse;align-items:center;min-height:26vmin;justify-content:flex-start;border-bottom:6px solid #2B2A28;padding:0 6vmin}
.tower img{display:block}''',
JS=r'''const C=['紅杯','橘杯','黃杯','綠杯','藍杯'];
const W=s=>7+s*3.6;
function round(l){ const n=3+l; const sizes=Array.from({length:n},(_,i)=>n-i); let step=0;
  app.innerHTML=head()+`<div class="ask">從最大的開始，一個一個疊上去<small>${LV[l]}</small></div>
   <div class="tower" id="tw" aria-label="疊好的杯子"></div><div class="cups">${shuffle(sizes).map(s=>`<button class="cup" data-s="${s}" style="width:${W(s)}vmin" aria-label="第 ${n-s+1} 大的杯子">${pic(C[s-1],'')}</button>`).join('')}</div><div class="msg" id="msg"></div>`;
  say('從最大的開始疊');
  app.querySelectorAll('.cup').forEach(el=>el.onclick=()=>{ const s=+el.dataset.s;
    if(s===sizes[step]){ step++; miss=0; app.querySelectorAll('.hint').forEach(x=>x.classList.remove('hint')); el.style.visibility='hidden';
      document.getElementById('tw').insertAdjacentHTML('beforeend',`<img src="${IMG[C[s-1]]}" alt="" style="width:${W(s)}vmin;margin-bottom:${step>1?-W(s)*.62:0}vmin">`);
      if(step===n) done('疊好了！好高！',2000); else say('再來，下一個') }
    else wrong(el,app.querySelector(`.cup[data-s="${sizes[step]}"]`),'找更大的',true) }) }''')

# ── 放進哪一個籃子：分類（2 類 → 3 類 → 很像的 3 類）
APPS["sort"] = dict(TITLE="放進哪一個籃子", ICON="籃子", FOOT="組合（分類）機制；類別越來越多、越來越像", N=5, HAS=["n", "hint", "auto"], FIN="",
PICS="籃子 蘋果 香蕉 飯糰 餅乾 麵包 葡萄 草莓 公車 消防車 拖拉機 計程車 警車 救護車 小汽車 小貓 兔子 大象 小狗 花椰菜 玉米 茄子 紅蘿蔔 甜甜圈 蛋糕 糖果 星星".split(),
LV='["第 1 關　分 2 類","第 2 關　分 3 類","第 3 關　很像的 3 類"]',
CSS='''.bk{width:min(27vw,31vmin)!important;aspect-ratio:1.05!important;border-style:dashed!important}
.bk .b{position:absolute;left:19%;bottom:15%;width:62%;height:auto}
.bk .r{position:absolute;left:50%;top:4%;width:32%;height:auto;transform:translateX(-50%);background:#fff;border:3px solid #2B2A28;border-radius:14px;padding:2%}''',
JS=r'''const SETS=[
 {b:[['吃的','蘋果'],['車子','小汽車']],i:{吃的:['香蕉','飯糰','餅乾','麵包','葡萄'],車子:['公車','消防車','拖拉機','計程車','警車']}},
 {b:[['吃的','蘋果'],['車子','小汽車'],['動物','小狗']],i:{吃的:['香蕉','麵包','葡萄','飯糰'],車子:['公車','警車','救護車','計程車'],動物:['小貓','兔子','大象']}},
 {b:[['水果','蘋果'],['蔬菜','紅蘿蔔'],['點心','餅乾']],i:{水果:['香蕉','葡萄','草莓'],蔬菜:['花椰菜','玉米','茄子'],點心:['甜甜圈','蛋糕','糖果']}}];
let bag=[];
function round(l){ if(q===0||!bag.length) bag=shuffle(Object.entries(SETS[l].i).flatMap(([k,a])=>a.map(n=>[n,k]))); const it=bag[q%bag.length];
  app.innerHTML=head()+`<div class="ask">「${it[0]}」要放哪裡？<small>${LV[l]}</small></div><div class="big">${pic(it[0])}</div>
   <div class="opts">${SETS[l].b.map(b=>`<button class="opt bk" data-k="${b[0]}" aria-label="${b[0]}">${pic('籃子','').replace('<img','<img class="b"')}${pic(b[1],'').replace('<img','<img class="r"')}<span class="cap">${b[0]}</span></button>`).join('')}</div><div class="msg" id="msg"></div>`;
  say(it[0]+'要放哪裡'); const ans=app.querySelector(`.opt[data-k="${it[1]}"]`);
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el===ans){ el.classList.add('yes'); done('對了，'+it[0]+'是'+it[1]) } else wrong(el,ans,'再想想看') }) }''')

# ── 猜猜我是誰：線索（三個線索 → 一個一個給 → 只給一個）
APPS["clue"] = dict(TITLE="猜猜我是誰", ICON="瓢蟲", FOOT="線索機制；線索越來越少、選項越來越多", N=5, HAS=["n", "opts", "hint", "cap", "auto"], FIN="",
PICS="蜜蜂 蜘蛛 瓢蟲 蝴蝶 螞蟻 蝸牛 青蛙 魚 星星".split(),
LV='["第 1 關　三個線索，2 選 1","第 2 關　線索一個一個給，3 選 1","第 3 關　一個線索，4 選 1"]',
CSS='''.clues{display:flex;flex-direction:column;gap:1.4vmin;justify-content:center}
.opt{width:min(19vw,23vmin)!important}
.clues div{font-size:clamp(17px,3.3vmin,32px);font-weight:900;background:#fff;border:3px solid #2B2A28;border-radius:16px;padding:.3em 1em}''',
JS=r'''const A=[['蜜蜂',['我會飛','我身上有黃色和黑色的條紋','我會採花蜜']],['蜘蛛',['我有八隻腳','我會吐絲','我會結網']],['瓢蟲',['我是紅色的','我身上有黑點點','我小小的、圓圓的']],
 ['蝴蝶',['我有漂亮的翅膀','我喜歡花','我是毛毛蟲變的']],['螞蟻',['我很小','我喜歡排隊走路','我喜歡甜甜的東西']],['蝸牛',['我走得很慢','我背著一個殼','下雨天我會出來']],
 ['青蛙',['我是綠色的','我會跳','我會呱呱叫']],['魚',['我住在水裡','我會游泳','我沒有腳']]];
let bag=[];
function round(l){ if(q===0||!bag.length) bag=shuffle(A); const t=bag[q%bag.length]; const k=nopt(2+l);
  const opts=shuffle([t,...shuffle(A.filter(x=>x!==t)).slice(0,k-1)]); let shown=l===0?3:1;
  app.innerHTML=head()+`<div class="ask">猜猜我是誰？<small>${LV[l]}</small></div><div class="clues" id="cl"></div>
   <div class="opts">${opts.map(o=>card(o[0])).join('')}</div>
   <div class="row">${l===1?'<button id="more">再給一個線索</button>':''}<button id="again">再聽一次</button></div><div class="msg" id="msg"></div>`;
  const draw=()=>{document.getElementById('cl').innerHTML=t[1].slice(0,shown).map(c=>`<div>${c}</div>`).join('')};
  const read=()=>say(t[1].slice(0,shown).join('。')+'。猜猜我是誰'); draw(); read();
  document.getElementById('again').onclick=read;
  if(l===1) document.getElementById('more').onclick=e=>{ if(shown<3){shown++;draw();say(t[1][shown-1])} if(shown>=3)e.currentTarget.disabled=true };
  const ans=app.querySelector(`.opt[data-k="${t[0]}"]`);
  app.querySelectorAll('.opt').forEach(el=>el.onclick=()=>{ if(el===ans){ el.classList.add('yes'); done('答對了，我是'+t[0]) } else wrong(el,ans,'不是喔，再猜猜看') }) }''')

# ── 聖誕點點貼：一對一對應 → 指定顏色 → 指定數量
APPS["dots"] = dict(TITLE="聖誕點點貼", ICON="聖誕樹", FOOT="一對一對應 → 顏色 → 數量；每一關只多一個要求", N=3, HAS=["auto"], FIN="",
PICS="聖誕樹 紅球 黃球 藍球 星星".split(),
LV='["第 1 關　每個圈圈貼一個","第 2 關　貼指定的顏色","第 3 關　貼指定的數量"]',
CSS='''.wrap{position:relative;width:min(62vw,54vmin);aspect-ratio:1}
.wrap>img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.dot{position:absolute;width:13%;aspect-ratio:1;border-radius:50%;border:4px dashed #fff;background:rgba(255,255,255,.45);padding:0;transform:translate(-50%,-50%);display:grid;place-items:center}
.dot.on{border-color:transparent;background:none}.dot img{width:120%;height:120%;object-fit:contain}
.pal button{width:clamp(56px,11vmin,96px);aspect-ratio:1;border-radius:50%;padding:6px;display:grid;place-items:center}.pal button img{width:100%;height:100%;object-fit:contain}
.pal button.on{box-shadow:0 0 0 6px #2B2A28}''',
JS=r'''const MAXN=3;
const POS=[[50,24],[43,40],[57,40],[38,55],[50,55],[62,55],[32,70],[44,70],[56,70],[68,70]];
const COL={紅色:'紅球',黃色:'黃球',藍色:'藍球'};
function round(l){ const names=Object.keys(COL); let cur=names[0], target, need, slots;
  if(l===0){ slots=3+q; need=slots; target=null }
  else if(l===1){ slots=4+q; need=slots; target=shuffle(names)[0]; cur=null }
  else { slots=8; need=[3,5,6][q%3]; target=null }
  const pos=shuffle(POS).slice(0,slots);
  const ask=l===0?'每個圈圈貼一個貼紙':l===1?`全部貼「${target}」的貼紙`:`只貼 ${need} 個，貼好按「貼好了」`;
  app.innerHTML=head()+`<div class="ask">${ask}<small>${LV[l]}</small></div>
   <div class="wrap">${pic('聖誕樹','')}${pos.map((p,i)=>`<button class="dot" data-i="${i}" style="left:${p[0]}%;top:${p[1]}%" aria-label="圈圈"></button>`).join('')}</div>
   <div class="row pal">${l===1?names.map(n=>`<button data-c="${n}" aria-label="${n}">${pic(COL[n],'')}</button>`).join(''):''}${l===2?'<button id="ok">貼好了</button>':''}</div><div class="msg" id="msg"></div>`;
  say(ask);
  const count=()=>app.querySelectorAll('.dot.on').length;
  app.querySelectorAll('.pal button[data-c]').forEach(b=>b.onclick=()=>{cur=b.dataset.c;app.querySelectorAll('.pal button').forEach(x=>x.classList.toggle('on',x===b));say(cur)});
  app.querySelectorAll('.dot').forEach(d=>d.onclick=()=>{
    if(l===1){ if(!cur){say('先選顏色');return} if(cur!==target){errs++;say('要貼'+target+'的喔');return} }
    if(l===2&&d.classList.contains('on')){ d.classList.remove('on'); d.innerHTML=''; return }
    if(d.classList.contains('on')) return;
    d.classList.add('on'); d.innerHTML=pic(COL[cur||names[0]],''); const c=count(); say(String(c));
    if(l<2&&c===need) done(`貼了 ${c} 個，貼滿了！`,2000) });
  if(l===2) document.getElementById('ok').onclick=()=>{ const c=count(); if(c===need) done(`剛剛好 ${c} 個！`,2000); else { errs++; document.getElementById('msg').textContent=''; say(c<need?'還不夠，再貼':'太多了，點一下可以拿掉') } } }''')

for name, a in APPS.items():
    s = SHELL
    out = a.pop("OUT", f"apps/{name}.html"); pics = a.pop("PICS")
    a["IMG"] = "{" + ",".join(f'"{p}":"{uri(p)}"' for p in pics) + "}"
    a["ICON"] = uri(a["ICON"]); a["ID"] = name; a["HAS"] = json.dumps(a["HAS"])
    for k in ["CSS", "JS", "FIN", "TITLE", "FOOT", "LV", "N", "HAS", "ID", "ICON", "IMG"]:
        s = s.replace(f"@@{k}@@", str(a[k]))
    assert "@@" not in s, name
    assert not re.search("[\U0001F300-\U0001FAFF\u2600-\u27BF]", s), name + " 還有表情符號"
    (ROOT / out).write_text(s)
    print(out, len(s) // 1024, "KB")
