# 圖卡遊戲：用「賓果工作室」的 327 張圖，做出五個各自獨立的單一檔案網頁
# python3 make_games.py → games/match.html、sort.html、order.html、sudoku.html、bingo.html
# 每個檔案都把樣式、程式和用到的圖卡資料放在同一個檔案裡，學員下載一個檔案就能交給 AI 改。
import json, pathlib, html
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "games"; OUT.mkdir(exist_ok=True)
IMG = "https://mattsue1003.github.io/bingo-studio/img/"
DECK = "https://mattsue1003.github.io/slp-activity-app/"

# ───────── 圖卡資料（名稱取自賓果工作室；分類屬性是本檔自己標的）
THEMES = {"animals": "動物朋友", "fruits": "蔬菜水果", "vehicles": "交通工具", "colors": "顏色形狀",
          "weather": "天氣季節", "jobs": "職業達人", "community": "社區好鄰居", "daily": "生活自理",
          "body": "身體部位", "festivals": "節慶生活", "emotions": "情緒小臉", "actions": "動作指令", "safety": "安全小尖兵"}
# 圖和名稱不一致的兩張先不用：vehicles-21（標「纜車」，畫的是小巴士）、vehicles-23（標「娃娃車」，畫的是嬰兒推車）
SKIP = {"vehicles-21", "vehicles-23"}
SRC = json.loads((ROOT / "data" / "bingo_prompts.json").read_text(encoding="utf-8"))
P = {x["key"]: {"k": x["key"], "n": x["name"], "t": x["key"].rsplit("-", 1)[0], "c": x["clue"]} for x in SRC if x["key"] not in SKIP}

def tag(keys, **kv):
    for k in keys.split():
        P[k].update(kv)
A = lambda *ns: " ".join(f"animals-{n:02d}" for n in ns)
F = lambda *ns: " ".join(f"fruits-{n:02d}" for n in ns)
V = lambda *ns: " ".join(f"vehicles-{n:02d}" for n in ns)
# 動物：腳的數量、住哪裡、真實大小（1 最小 … 5 最大，只在差很多時才拿來排序）
tag(A(1,2,3,4,5,6,7,8,9,11,12,13,14,17,18,27,28), legs=4)
tag(A(15,16,25,26), legs=2)
tag(A(22,23), legs=6)
tag(A(19,20,21,24), legs=0)
tag(A(22,23,26), home="sky"); tag(A(19,20,21), home="water")
tag(A(1,2,3,4,5,6,7,8,9,11,12,13,14,27,28), home="land")
tag(A(22,23,24), sz=1); tag(A(3,15,16,19,26,27), sz=2); tag(A(1,11,13,25), sz=3)
tag(A(4,6,7,12,14,28), sz=4); tag(A(8,9,21), sz=5)
# 蔬果：水果或蔬菜（番茄兩邊都有人說，先不放）、顏色、大小
tag(F(1,2,3,4,5,6,7,8,9,10,11,12,13,14), kind="fruit"); tag(F(16,17,18,19,20,21,22,23,24,25,26), kind="veg")
tag(F(1,4,11,15,24), col="red"); tag(F(2,7,13,17), col="yellow"); tag(F(5,10,12,18,19,25), col="green")
tag(F(3,20), col="purple"); tag(F(6,16,26), col="orange")
tag(F(4,11), sz=1); tag(F(1,6,13), sz=2); tag(F(7,14), sz=4); tag(F(5,26), sz=5)
# 交通工具：在哪裡跑、大小
tag(V(1,2,3,4,5,6,7,8,9,10,11,12,13,14,22,24,25), way="land"); tag(V(18,19,20), way="sea"); tag(V(15,16,17), way="air")
tag(V(11,10), sz=1); tag(V(9,22), sz=2); tag(V(1,3,4,24), sz=3); tag(V(2,6,7), sz=4); tag(V(12,13,19,15), sz=5)
# 顏色形狀：從名稱拆出顏色和形狀
for k, x in P.items():
    if x["t"] == "colors":
        for zh, en in (("紅", "red"), ("橘", "orange"), ("黃", "yellow"), ("綠", "green"), ("藍", "blue"), ("紫", "purple")):
            if x["n"].startswith(zh): x["col"] = en
        for zh, en in (("圓形", "circle"), ("正方形", "square"), ("愛心", "heart")):
            if x["n"].endswith(zh): x["shape"] = en

# 有關係的兩張圖（每張圖只出現在一組裡，避免出題時兩個答案都對）
PAIRS = [("weather-17", "weather-04", "下雨的時候要撐雨傘"), ("weather-19", "weather-06", "下雪好冷，要戴手套"),
         ("weather-20", "weather-01", "晴天出門戴太陽眼鏡"), ("weather-18", "weather-12", "好冷的時候圍圍巾"),
         ("jobs-03", "vehicles-06", "消防員開消防車"), ("jobs-04", "vehicles-04", "警察開警車"),
         ("jobs-01", "community-02", "醫生在醫院工作"), ("jobs-02", "community-01", "老師在學校上課"),
         ("jobs-17", "community-06", "郵差在郵局工作"), ("jobs-05", "community-19", "廚師在餐廳煮菜"),
         ("jobs-16", "community-12", "美髮師在理髮店剪頭髮"), ("jobs-12", "vehicles-15", "機長開飛機"),
         ("jobs-11", "vehicles-17", "太空人坐火箭"), ("jobs-20", "community-21", "牙醫在牙醫診所看牙齒"),
         ("daily-01", "body-05", "刷牙要刷牙齒"), ("daily-02", "body-07", "洗手要洗乾淨每一隻手"),
         ("animals-03", "fruits-16", "兔子愛吃紅蘿蔔"), ("animals-10", "fruits-02", "猴子愛吃香蕉"),
         ("festivals-08", "festivals-09", "中秋節吃月餅、看月亮"), ("festivals-17", "festivals-18", "聖誕老公公和聖誕樹"),
         ("festivals-15", "festivals-16", "生日有蛋糕和禮物"), ("jobs-06", "vehicles-08", "農夫開拖拉機")]
# 生活順序（排序用）
SEQS = [("早上起床", ["daily-24", "daily-01", "daily-09", "daily-15"]),
        ("穿好出門", ["daily-05", "daily-06", "daily-07", "daily-08"]),
        ("晚上睡覺前", ["daily-10", "daily-03", "daily-01", "daily-13"]),
        ("一年四季", ["weather-13", "weather-14", "weather-15", "weather-16"])]
for a, b, _ in PAIRS: assert a in P and b in P, (a, b)
for _, ks in SEQS:
    for k in ks: assert k in P, k

def data(keys=None):
    ks = keys if keys is not None else list(P)
    return json.dumps({"img": IMG, "themes": THEMES, "pics": [P[k] for k in ks]}, ensure_ascii=False, separators=(",", ":"))

# ───────── 共用外觀與程式
CSS = r"""
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{min-height:100%}
body{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:#F6F2E8;color:#2B2A28;display:flex;flex-direction:column;min-height:100vh}
header{display:flex;align-items:center;gap:10px;padding:10px 16px;border-bottom:2px solid #E4DCCB;background:#FFFDF8;flex-wrap:wrap}
header b{font-size:clamp(18px,3.2vmin,26px)}header .sp{flex:1}
button,select,input{font:inherit;color:inherit}
button{cursor:pointer;border:2px solid #2B2A28;background:#fff;border-radius:14px;padding:8px 16px;font-weight:700;font-size:clamp(15px,2.4vmin,19px)}
button:focus-visible,select:focus-visible{outline:4px solid #3B64A0;outline-offset:2px}
button.on{background:#2B2A28;color:#fff}
.tabs{display:flex;gap:6px}.lv{display:flex;gap:6px}
main{flex:1;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;padding:2vmin 3vmin;gap:2vmin;text-align:center;user-select:none}
.steps{display:flex;gap:10px}
.steps i{width:clamp(18px,3.4vmin,30px);height:clamp(18px,3.4vmin,30px);border-radius:50%;border:2px solid #B9B09C;background:#fff}
.steps i.ok{background:#F2C14E;border-color:#C9962B}.steps i.now{border-color:#2B2A28;border-width:3px}
.ask{font-size:clamp(24px,5vmin,46px);font-weight:900;line-height:1.35}
.ask small{display:block;font-size:.5em;font-weight:700;color:#6B665C;margin-top:.3em}
.opts{display:flex;gap:3vmin;justify-content:center;align-items:center;flex-wrap:wrap;width:100%}
.card{width:min(24vw,26vmin);aspect-ratio:1;display:grid;place-items:center;background:#fff;border:4px solid #2B2A28;border-radius:24px;padding:6%;position:relative;transition:transform .2s,opacity .2s}
.card>img{position:absolute;inset:0;margin:auto;width:84%;height:84%;object-fit:contain;pointer-events:none;mix-blend-mode:multiply}
.card>div{position:absolute;inset:8%}.card>div img{width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply;min-width:0;min-height:0}
.card>span{position:relative}
.card .cap{position:absolute;left:0;right:0;bottom:-1.6em;font-size:clamp(14px,2.6vmin,22px);font-weight:900}
button.card{cursor:pointer}
.card.no{opacity:.25;pointer-events:none}.card.yes{border-color:#3F8A5B;background:#E5F3E9;transform:scale(1.06)}
.card.hint{border-color:#3B64A0;box-shadow:0 0 0 8px #CFDCF0}
.target{border-style:dashed;border-color:#B9B09C;width:min(30vw,30vmin)}
.row{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;align-items:center}
.msg{min-height:1.5em;font-size:clamp(20px,4vmin,36px);font-weight:900;color:#3F8A5B}
.end{font-size:clamp(28px,6vmin,58px);font-weight:900;line-height:1.5}.end .stars{font-size:1.3em;letter-spacing:.1em}
.teach{display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:center;font-size:15px;color:#6B665C}
.teach select{border:2px solid #B9B09C;border-radius:10px;padding:4px 8px;background:#fff}
.up{border:2px dashed #3B64A0;border-radius:12px;padding:5px 12px;font-weight:700;color:#3B64A0;cursor:pointer;background:#fff;display:inline-flex;gap:6px;align-items:center}.up input{position:absolute;width:1px;height:1px;opacity:0}.up:focus-within{outline:4px solid #3B64A0}.upn{font-size:14px;color:#3F8A5B;font-weight:700}
footer{padding:8px 16px;font-size:13px;color:#6B665C;text-align:center;border-top:1px solid #E4DCCB}
footer a{color:inherit}
/* 印 A4 */
#print{display:none;flex:1;padding:16px;gap:16px;flex-direction:column;align-items:center}
body.printmode #print{display:flex}body.printmode main,body.printmode .lv{display:none}
.panel{width:min(980px,100%);background:#FFFDF8;border:2px solid #E4DCCB;border-radius:16px;padding:14px 16px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center}
.panel label{display:flex;gap:6px;align-items:center;font-weight:700;font-size:16px}
.panel select,.panel input[type=number],.panel input[type=text]{border:2px solid #B9B09C;border-radius:10px;padding:5px 8px;background:#fff;font-size:16px}
.panel input[type=number]{width:5em}
.panel .chk{font-weight:400}
.panel .go{background:#2B2A28;color:#fff}
.panel .note{flex-basis:100%;font-size:14px;color:#6B665C;font-weight:400}
.sheets{display:flex;flex-direction:column;gap:16px;align-items:center}
.sheet{width:210mm;min-height:297mm;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.12);padding:12mm;display:flex;flex-direction:column;gap:6mm;color:#222}
.sheet h2{font-size:20pt;text-align:center}.sheet .sub{font-size:11pt;color:#555;text-align:center;margin-top:-4mm}
.cut{border:1.5px dashed #999;border-radius:3mm;display:grid;place-items:center;padding:2mm;position:relative;break-inside:avoid}
.cut img{width:100%;height:100%;object-fit:contain}
.cut .nm{position:absolute;bottom:1mm;left:0;right:0;text-align:center;font-size:10pt;font-weight:700}
@media print{
  @page{size:A4;margin:0}
  body{background:#fff;display:block}
  header,footer,.panel,main{display:none!important}
  #print{display:block!important;padding:0}
  .sheets{display:block;gap:0}
  .sheet{box-shadow:none;break-after:page;width:210mm;height:297mm;min-height:0;overflow:hidden}
  .sheet:last-child{break-after:auto}
}
main{overflow:auto}.target{margin-bottom:1.1em}
@media (max-height:820px){footer{display:none}.card{width:min(22vw,22vmin)}main{gap:1.4vmin;padding:1.4vmin 3vmin}}
@media (max-width:700px){.card{width:min(40vw,30vmin)}.sheet{transform-origin:top left}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""

JS = r"""
const D=__DATA__, app=document.getElementById('app');
const P={}; D.pics.forEach(p=>P[p.k]=p);
const src=k=>(P[k]&&P[k].u)||D.img+k+'.webp';
const pic=(k,cls='',cap=false,tagname='div',extra='')=>`<${tagname} class="card ${cls}" data-k="${k}" ${tagname==='button'?`aria-label="${P[k].n}"`:''} ${extra}><img src="${src(k)}" alt="${P[k].n}">${cap?`<span class="cap">${P[k].n}</span>`:''}</${tagname}>`;
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const pick=(a,n)=>shuffle(a).slice(0,n);
let sound=true, lv=0, q=0;
function say(t){ if(!sound||!('speechSynthesis' in window))return; try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='zh-TW';u.rate=.85;speechSynthesis.speak(u)}catch(e){} }
const fsb=document.getElementById('fs'), fsOK=document.fullscreenEnabled||document.webkitFullscreenEnabled;
if(!fsOK||matchMedia('(display-mode: standalone)').matches) fsb.hidden=true;
fsb.onclick=()=>{ const d=document, el=d.documentElement; if(d.fullscreenElement||d.webkitFullscreenElement){(d.exitFullscreen||d.webkitExitFullscreen).call(d)} else {(el.requestFullscreen||el.webkitRequestFullscreen).call(el)} };
document.addEventListener('fullscreenchange',()=>fsb.textContent=document.fullscreenElement?'離開全螢幕':'⛶ 全螢幕');
document.getElementById('snd').onclick=e=>{sound=!sound;e.currentTarget.textContent=sound?'🔊 聲音開':'🔇 聲音關';e.currentTarget.setAttribute('aria-pressed',sound);if(!sound&&window.speechSynthesis)speechSynthesis.cancel()};
function steps(n){ return '<div class="steps" aria-label="第 '+(q+1)+' 題，共 '+n+' 題">'+Array.from({length:n},(_,i)=>`<i class="${i<q?'ok':i===q?'now':''}"></i>`).join('')+'</div>' }
function levels(names,onPick){ const el=document.getElementById('lv'); el.innerHTML=names.map((t,i)=>`<button class="${i===lv?'on':''}" data-l="${i}" title="${t}" aria-label="${t}">${i+1}</button>`).join('');
  el.querySelectorAll('button').forEach(b=>b.onclick=()=>{lv=+b.dataset.l;q=0;onPick()}) }
function finish(name,again,up){
  app.innerHTML=`<div class="end"><div class="stars">⭐⭐⭐</div>${name}完成了！</div>
  <div class="row"><button id="re">再玩一次</button>${up?'<button id="up">下一關 →</button>':''}<button id="stop">結束，收平板</button></div>`;
  say('完成了，你好棒');
  document.getElementById('re').onclick=again; if(up) document.getElementById('up').onclick=up;
  document.getElementById('stop').onclick=()=>{app.innerHTML='<div class="end">今天玩完了 👋<br><span style="font-size:.6em;color:#6B665C">把平板交給老師，回到教具</span></div><div class="row"><button id="back">回到開始</button></div>';document.getElementById('back').onclick=again} }
// 平板玩／印 A4 切換
const tabs=document.querySelectorAll('.tabs button');
tabs.forEach(b=>b.onclick=()=>{tabs.forEach(x=>x.classList.toggle('on',x===b));document.body.classList.toggle('printmode',b.dataset.m==='print');if(b.dataset.m==='print'&&!document.querySelector('.sheet'))makeSheets();history.replaceState(null,'',b.dataset.m==='print'?'#print':'#play')});
// 上傳自己的圖：只留在這台裝置的瀏覽器裡，不會傳到網路
let upN=0;
async function readUploads(files){ const out=[];
  for(const f of files){ if(!f.type.startsWith('image/')) continue;
    const url=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(f)});
    const img=await new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=url}).catch(()=>null); if(!img) continue;
    const s=Math.min(1,700/Math.max(img.width,img.height)), c=document.createElement('canvas'); c.width=Math.round(img.width*s); c.height=Math.round(img.height*s);
    const g=c.getContext('2d'); g.fillStyle='#fff'; g.fillRect(0,0,c.width,c.height); g.drawImage(img,0,0,c.width,c.height);
    const k='mine-'+(++upN); P[k]={k,n:f.name.replace(/\.[^.]+$/,'').slice(0,12),t:'mine',c:'',u:c.toDataURL('image/jpeg',.88),w:c.width,h:c.height}; D.pics.push(P[k]); out.push(k) }
  if(out.length) D.themes.mine='我上傳的圖'; return out }
document.addEventListener('change',async e=>{ if(!e.target.classList||!e.target.classList.contains('upl')) return;
  const ks=await readUploads([...e.target.files]); e.target.value='';
  document.querySelectorAll('.upn').forEach(x=>x.textContent='已上傳 '+D.pics.filter(p=>p.t==='mine').length+' 張');
  if(ks.length&&window.onUploaded) onUploaded(ks) });
const upField=(label='上傳自己的圖')=>`<label class="up">📷 ${label}<input type="file" class="upl" accept="image/*" multiple></label><span class="upn"></span>`;
function themeOptions(list,sel){ if(D.themes.mine&&!list.includes('mine')) list=['mine',...list]; return list.map(t=>`<option value="${t}" ${t===sel?'selected':''}>${D.themes[t]}</option>`).join('') }
function sheet(title,sub,body,style=''){ return `<section class="sheet" style="${style}"><h2>${title}</h2>${sub?`<p class="sub">${sub}</p>`:''}${body}</section>` }
function cutGrid(keys,cols,sizeMM,names=true){ return `<div style="display:grid;grid-template-columns:repeat(${cols},${sizeMM}mm);gap:4mm;justify-content:center">${keys.map(k=>`<div class="cut" style="width:${sizeMM}mm;height:${sizeMM}mm;padding:${names?'2mm 2mm 6mm':'2mm'}"><img src="${src(k)}" alt="${P[k].n}">${names?`<span class="nm">${P[k].n}</span>`:''}</div>`).join('')}</div>` }
"""

def page(slug, title, icon, footer, body_js, panel_html, data_keys=None, extra_css=""):
    js = JS.replace("__DATA__", data(data_keys)) + body_js + """
if(location.hash==='#print'){document.querySelector('.tabs [data-m=print]').click()}
"""
    doc = f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}｜圖卡遊戲</title>
<meta name="description" content="{html.escape(footer)}">
<link rel="manifest" href="{slug}.webmanifest"><meta name="theme-color" content="#F6F2E8">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{title.split("：")[0]}">
<link rel="apple-touch-icon" href="icons/{slug}.png"><link rel="icon" href="icons/{slug}.png">
<style>{CSS}{extra_css}</style></head>
<body>
<header><b>{icon} {title}</b><span class="sp"></span>
<span class="tabs"><button class="on" data-m="play">平板玩</button><button data-m="print">印 A4</button></span>
<span class="lv" id="lv"></span><button id="snd" aria-pressed="true">🔊 聲音開</button><button id="fs" title="全螢幕">⛶ 全螢幕</button></header>
<main id="app"></main>
<div id="print"><div class="panel">{panel_html}</div><div class="sheets" id="sheets"></div></div>
<footer>{footer}　圖片：<a href="https://mattsue1003.github.io/bingo-studio/" target="_blank" rel="noopener">賓果工作室</a>　｜　<a href="{DECK}" target="_blank" rel="noopener">回到簡報</a></footer>
<script>{js}</script>
</body></html>
"""
    (OUT / f"{slug}.html").write_text(doc, encoding="utf-8")
    (OUT / f"{slug}.webmanifest").write_text(json.dumps({"name": title, "short_name": title.split("：")[0][:8], "start_url": f"{slug}.html", "scope": f"{slug}.html",
        "display": "standalone", "background_color": "#F6F2E8", "theme_color": "#F6F2E8",
        "icons": [{"src": f"icons/{slug}.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False), encoding="utf-8")
    print("games/" + slug + ".html", len(doc) // 1024, "KB")

UPF = """<label class="up">📷 上傳自己的圖<input type="file" class="upl" accept="image/*" multiple></label><span class="upn"></span>"""
# ═════════ 1 配對：一模一樣 → 同一類 → 有關係
MATCH_JS = r"""
const PAIRS=__PAIRS__, N=5, LV=['第 1 關　找一模一樣的','第 2 關　找同一類的','第 3 關　找有關係的'];
const playThemes=['animals','fruits','vehicles'];
let theme=new URLSearchParams(location.search).get('t')||'animals';
function teach(){ return `<div class="teach">題目主題 <select id="th">${themeOptions(Object.keys(D.themes),theme)}</select></div>` }
function bindTeach(){ const s=document.getElementById('th'); if(s) s.onchange=()=>{theme=s.value;q=0;next()} }
function next(){ levels(LV,next); if(q>=N) return finish(LV[lv].split('　')[0],()=>{q=0;next()},lv<2?()=>{lv++;q=0;next()}:null); round() }
function ask(text,small,target,opts,ok,line){
  app.innerHTML=steps(N)+`<div class="ask">${text}<small>${small}</small></div>${pic(target,'target',true)}
  <div class="opts">${opts.map(k=>pic(k,'',true,'button')).join('')}</div><div class="msg" id="msg"></div>${lv<2?teach():''}`;
  bindTeach(); say(text.replace(/<[^>]+>/g,''));
  app.querySelectorAll('button.card').forEach(el=>el.onclick=()=>{ if(el.dataset.k===ok){ el.classList.add('yes'); document.getElementById('msg').textContent=line; say(line); q++; setTimeout(next,1800) } else { el.classList.add('no'); say('再看看') } }) }
function round(){
  const pool=D.pics.filter(p=>p.t===theme).map(p=>p.k);
  if(lv===0){ const n=q<2?2:3; const t=pick(pool,1)[0]; const others=pick(pool.filter(k=>k!==t),n-1);
    ask('找一樣的','把一模一樣的圖找出來',t,shuffle([t,...others]),t,'一樣，都是'+P[t].n) }
  else if(lv===1){ const t=pick(pool,1)[0]; const same=pick(pool.filter(k=>k!==t),1)[0];
    const otherThemes=shuffle(Object.keys(D.themes).filter(x=>x!==theme&&!['colors','emotions','actions','body'].includes(x))).slice(0,2);
    const others=otherThemes.map(x=>pick(D.pics.filter(p=>p.t===x).map(p=>p.k),1)[0]);
    ask(`誰跟${P[t].n}是同一類？`,'都是'+D.themes[theme]+'的那一張',t,shuffle([same,...others]),same,`對，${P[t].n}和${P[same].n}都是${D.themes[theme]}`) }
  else { const pr=pick(PAIRS,1)[0]; const flip=Math.random()<.5; const t=flip?pr[1]:pr[0], ok=flip?pr[0]:pr[1];
    const used=new Set(PAIRS.flat()); const others=pick(PAIRS.filter(x=>x!==pr).map(x=>x[Math.random()<.5?0:1]),2);
    ask(`誰跟${P[t].n}有關係？`,'想一想，它們會一起出現',t,shuffle([ok,...others]),ok,pr[2]) } }
next();
// 印 A4：翻牌配對卡
function makeSheets(){
  const mode=document.getElementById('pm').value, n=+document.getElementById('pn').value, th=document.getElementById('pt').value;
  let keys, title;
  if(mode==='same'){ const ks=pick(D.pics.filter(p=>p.t===th).map(p=>p.k),n); keys=shuffle([...ks,...ks]); title='找一樣的：翻牌配對卡' }
  else { const ps=pick(PAIRS,n); keys=shuffle(ps.flat().slice(0,n*2).filter((_,i)=>true)); keys=shuffle(ps.flatMap(p=>[p[0],p[1]])); title='找有關係的：配對卡' }
  const per=12, pages=[];
  for(let i=0;i<keys.length;i+=per) pages.push(sheet(title,'沿虛線剪開，背面朝上排好，一次翻兩張',cutGrid(keys.slice(i,i+per),3,58,document.getElementById('pnm').checked)));
  if(mode==='rel'){ const ps=PAIRS.filter(p=>keys.includes(p[0])); pages.push(sheet('老師用：答案和說法','翻到一對時，請孩子說一句',`<ol style="font-size:15pt;line-height:2;padding-left:1.4em">${ps.map(p=>`<li>${P[p[0]].n} ＋ ${P[p[1]].n}：「${p[2]}」</li>`).join('')}</ol>`)) }
  document.getElementById('sheets').innerHTML=pages.join('') }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),400)};
"""
MATCH_PANEL = """<label>玩法 <select id="pm"><option value="same">找一樣的（同一張圖兩張）</option><option value="rel">找有關係的（消防員＋消防車）</option></select></label>
<label>主題 <select id="pt">""" + "".join(f'<option value="{k}">{v}</option>' for k, v in THEMES.items()) + """</select></label>
<label>幾對 <select id="pn"><option>4</option><option selected>6</option><option>8</option><option>12</option></select></label>
<label class="chk"><input type="checkbox" id="pnm" checked> 卡片下面印名稱</label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">「找一樣的」用上面選的主題；「找有關係的」從 22 組固定配對裡抽（下雨＋雨傘、兔子＋紅蘿蔔…），最後一頁是老師用的說法。</p>"""

# ═════════ 2 分類：依背景 → 依主題 → 依線索
SORT_JS = r"""
const N=6, LV=['第 1 關　看背景顏色分','第 2 關　看是哪一類分','第 3 關　聽線索分'];
const BG={red:['#F6C9C4','紅色背景'],green:['#CDE8C8','綠色背景'],blue:['#C9DBF2','藍色背景'],yellow:['#F8E6A6','黃色背景']};
const SH={circle:['50%','圓形背景'],square:['12%','方形背景'],diamond:['diamond','菱形背景']};
const by=(f)=>D.pics.filter(f).map(p=>p.k);
const RULES={
  bgcolor:{name:'背景顏色（紅／綠）',bg:'color',groups:[['red','紅色背景'],['green','綠色背景']]},
  bgcolor3:{name:'背景顏色（紅／綠／藍）',bg:'color',groups:[['red','紅色背景'],['green','綠色背景'],['blue','藍色背景']]},
  bgshape:{name:'背景形狀（圓形／方形）',bg:'shape',groups:[['circle','圓形背景'],['square','方形背景']]},
  theme2:{name:'哪一類（動物／蔬果）',groups:[['animals','動物',by(p=>p.t==='animals')],['fruits','蔬菜水果',by(p=>p.t==='fruits')]]},
  theme3:{name:'哪一類（動物／蔬果／交通）',groups:[['animals','動物',by(p=>p.t==='animals')],['fruits','蔬菜水果',by(p=>p.t==='fruits')],['vehicles','交通工具',by(p=>p.t==='vehicles')]]},
  legs:{name:'線索：兩隻腳／四隻腳',groups:[['2','兩隻腳',by(p=>p.legs===2)],['4','四隻腳',by(p=>p.legs===4)]]},
  home:{name:'線索：天上飛／水裡游／地上走',groups:[['sky','在天空飛',by(p=>p.home==='sky')],['water','在水裡游',by(p=>p.home==='water')],['land','在地上走',by(p=>p.home==='land')]]},
  kind:{name:'線索：水果／蔬菜',groups:[['fruit','水果',by(p=>p.kind==='fruit')],['veg','蔬菜',by(p=>p.kind==='veg')]]},
  fcol:{name:'線索：紅色／黃色／綠色的蔬果',groups:[['red','紅色的',by(p=>p.t==='fruits'&&p.col==='red')],['yellow','黃色的',by(p=>p.t==='fruits'&&p.col==='yellow')],['green','綠色的',by(p=>p.t==='fruits'&&p.col==='green')]]},
  way:{name:'線索：陸地／海上／天空',groups:[['land','在路上跑',by(p=>p.way==='land')],['sea','在海上',by(p=>p.way==='sea')],['air','在天空飛',by(p=>p.way==='air')]]},
  shape:{name:'線索：圓形／正方形／愛心',groups:[['circle','圓形',by(p=>p.shape==='circle')],['square','正方形',by(p=>p.shape==='square')],['heart','愛心',by(p=>p.shape==='heart')]]}
};
const DEF=['bgcolor','theme3','legs']; let rule=null, theme='animals', bag=[];
const bgStyle=(r,g)=>r.bg==='color'?`background:${BG[g][0]}`:(g==='diamond'?'':`background:#EFE7D6;border-radius:${SH[g][0]}`);
function items(r,n){ // 回傳 [key, 群組] 的清單，每組都有
  if(r.bg){ const ks=pick(by(p=>p.t===theme),n); return ks.map((k,i)=>[k,r.groups[i%r.groups.length][0]]) }
  const per=Math.ceil(n/r.groups.length); return shuffle(r.groups.flatMap(g=>pick(g[2],per).map(k=>[k,g[0]]))).slice(0,n) }
function basket(r,g,label){ const sw=r.bg==='color'?`<span style="display:block;width:2.2em;height:2.2em;border-radius:12px;margin:auto;background:${BG[g][0]};border:2px solid #0002"></span>`:r.bg==='shape'?`<span style="display:block;width:2.2em;height:2.2em;margin:auto;background:#EFE7D6;border:2px solid #0002;border-radius:${SH[g][0]}"></span>`:`<img src="${src(pick(r.groups.find(x=>x[0]===g)[2],1)[0])}" alt="" style="width:60%;height:60%;object-fit:contain">`;
  return `<button class="card bk" data-g="${g}" aria-label="${label}" style="border-style:dashed;width:min(26vw,24vmin);aspect-ratio:1.15">${sw}<span class="cap" style="bottom:.4em;font-size:clamp(14px,2.4vmin,20px)">${label}</span></button>` }
function teach(){ return `<div class="teach">分類規則 <select id="ru">${Object.entries(RULES).map(([k,r])=>`<option value="${k}" ${k===(rule||DEF[lv])?'selected':''}>${r.name}</option>`).join('')}</select>　背景題的圖 <select id="th">${themeOptions(['animals','fruits','vehicles','daily','jobs','weather'],theme)}</select></div>` }
function next(){ levels(LV,()=>{rule=null;bag=[];next()}); if(q>=N) return finish(LV[lv].split('　')[0],()=>{q=0;bag=[];next()},lv<2?()=>{lv++;q=0;rule=null;bag=[];next()}:null); round() }
function round(){ const rk=rule||DEF[lv], r=RULES[rk]; if(!bag.length||q===0) bag=items(r,N); const [k,g]=bag[q];
  const holder=r.bg?`<div class="card target" style="${bgStyle(r,g)};border-style:solid;border-color:#B9B09C"><img src="${src(k)}" alt="${P[k].n}"></div>`:pic(k,'target',true);
  app.innerHTML=steps(N)+`<div class="ask">${r.bg?'這張要放哪一邊？':P[k].n+'要放哪裡？'}<small>${r.name.replace('線索：','聽線索：')}</small></div>${holder}
  <div class="opts">${r.groups.map(x=>basket(r,x[0],x[1])).join('')}</div><div class="msg" id="msg"></div>${teach()}`;
  document.getElementById('ru').onchange=e=>{rule=e.target.value;q=0;bag=[];next()}; document.getElementById('th').onchange=e=>{theme=e.target.value;q=0;bag=[];next()};
  say(r.bg?'這張要放哪一邊':P[k].n+'要放哪裡');
  app.querySelectorAll('button.bk').forEach(el=>el.onclick=()=>{ const lab=r.groups.find(x=>x[0]===el.dataset.g)[1];
    if(el.dataset.g===g){ el.classList.add('yes'); const line=r.bg?'對，'+lab:'對，'+P[k].n+'是'+lab; document.getElementById('msg').textContent=line; say(line); q++; setTimeout(next,1700) }
    else { el.classList.add('no'); say('再想想看') } }) }
next();
// 印 A4：分類墊＋要剪的圖卡
function makeSheets(){
  const rk=document.getElementById('pr').value, r=RULES[rk], n=+document.getElementById('pn').value; theme=document.getElementById('pt').value;
  const its=items(r,n);
  const mats=`<div style="display:grid;grid-template-columns:repeat(${r.groups.length===3?1:2},1fr);gap:6mm;flex:1">${r.groups.map(g=>`<div style="border:3px solid #444;border-radius:6mm;display:flex;flex-direction:column;align-items:center;padding:4mm;${r.bg?bgStyle(r,g[0]):''};min-height:${r.groups.length===3?'70mm':'200mm'}"><b style="font-size:22pt">${g[1]}</b></div>`).join('')}</div>`;
  const cards=`<div style="display:grid;grid-template-columns:repeat(4,42mm);gap:4mm;justify-content:center">${its.map(([k,g])=>`<div class="cut" style="width:42mm;height:42mm;${r.bg?bgStyle(r,g):''}"><img src="${src(k)}" alt="${P[k].n}"></div>`).join('')}</div>`;
  document.getElementById('sheets').innerHTML=sheet('分類墊：'+r.name.replace('線索：',''),'把剪好的圖卡放到對的地方',mats)+sheet('要剪的圖卡','沿虛線剪開'+(r.bg?'（背景顏色或形狀就是線索）':''),cards) }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),400)};
document.getElementById('pr').innerHTML=Object.entries(RULES).map(([k,r])=>`<option value="${k}">${r.name}</option>`).join('');
"""
SORT_PANEL = """<label>分類規則 <select id="pr"></select></label>
<label>背景題用的圖 <select id="pt">""" + "".join(f'<option value="{k}">{THEMES[k]}</option>' for k in ("animals", "fruits", "vehicles", "daily", "jobs", "weather")) + """</select></label>
<label>張數 <select id="pn"><option>8</option><option selected>12</option><option>16</option><option>20</option></select></label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">第 1 頁是分類墊，第 2 頁是要剪的圖卡。背景題（紅色背景／圓形背景）會把圖卡印上背景，孩子只要看背景就能分；線索題（兩隻腳、會飛、紅色的水果）要想一想圖本身。</p>"""

# ═════════ 3 排序：看得到的大小 → 數量多少 → 真實大小／生活順序
ORDER_JS = r"""
const SEQS=__SEQS__, N=4, LV=['第 1 關　從小排到大（看得到）','第 2 關　從少排到多','第 3 關　想一想：真實大小、先做什麼'];
const MODES={size:'看得到的大小',count:'數量多少',real:'真實大小',seq:'生活順序'};
let mode=null, cnt=3, theme='animals';
function teach(){ return `<div class="teach">排序方式 <select id="md">${Object.entries(MODES).map(([k,v])=>`<option value="${k}" ${k===(mode||['size','count','real'][lv])?'selected':''}>${v}</option>`).join('')}</select> 張數 <select id="ct">${[3,4,5].map(n=>`<option ${n===cnt?'selected':''}>${n}</option>`).join('')}</select> 圖 <select id="th">${themeOptions(['animals','fruits','vehicles','jobs','daily','festivals'],theme)}</select></div>` }
function makeItems(m,n){ // 回傳依正確順序排好的 [{k, w, c}]
  if(m==='size'){ const k=pick(D.pics.filter(p=>p.t===theme).map(p=>p.k),1)[0]; return Array.from({length:n},(_,i)=>({k,w:35+i*(65/(n-1)),c:1})) }
  if(m==='count'){ const k=pick(D.pics.filter(p=>p.t===theme).map(p=>p.k),1)[0]; return Array.from({length:n},(_,i)=>({k,w:100,c:i+1})) }
  if(m==='real'){ const t=['animals','fruits','vehicles'].includes(theme)?theme:'animals'; const tiers=[...new Set(D.pics.filter(p=>p.t===t&&p.sz).map(p=>p.sz))].sort(); const use=pick(tiers,Math.min(n,tiers.length)).sort();
    return use.map(s=>({k:pick(D.pics.filter(p=>p.t===t&&p.sz===s).map(p=>p.k),1)[0],w:100,c:1})) }
  const s=pick(SEQS,1)[0]; return s[1].slice(0,n).map(k=>({k,w:100,c:1,seq:s[0]})) }
function face(it){ if(it.c>1||mode==='count'||(!mode&&lv===1)) return `<div style="display:grid;grid-template-columns:repeat(${it.c>4?3:2},1fr);gap:4%;width:100%;height:100%;place-items:center">${Array.from({length:it.c},()=>`<img src="${src(it.k)}" alt="" style="width:100%;height:100%">`).join('')}</div>`;
  return `<img src="${src(it.k)}" alt="${P[it.k].n}" style="width:${it.w*.84}%;height:${it.w*.84}%">` }
let goal=[], placed=0;
function next(){ levels(LV,()=>{mode=null;next()}); if(q>=3) return finish(LV[lv].split('　')[0],()=>{q=0;next()},lv<2?()=>{lv++;q=0;mode=null;next()}:null); round() }
function round(){ const m=mode||['size','count',Math.random()<.5?'real':'seq'][lv]; const n=m==='seq'?Math.min(cnt+1,4):cnt;
  goal=makeItems(m,n); placed=0; const shown=shuffle(goal.map((g,i)=>({...g,i})));
  const what=m==='size'?'從小排到大':m==='count'?'從少排到多':m==='real'?'從小排到大（真的有多大？）':'先做什麼？排排看';
  app.innerHTML=steps(3)+`<div class="ask">${what}<small>${m==='seq'?goal[0].seq:'點最'+(m==='count'?'少':'小')+'的那一張開始'}</small></div>
  <div class="row" id="slots">${goal.map((_,i)=>`<div class="card target" style="width:min(17vw,17vmin)"><span style="font-size:clamp(20px,4vmin,34px);font-weight:900;color:#B9B09C">${i+1}</span></div>`).join('')}</div>
  <div class="opts">${shown.map(g=>`<button class="card" data-i="${g.i}" aria-label="${P[g.k].n}${g.c>1?' '+g.c+' 個':''}" style="width:min(19vw,20vmin)">${face(g)}</button>`).join('')}</div><div class="msg" id="msg"></div>${teach()}`;
  ['md','ct','th'].forEach(id=>document.getElementById(id).onchange=e=>{ if(id==='md')mode=e.target.value; if(id==='ct')cnt=+e.target.value; if(id==='th')theme=e.target.value; q=0; next() });
  say(what);
  app.querySelectorAll('.opts .card').forEach(el=>el.onclick=()=>{ const i=+el.dataset.i;
    if(i===placed){ const slot=document.getElementById('slots').children[placed]; slot.innerHTML=el.innerHTML; slot.classList.add('yes'); el.style.visibility='hidden'; placed++;
      if(m==='seq') say(P[goal[i].k].n); if(placed===goal.length){ document.getElementById('msg').textContent='排好了！'; say('排好了，我們一起說一次'); q++; setTimeout(next,2000) } }
    else { el.classList.add('hint'); setTimeout(()=>el.classList.remove('hint'),600); say(m==='seq'?'再想想，先做哪一個':m==='count'?'找更少的':'找更小的') } }) }
next();
// 印 A4：排序學習單（一頁三題）
function makeSheets(){ const m=document.getElementById('pm').value, n=+document.getElementById('pn').value; theme=document.getElementById('pt').value; mode=m;
  const rows=[0,1,2].map(()=>makeItems(m,m==='seq'?4:n)); const W=m==='seq'?40:Math.floor(170/n)-4;
  const body=rows.map(r=>`<div style="border:1.5px solid #bbb;border-radius:4mm;padding:4mm;display:flex;flex-direction:column;gap:3mm">
    <div style="display:flex;gap:3mm;justify-content:center">${r.map((_,i)=>`<div style="width:${W}mm;height:${W}mm;border:2px solid #666;border-radius:3mm;display:grid;place-items:center;font-size:18pt;color:#aaa">${i+1}</div>`).join('')}</div>
    <div style="display:flex;gap:3mm;justify-content:center">${shuffle(r).map(it=>`<div class="cut" style="width:${W}mm;height:${W}mm">${face(it)}</div>`).join('')}</div></div>`).join('');
  document.getElementById('sheets').innerHTML=sheet('排排看：'+MODES[m],{size:'剪下來，從小排到大',count:'剪下來，從少排到多',real:'剪下來，依真實大小從小排到大',seq:'剪下來，依先後順序排好'}[m],body); mode=null }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),400)};
"""
ORDER_PANEL = """<label>排序方式 <select id="pm"><option value="size">看得到的大小</option><option value="count">數量多少</option><option value="real">真實大小</option><option value="seq">生活順序</option></select></label>
<label>每題張數 <select id="pn"><option>3</option><option selected>4</option><option>5</option></select></label>
<label>圖 <select id="pt">""" + "".join(f'<option value="{k}">{THEMES[k]}</option>' for k in ("animals", "fruits", "vehicles", "jobs", "daily", "festivals")) + """</select></label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">一頁三題：上排是放答案的格子，下排是要剪的圖。「真實大小」只用動物、蔬果、交通工具，而且只挑大小差很多的；「生活順序」用早上起床、穿好出門、睡覺前、四季。</p>"""

# ═════════ 4 圖片數獨：2×2 → 3×3 → 4×4
SUDOKU_JS = r"""
const LV=['第 1 關　2×2','第 2 關　3×3','第 3 關　4×4'], SZ=[2,3,4], HOLES=[[1,2],[3,4],[6,8]];
let theme='animals', grid=[], sol=[], syms=[], sel=null, boxes=true;
function latin(n){ let g=Array.from({length:n},(_,r)=>Array.from({length:n},(_,c)=>(r*(n===4?2:1)+Math.floor(r/2)*(n===4?1:0)+c)%n));
  if(n===4){ g=[[0,1,2,3],[2,3,0,1],[1,0,3,2],[3,2,1,0]]; const band=shuffle([0,1]); const rows=band.flatMap(b=>shuffle([b*2,b*2+1])); const st=shuffle([0,1]); const cols=st.flatMap(s=>shuffle([s*2,s*2+1])); g=rows.map(r=>cols.map(c=>g[r][c])) }
  else { const rows=shuffle([...Array(n).keys()]), cols=shuffle([...Array(n).keys()]); g=rows.map(r=>cols.map(c=>g[r][c])) }
  const perm=shuffle([...Array(n).keys()]); return g.map(r=>r.map(v=>perm[v])) }
function teach(){ return `<div class="teach">圖 <select id="th">${themeOptions(['animals','fruits','vehicles','colors','weather','emotions'],theme)}</select></div>` }
function next(){ levels(LV,next); round() }
function cellOK(r,c,v){ const n=grid.length; for(let i=0;i<n;i++){ if(i!==c&&grid[r][i]===v) return '這一排已經有'+P[syms[v]].n+'了'; if(i!==r&&grid[i][c]===v) return '這一直排已經有'+P[syms[v]].n+'了' }
  if(n===4&&boxes){ const br=r-r%2, bc=c-c%2; for(let i=br;i<br+2;i++)for(let j=bc;j<bc+2;j++) if((i!==r||j!==c)&&grid[i][j]===v) return '這一格小方塊已經有'+P[syms[v]].n+'了' } return '' }
function draw(){ const n=grid.length, S=n===4?'min(15vw,13vmin)':n===3?'min(19vw,16vmin)':'min(24vw,20vmin)';
  app.innerHTML=`<div class="ask">每一橫排、每一直排都不能一樣${n===4?'（2×2 小方塊也不能一樣）':''}<small>先點空格，再點下面的圖</small></div>
  <div style="display:grid;grid-template-columns:repeat(${n},${S});gap:6px;padding:6px;background:#2B2A28;border-radius:16px">${grid.map((row,r)=>row.map((v,c)=>{ const fixed=sol[r][c]!==null&&grid0[r][c]!==null;
    const st=n===4?`margin:${r%2===1&&r<3?'0 0 6px':'0'} ${c%2===1&&c<3?'6px':'0'} 0 0;`:'';
    return `<button class="card ${sel&&sel[0]===r&&sel[1]===c?'hint':''}" data-r="${r}" data-c="${c}" ${fixed?'disabled':''} aria-label="第 ${r+1} 排第 ${c+1} 格${v===null?' 空格':' '+P[syms[v]].n}" style="width:${S};border-radius:12px;border-width:3px;${fixed?'background:#EFE7D6;':''}${st}">${v===null?'':`<img src="${src(syms[v])}" alt="">`}</button>`}).join('')).join('')}</div>
  <div class="opts">${syms.map((k,i)=>`<button class="card" data-v="${i}" aria-label="${P[k].n}" style="width:min(14vw,12vmin)"><img src="${src(k)}" alt=""></button>`).join('')}<button data-v="x" style="font-size:18px">擦掉</button></div>
  <div class="msg" id="msg"></div>${teach()}`;
  document.getElementById('th').onchange=e=>{theme=e.target.value;round()};
  app.querySelectorAll('[data-r]').forEach(b=>b.onclick=()=>{sel=[+b.dataset.r,+b.dataset.c];draw()});
  app.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{ if(!sel){say('先點一個空格');document.getElementById('msg').textContent='先點一個空格';return}
    const [r,c]=sel; if(b.dataset.v==='x'){grid[r][c]=null;draw();return}
    const v=+b.dataset.v, why=cellOK(r,c,v); if(why){ document.getElementById('msg').style.color='#9A5B12'; document.getElementById('msg').textContent=why; say(why); return }
    grid[r][c]=v; say(P[syms[v]].n); sel=null;
    if(grid.every(row=>row.every(x=>x!==null))){ draw(); document.getElementById('msg').textContent='全部填好了！'; say('全部填好了'); setTimeout(()=>finish(LV[lv].split('　')[0],round,lv<2?()=>{lv++;next()}:null),1600) } else draw() }) }
let grid0=[];
function build(n,holes){ sol=latin(n); syms=pick(D.pics.filter(p=>p.t===theme).map(p=>p.k),n);
  const cells=shuffle([...Array(n*n).keys()]).slice(0,holes); grid=sol.map(r=>[...r]); cells.forEach(i=>grid[Math.floor(i/n)][i%n]=null); grid0=grid.map(r=>[...r]) }
window.onUploaded=()=>{ const s=document.getElementById('pt'); if(!s.querySelector('[value=mine]')) s.insertAdjacentHTML('afterbegin','<option value="mine">我上傳的圖</option>'); s.value='mine'; theme='mine'; if(D.pics.filter(p=>p.t==='mine').length>=SZ[lv]) round(); else draw() };
function round(){ const n=SZ[lv], h=HOLES[lv]; if(D.pics.filter(p=>p.t===theme).length<n) theme='animals'; build(n,h[0]+Math.floor(Math.random()*(h[1]-h[0]+1))); sel=null; draw(); say('每一排都不能一樣') }
next();
// 印 A4：一頁兩題＋要剪的圖
function makeSheets(){ const n=+document.getElementById('pn').value, h=+document.getElementById('ph').value; theme=document.getElementById('pt').value; if(D.pics.filter(p=>p.t===theme).length<n){alert(n+'×'+n+' 要 '+n+' 張不同的圖，目前只有 '+D.pics.filter(p=>p.t===theme).length+' 張');return}
  const S=n===4?34:n===3?42:54; let pages=[], pieces=[];
  const puzzles=[0,1].map(()=>{ build(n,Math.min(h,n*n-1)); const blanks=[]; grid.forEach((row,r)=>row.forEach((v,c)=>{ if(v===null) blanks.push(syms[sol[r][c]]) })); pieces.push(...blanks);
    return `<div style="display:grid;grid-template-columns:repeat(${n},${S}mm);border:3px solid #222;margin:auto">${grid.map((row,r)=>row.map((v,c)=>`<div style="width:${S}mm;height:${S}mm;border:1px solid #888;${n===4&&c%2===1&&c<3?'border-right:3px solid #222;':''}${n===4&&r%2===1&&r<3?'border-bottom:3px solid #222;':''}display:grid;place-items:center;padding:2mm">${v===null?'':`<img src="${src(syms[v])}" alt="" style="width:100%;height:100%;object-fit:contain">`}</div>`).join('')).join('')}</div>` });
  pages.push(sheet(`圖片數獨 ${n}×${n}`,'每一橫排、每一直排都不能一樣'+(n===4?'；粗線框起來的 2×2 也不能一樣':'')+'。剪下面的圖，放進空格。',puzzles.join('<div style="height:6mm"></div>')+`<div style="margin-top:auto"><p style="font-size:11pt;color:#555;margin-bottom:2mm">✂ 剪下來放進空格（兩題的圖都在這裡）</p>${cutGrid(shuffle(pieces),Math.min(8,Math.max(4,pieces.length)),Math.min(24,S-6),false)}</div>`));
  document.getElementById('sheets').innerHTML=pages.join('') }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),400)};
"""
SUDOKU_PANEL = """<label>大小 <select id="pn"><option value="2">2×2</option><option value="3" selected>3×3</option><option value="4">4×4</option></select></label>
""" + UPF + """<label>空格數 <select id="ph"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>6</option><option>8</option></select></label>
<label>圖 <select id="pt">""" + "".join(f'<option value="{k}">{THEMES[k]}</option>' for k in ("animals", "fruits", "vehicles", "colors", "weather", "emotions")) + """</select></label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">一頁兩題，下方是要剪下來填進空格的圖。2×2 先從 1 個空格開始；4×4 會加上「2×2 小方塊也不能一樣」的規則。</p>"""

# ═════════ 5 賓果：看圖 → 聽名稱 → 聽線索
BINGO_JS = r"""
const LV=['第 1 關　看圖喊','第 2 關　只說名稱','第 3 關　只給線索'];
let drawn=[], pool=[], cur=null, theme='animals';
function teach(){ return `<div class="teach">抽題主題 <select id="th">${themeOptions(Object.keys(D.themes),theme)}</select>　<button id="rs" style="font-size:15px;padding:4px 10px">重新開始</button></div>` }
function reset(){ pool=shuffle(D.pics.filter(p=>p.t===theme).map(p=>p.k)); drawn=[]; cur=null }
function next(){ levels(LV,next); draw() }
function draw(){ const hide=lv>0&&cur, mode=['看圖','名稱','線索'][lv];
  app.innerHTML=`<div class="ask">${cur?(lv===0?P[cur].n:lv===1?'「'+P[cur].n+'」':'線索：'+P[cur].c):'按「抽一張」開始'}<small>${cur?(lv===0?'找找看，你的卡上有沒有':lv===1?'聽名稱，找圖':'聽線索，猜猜是誰'):'第 '+(lv+1)+' 關：'+mode}</small></div>
  ${cur?`<div class="card target" style="${hide?'filter:blur(0)':''}">${hide?`<span style="font-size:clamp(60px,14vmin,120px)">❓</span>`:`<img src="${src(cur)}" alt="${P[cur].n}">`}</div>`:''}
  <div class="row"><button id="dr" class="on" style="font-size:clamp(20px,3.6vmin,30px);padding:12px 26px">抽一張</button>${cur?'<button id="again">再說一次</button>':''}${hide?'<button id="show">揭曉</button>':''}</div>
  <div class="row" style="gap:6px;max-width:92vw">${drawn.slice(0,-1).slice(-12).map(k=>`<img src="${src(k)}" alt="${P[k].n}" title="${P[k].n}" style="width:min(7vw,6vmin);background:#fff;border-radius:8px;border:2px solid #E4DCCB">`).join('')}</div>
  <div class="teach">已經抽 ${drawn.length} 張，還有 ${pool.length} 張</div>${teach()}`;
  document.getElementById('th').onchange=e=>{theme=e.target.value;reset();draw()}; document.getElementById('rs').onclick=()=>{reset();draw()};
  document.getElementById('dr').onclick=()=>{ if(!pool.length){ say('都抽完了'); return } cur=pool.pop(); drawn.push(cur); draw(); speak() };
  if(cur){ document.getElementById('again').onclick=speak; if(hide) document.getElementById('show').onclick=()=>{ lv=0; draw(); lv=+document.querySelector('#lv .on').dataset.l } } }
window.onUploaded=()=>{ const box=document.getElementById('pths'); if(!box.querySelector('[value=mine]')) box.insertAdjacentHTML('afterbegin','<label class="chk"><input type="checkbox" class="pth" value="mine" checked> 我上傳的圖</label>'); theme='mine'; reset(); draw() };
function speak(){ if(!cur) return; say(lv===2?P[cur].c:P[cur].n) }
reset(); next();
// 印 A4：賓果卡＋抽題卡
function makeSheets(){
  const ths=[...document.querySelectorAll('.pth:checked')].map(x=>x.value); if(!ths.length){alert('至少選一個主題');return}
  const n=+document.getElementById('pg').value, cards=+document.getElementById('pc').value, title=document.getElementById('ptl').value||'圖卡賓果', free=document.getElementById('pf').checked&&n===5;
  const all=D.pics.filter(p=>ths.includes(p.t)).map(p=>p.k), need=n*n-(free?1:0);
  if(all.length<need){alert('圖不夠：這些主題只有 '+all.length+' 張，'+n+'×'+n+' 需要 '+need+' 張');return}
  const poolN=Math.min(all.length,Math.max(need+6,+document.getElementById('pp').value||0)); const use=pick(all,poolN);
  const W=n===5?170:n===4?150:130, cell=W/n, per=n===5?1:2; const html=[];
  const seen=new Set();
  const cardHTML=i=>{ let ks; for(let t=0;t<50;t++){ ks=pick(use,need); const sig=[...ks].sort().join(); if(!seen.has(sig)){seen.add(sig);break} }
    if(free) ks.splice(12,0,null);
    return `<div style="display:flex;flex-direction:column;align-items:center;gap:2mm"><div style="font-size:16pt;font-weight:900">${title}<span style="font-size:10pt;color:#777;font-weight:400">　No.${i+1}</span></div>
    <div style="display:grid;grid-template-columns:repeat(${n},${cell}mm);border:3px solid #222">${ks.map(k=>`<div style="width:${cell}mm;height:${cell}mm;border:1px solid #777;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:1.5mm;overflow:hidden">${k?`<img src="${src(k)}" alt="" style="width:100%;min-height:0;flex:1;object-fit:contain">${document.getElementById('pnm').checked?`<span style="font-size:${n===5?8:10}pt;font-weight:700">${P[k].n}</span>`:''}`:'<b style="font-size:16pt">FREE</b>'}</div>`).join('')}</div></div>` };
  for(let i=0;i<cards;i+=per) html.push(`<section class="sheet" style="justify-content:space-around">${Array.from({length:Math.min(per,cards-i)},(_,j)=>cardHTML(i+j)).join('<div style="border-top:1.5px dashed #aaa"></div>')}</section>`);
  if(document.getElementById('pcall').checked) for(let i=0;i<use.length;i+=20) html.push(sheet('抽題卡','剪開後放進袋子裡，一次抽一張',cutGrid(use.slice(i,i+20),4,42,true)));
  document.getElementById('sheets').innerHTML=html.join('') }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),600)};
"""
BINGO_PANEL = """<label>標題 <input type="text" id="ptl" value="圖卡賓果" size="8"></label>
<label>格數 <select id="pg"><option value="3" selected>3×3</option><option value="4">4×4</option><option value="5">5×5</option></select></label>
<label>張數（學生人數） <input type="number" id="pc" value="10" min="1" max="60"></label>
<label>抽題池張數 <input type="number" id="pp" value="15" min="9" max="80"></label>
<label class="chk"><input type="checkbox" id="pnm" checked> 格子印名稱</label>
<label class="chk"><input type="checkbox" id="pf" checked> 5×5 中間 FREE</label>
<label class="chk"><input type="checkbox" id="pcall" checked> 加印抽題卡</label>
""" + UPF + """
<span id="pths" style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:6px 14px">""" + "".join(f'<label class="chk"><input type="checkbox" class="pth" value="{k}" {"checked" if k == "animals" else ""}> {v}</label>' for k, v in THEMES.items()) + """</span>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">每張賓果卡都不一樣。3×3、4×4 一頁兩張，5×5 一頁一張。抽題池越小，越快有人連線；給年紀小的孩子，用 3×3、抽題池 12–15 張。</p>"""


page("match", "配對：找一樣、找同類、找有關係", "🔗", "配對機制：一模一樣 → 同一類 → 有關係。沒有計時、答錯不扣分、聲音可以關。",
     MATCH_JS.replace("__PAIRS__", json.dumps([list(p) for p in PAIRS], ensure_ascii=False)), MATCH_PANEL)
page("sort", "分類：放進哪一邊", "🧺", "組合（分類）機制：看背景 → 看類別 → 聽線索。沒有計時、答錯不扣分、聲音可以關。", SORT_JS, SORT_PANEL)
page("order", "排序：排排看", "🪜", "排序機制：看得到的大小 → 數量多少 → 真實大小、生活順序。沒有計時、答錯不扣分。",
     ORDER_JS.replace("__SEQS__", json.dumps(SEQS, ensure_ascii=False)), ORDER_PANEL)
page("sudoku", "圖片數獨", "🧩", "規則推理：每一橫排、每一直排都不能一樣。2×2 → 3×3 → 4×4，填錯會提醒、不扣分。", SUDOKU_JS, SUDOKU_PANEL)
page("bingo", "圖卡賓果", "🎯", "賓果生成器：印 A4 賓果卡給學生；上課用「平板玩」抽題，看圖 → 聽名稱 → 聽線索。", BINGO_JS, BINGO_PANEL)

# ═════════ 6 配對牌卡生成器：上傳圖片 → 每張 2 或 3 張一組
PAIRS_JS = r"""
const LV=['第 1 關　牌面朝上找','第 2 關　翻牌 4 組','第 3 關　翻牌 6 組'];
let theme='animals', group=2, cards=[], open=[], done=new Set(), lock=false;
const poolKeys=()=>D.pics.filter(p=>p.t===theme).map(p=>p.k);
function teach(){ return `<div class="teach">圖 <select id="th">${themeOptions(['animals','fruits','vehicles','daily','jobs','weather','festivals'],theme)}</select>　幾張一組 <select id="gp"><option value="2" ${group===2?'selected':''}>2 張</option><option value="3" ${group===3?'selected':''}>3 張</option></select>　${upField()}</div>` }
window.onUploaded=()=>{ theme='mine'; const s=document.getElementById('pt'); if(!s.querySelector('[value=mine]')) s.insertAdjacentHTML('afterbegin','<option value="mine">我上傳的圖</option>'); s.value='mine'; if(document.body.classList.contains('printmode')) makeSheets(); else round() };
function next(){ levels(LV,next); round() }
function round(){ const n=[3,4,6][lv], ks=pick(poolKeys(),Math.min(n,poolKeys().length)); cards=shuffle(ks.flatMap(k=>Array(group).fill(k))); open=[]; done=new Set(); lock=false; draw(); say('找出一樣的') }
function draw(){ const up=lv===0, cols=cards.length<=9?(cards.length%3===0&&cards.length<=9?3:4):cards.length<=12?4:6, W=`min(${Math.floor(88/cols)}vw,${cols>4?13:cols>3?17:20}vh)`;
  app.innerHTML=`<div class="ask">找出 ${group} 張一樣的<small>${up?'牌面朝上，點一樣的':'一次翻 '+group+' 張，記住它們在哪裡'}</small></div>
  <div style="display:grid;grid-template-columns:repeat(${cols},${W});gap:1.4vmin">${cards.map((k,i)=>{ const show=up||open.includes(i)||done.has(i);
    return `<button class="card ${done.has(i)?'yes':open.includes(i)?'hint':''}" data-i="${i}" ${done.has(i)?'disabled':''} aria-label="${show?P[k].n:'蓋著的第 '+(i+1)+' 張'}" style="width:${W};border-width:3px;border-radius:16px;${show?'':'background:repeating-linear-gradient(45deg,#F2C14E 0 12px,#F7DC8C 12px 24px)'}">${show?`<img src="${src(k)}" alt="">`:''}</button>` }).join('')}</div>
  <div class="msg" id="msg"></div>${teach()}`;
  document.getElementById('th').onchange=e=>{theme=e.target.value;round()}; document.getElementById('gp').onchange=e=>{group=+e.target.value;round()};
  app.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{ const i=+b.dataset.i; if(lock||open.includes(i)||done.has(i)) return; open.push(i);
    if(open.length<group){ draw(); return }
    const k=cards[open[0]];
    if(open.every(j=>cards[j]===k)){ open.forEach(j=>done.add(j)); open=[]; draw(); document.getElementById('msg').textContent='找到了，'+P[k].n; say('找到了，'+P[k].n);
      if(done.size===cards.length) setTimeout(()=>finish(LV[lv].split('　')[0],round,lv<2?()=>{lv++;next()}:null),1500) }
    else { lock=true; draw(); say('不一樣，再找找'); setTimeout(()=>{open=[];lock=false;draw()},up?700:1300) } }) }
next();
// 印 A4：正面＋背面（雙面列印時背面左右相反）
function makeSheets(){ const n=+document.getElementById('pn').value, g=+document.getElementById('pg').value, per=+document.getElementById('pp').value; theme=document.getElementById('pt').value;
  const pool=poolKeys(); if(!pool.length){alert('先上傳圖片或選一個主題');return}
  const ks=pool.length>=n?pick(pool,n):pool; const all=shuffle(ks.flatMap(k=>Array(g).fill(k)));
  const [cols,mm]={6:[2,80],12:[3,58],20:[4,42]}[per], nm=document.getElementById('pnm').checked, pages=[];
  for(let i=0;i<all.length;i+=per){ const part=all.slice(i,i+per);
    pages.push(sheet('配對牌卡',`${ks.length} 種圖 × 每種 ${g} 張 ＝ ${all.length} 張　第 ${i/per+1} 頁`,cutGrid(part,cols,mm,nm)));
    if(document.getElementById('pbk').checked){ const rows=[]; for(let r=0;r<part.length;r+=cols) rows.push(part.slice(r,r+cols)); const pad=rows.map(r=>{const a=[...r];while(a.length<cols)a.push(null);return a.reverse()}).flat();
      pages.push(`<section class="sheet"><h2 style="visibility:hidden">背面</h2><div style="display:grid;grid-template-columns:repeat(${cols},${mm}mm);gap:4mm;justify-content:center">${pad.map(x=>`<div class="cut" style="width:${mm}mm;height:${mm}mm;${x?'background:repeating-linear-gradient(45deg,#F2C14E 0 4mm,#F7DC8C 4mm 8mm)':'border-color:transparent'}"></div>`).join('')}</div></section>`) } }
  document.getElementById('sheets').innerHTML=pages.join('') }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),600)};
"""
PAIRS_PANEL = UPF + """<label>或用現成的圖 <select id="pt">""" + "".join(f'<option value="{k}">{v}</option>' for k, v in THEMES.items()) + """</select></label>
<label>幾種圖 <select id="pn"><option>4</option><option selected>6</option><option>8</option><option>10</option><option>12</option></select></label>
<label>每種幾張 <select id="pg"><option value="2" selected>2 張（一對）</option><option value="3">3 張（一組）</option></select></label>
<label>一頁幾張 <select id="pp"><option value="6">6（大）</option><option value="12" selected>12</option><option value="20">20（小）</option></select></label>
<label class="chk"><input type="checkbox" id="pnm"> 印名稱</label><label class="chk"><input type="checkbox" id="pbk" checked> 加印背面</label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">上傳 10 張圖、每種 2 張就是 20 張牌；每種 3 張就是 30 張。要印背面時選「雙面列印、長邊翻頁」，背面已經左右對調好。上傳的圖只留在這台裝置，不會傳到網路。</p>"""

# ═════════ 7 直線拼圖生成器：直切／橫切／格子切，可以混 2–3 組
PUZZLE_JS = r"""
const LV=['第 1 關　2 塊','第 2 關　4 塊','第 3 關　6 塊'], NS=[2,4,6];
let theme='animals', cut='v', order=[], sel=null, key=null, t0=0, tick=null, timed=false;
const poolKeys=()=>D.pics.filter(p=>p.t===theme).map(p=>p.k);
function shape(n,c){ if(c==='v') return [1,n]; if(c==='h') return [n,1]; return {2:[1,2],3:[1,3],4:[2,2],6:[2,3],8:[2,4],9:[3,3],12:[3,4]}[n]||[2,Math.ceil(n/2)] }
const ratio=k=>P[k].u?P[k].w/P[k].h:1;
function piece(k,idx,R,C,extra=''){ const r=Math.floor(idx/C), c=idx%C;
  return `background-image:url('${src(k)}');background-size:${C*100}% ${R*100}%;background-position:${C>1?c/(C-1)*100:0}% ${R>1?r/(R-1)*100:0}%;${extra}` }
function teach(){ return `<div class="teach">切法 <select id="ct"><option value="v" ${cut==='v'?'selected':''}>直切（長條）</option><option value="h" ${cut==='h'?'selected':''}>橫切（長條）</option><option value="g" ${cut==='g'?'selected':''}>格子切</option></select>　圖 <select id="th">${themeOptions(['animals','fruits','vehicles','festivals','community','jobs'],theme)}</select>　<label><input type="checkbox" id="tm" ${timed?'checked':''}> 計時</label>　${upField()}</div>` }
window.onUploaded=()=>{ theme='mine'; const s=document.getElementById('pt'); if(!s.querySelector('[value=mine]')) s.insertAdjacentHTML('afterbegin','<option value="mine">我上傳的圖</option>'); s.value='mine'; if(document.body.classList.contains('printmode')) makeSheets(); else round() };
function next(){ levels(LV,next); round() }
function round(){ key=pick(poolKeys(),1)[0]; const n=NS[lv]; do{ order=shuffle([...Array(n).keys()]) }while(order.every((v,i)=>v===i)); sel=null; t0=Date.now(); clearInterval(tick); if(timed) tick=setInterval(()=>{const e=document.getElementById('tt'); if(e) e.textContent=Math.round((Date.now()-t0)/1000)+' 秒'},500); draw(); say('把圖拼回來') }
function draw(){ const n=NS[lv], [R,C]=shape(n,cut), ar=ratio(key), W=Math.min(70,58*ar), solved=order.every((v,i)=>v===i);
  app.innerHTML=`<div class="ask">把圖拼回來<small>點一塊，再點另一塊，兩塊會交換${timed?'　<b id="tt">0 秒</b>':''}</small></div>
  <div style="display:flex;gap:3vmin;align-items:center;flex-wrap:wrap;justify-content:center">
  <div style="display:grid;grid-template-columns:repeat(${C},1fr);grid-template-rows:repeat(${R},1fr);gap:${solved?0:'6px'};width:min(${W}vmin,80vw);aspect-ratio:${ar};transition:gap .4s">${order.map((v,i)=>`<button data-i="${i}" aria-label="第 ${i+1} 塊" style="padding:0;border-radius:${solved?0:'8px'};border:${sel===i?'4px solid #3B64A0':solved?'0':'2px solid #2B2A28'};${piece(key,v,R,C)}"></button>`).join('')}</div>
  <figure style="text-align:center;color:#6B665C;font-size:14px"><img src="${src(key)}" alt="完成的樣子" style="width:min(16vmin,22vw);background:#fff;border-radius:10px;border:2px solid #E4DCCB"><figcaption>完成的樣子</figcaption></figure></div>
  <div class="msg" id="msg"></div>${teach()}`;
  document.getElementById('ct').onchange=e=>{cut=e.target.value;round()}; document.getElementById('th').onchange=e=>{theme=e.target.value;round()}; document.getElementById('tm').onchange=e=>{timed=e.target.checked;round()};
  if(solved) return;
  app.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{ const i=+b.dataset.i; if(sel===null){sel=i;draw();return} if(sel!==i){[order[sel],order[i]]=[order[i],order[sel]]} sel=null;
    if(order.every((v,j)=>v===j)){ clearInterval(tick); const s=Math.round((Date.now()-t0)/1000); draw(); const line=timed?`拼好了！${s} 秒`:'拼好了！'; document.getElementById('msg').textContent=line; say('拼好了'); setTimeout(()=>finish(LV[lv].split('　')[0],round,lv<2?()=>{lv++;next()}:null),2200) } else draw() }) }
next();
// 印 A4：每組一張大圖＋虛線，外框可以加顏色
const RIM=['#E2574C','#3B82C4','#3F9B5B','#E7A53A','#8B5CC4','#E07AA8'];
function makeSheets(){ theme=document.getElementById('pt').value; const sets=+document.getElementById('ps').value, n=+document.getElementById('pn').value, c=document.getElementById('pc').value, rim=document.getElementById('prim').checked, peek=document.getElementById('ppk').checked;
  const pool=poolKeys(); if(!pool.length){alert('先上傳圖片或選一個主題');return}
  const ks=pool.length>=sets?pick(pool,sets):Array.from({length:sets},(_,i)=>pool[i%pool.length]); const [R,C]=shape(n,c==='mix'?['v','h','g'][0]:c);
  const blocks=ks.map((k,j)=>{ const cc=c==='mix'?['v','h','g'][j%3]:c, [R,C]=shape(n,cc), ar=ratio(k); let w=170,h=w/ar; if(h>115){h=115;w=h*ar}
    const lines=[...Array(C-1).keys()].map(x=>`<div style="position:absolute;top:0;bottom:0;left:${(x+1)/C*100}%;border-left:1.6px dashed #333"></div>`).join('')+[...Array(R-1).keys()].map(y=>`<div style="position:absolute;left:0;right:0;top:${(y+1)/R*100}%;border-top:1.6px dashed #333"></div>`).join('');
    return `<div style="display:flex;flex-direction:column;align-items:center;gap:2mm;break-inside:avoid"><div style="font-size:11pt;color:#555">第 ${j+1} 組　${n} 塊　${{v:'直切',h:'橫切',g:'格子切'}[cc]}</div>
    <div style="position:relative;width:${w}mm;height:${h}mm;${rim?`outline:4mm solid ${RIM[j%RIM.length]};outline-offset:-4mm;`:''}"><img src="${src(k)}" alt="" style="width:100%;height:100%;object-fit:cover;display:block">${rim?`<div style="position:absolute;inset:0;border:4mm solid ${RIM[j%RIM.length]}"></div>`:''}${lines}</div>
    ${peek?`<img src="${src(k)}" alt="" style="width:22mm;opacity:.9;border:1px solid #ccc">`:''}</div>` });
  const pages=[]; for(let i=0;i<blocks.length;i+=2) pages.push(sheet('直線拼圖','沿虛線剪開，把幾組碎片混在一起，再各自拼回去',blocks.slice(i,i+2).join('<div style="border-top:1.5px dashed #bbb"></div>'),'justify-content:space-between'));
  document.getElementById('sheets').innerHTML=pages.join('') }
document.getElementById('pgo').onclick=makeSheets; document.getElementById('ppr').onclick=()=>{makeSheets();setTimeout(()=>print(),600)};
"""
PUZZLE_PANEL = UPF + """<label>或用現成的圖 <select id="pt">""" + "".join(f'<option value="{k}">{v}</option>' for k, v in THEMES.items()) + """</select></label>
<label>幾組（混在一起） <select id="ps"><option>1</option><option selected>2</option><option>3</option><option>4</option><option>6</option></select></label>
<label>每組幾塊 <select id="pn"><option>2</option><option>3</option><option selected>4</option><option>6</option><option>9</option><option>12</option></select></label>
<label>切法 <select id="pc"><option value="v">直切（長條）</option><option value="h">橫切（長條）</option><option value="g" selected>格子切</option><option value="mix">每組不同</option></select></label>
<label class="chk"><input type="checkbox" id="prim" checked> 每組外框不同顏色（混在一起比較好分）</label><label class="chk"><input type="checkbox" id="ppk"> 附小張完成圖</label>
<button class="go" id="pgo">重新產生</button><button id="ppr">列印</button>
<p class="note">只用直線切，剪刀就能剪。混 2–3 組時，外框顏色是最簡單的線索；拿掉外框就變難。學員之間可以比快；帶自閉症孩子時不要計時，平板玩的「計時」預設是關的。</p>"""

page("pairs", "配對牌卡生成器", "🃏", "上傳自己的圖，每張圖做成 2 張或 3 張一組的配對牌卡；平板上可以直接玩翻牌。", PAIRS_JS, PAIRS_PANEL)
page("puzzle", "直線拼圖生成器", "✂️", "上傳圖片，切成直條、橫條或格子拼圖；印出來剪開，可以混 2–3 組再各自拼回。", PUZZLE_JS, PUZZLE_PANEL)
