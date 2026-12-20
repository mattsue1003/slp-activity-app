# 靈感資料庫：python3 make_inspire.py → inspire.html
# 資料在 data/inspire.json（每一筆：group, type, title, source, url, note）；連結都要先實際打開確認過才放進來。
# 版面：上方是可點選的「圖卡」篩選（類別、形式），每筆範例都是附縮圖的卡片。
import json, pathlib, html, re
ROOT = pathlib.Path(__file__).parent
items = json.loads((ROOT / "data" / "inspire.json").read_text(encoding="utf-8"))

# 類別圖卡：名稱、圖示、一句說明、主色
GROUPS = [
    ("配對", "🧦", "一樣的放一起", "#D7306E"),
    ("分類", "🧺", "依顏色、用途分堆", "#1773EA"),
    ("排序", "🔢", "先後順序、大小", "#FBA705"),
    ("精細動作", "✂️", "夾、捏、剪、串", "#06C755"),
    ("生活自理", "🪥", "洗手、穿衣、刷牙", "#47B2E4"),
    ("結構化教學與視覺提示", "🗓️", "作息表、工作系統", "#8B5CF6"),
]
TYPES = [("影片", "▶", "看完整示範"), ("Shorts", "⚡", "一分鐘短片"), ("圖文", "📄", "圖片＋步驟")]
GNAMES = [g[0] for g in GROUPS]
TNAMES = [t[0] for t in TYPES]
esc = html.escape


def gkey(g):
    for x in GNAMES:
        if g.startswith(x[:2]):
            return x
    return g


def yt_id(u):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", u)
    return m[1] if m else ""


seen = set()
clean = []
for it in items:
    it["group"] = gkey(it["group"])
    key = yt_id(it["url"]) or it["url"].rstrip("/")
    if key in seen or it["group"] not in GNAMES or it["type"] not in TNAMES:
        continue
    seen.add(key)
    clean.append(it)
items = clean

GI = {g[0]: g for g in GROUPS}
cards = []
for it in items:
    g = GI[it["group"]]
    vid = yt_id(it["url"])
    ti = TNAMES.index(it["type"])
    if vid:
        thumb = f'<img loading="lazy" src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt=""><span class="play">▶</span>'
    else:
        thumb = f'<span class="ph" style="--c:{g[3]}">{g[1]}<i>{esc(it.get("source", ""))}</i></span>'
    cards.append(f'''<a class="it" href="{esc(it["url"])}" target="_blank" rel="noopener" data-g="{esc(it["group"])}" data-t="{esc(it["type"])}" style="--c:{g[3]}">
  <span class="th{' sh' if it['type'] == 'Shorts' else ''}">{thumb}<span class="tag t-{ti}">{TYPES[ti][1]} {esc(it["type"])}</span></span>
  <span class="bd"><span class="gl">{g[1]} {esc(it["group"])}</span><b>{esc(it["title"])}</b><small class="src">{esc(it.get("source", ""))}</small><p>💡 {esc(it["note"])}</p></span></a>''')

gcount = {g: sum(1 for it in items if it["group"] == g) for g in GNAMES}
tcount = {t: sum(1 for it in items if it["type"] == t) for t in TNAMES}

gcards = f'<button class="gc on" data-g="" style="--c:#1B1A18"><span class="ic">🌈</span><b>全部</b><small>每一類都看</small><em>{len(items)}</em></button>' + "".join(
    f'<button class="gc" data-g="{n}" style="--c:{c}"><span class="ic">{ic}</span><b>{n.replace("與", "<br>與") if len(n) > 6 else n}</b><small>{d}</small><em>{gcount[n]}</em></button>'
    for n, ic, d, c in GROUPS)
tcards = "".join(f'<button class="tc" data-t="{n}"><span class="ic">{ic}</span><span class="tx"><b>{n}</b><small>{d}</small></span><em>{tcount[n]}</em></button>' for n, ic, d in TYPES)

doc = f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>靈感資料庫｜特殊需求孩子的教案點子</title>
<meta name="description" content="依配對、分類、排序、精細動作、生活自理、結構化教學整理的影片、Shorts 和圖文資源，給設計教案時找靈感。">
<style>
*{{box-sizing:border-box;margin:0}}
[hidden]{{display:none!important}}
body{{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:#F6F2E8;color:#1B1A18;line-height:1.55}}
header{{padding:24px 24px 8px;max-width:1240px;margin:auto}}
h1{{font-size:clamp(26px,4vw,40px);font-weight:900}} header p{{color:#66625B;margin-top:6px;font-size:15px;max-width:60em}}
.pick{{max-width:1240px;margin:auto;padding:10px 24px 4px}}
.pick h2{{font-size:15px;color:#66625B;font-weight:700;margin:10px 0 8px}}
.groups{{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}}
.types{{display:grid;grid-template-columns:repeat(3,minmax(0,220px));gap:10px}}
.gc,.tc{{position:relative;font:inherit;text-align:left;cursor:pointer;background:#fff;border:2px solid #E4DCCB;border-radius:16px;padding:12px 12px 10px;display:flex;flex-direction:column;gap:2px;color:#1B1A18;transition:transform .12s,border-color .12s,background .12s}}
.gc:hover,.tc:hover{{transform:translateY(-2px);border-color:var(--c,#1B1A18)}}
.gc:focus-visible,.tc:focus-visible{{outline:3px solid #FBA705;outline-offset:2px}}
.gc .ic{{font-size:38px;line-height:1.1}} .tc{{flex-direction:row;align-items:center;gap:10px;padding:10px 14px}} .tc .ic{{font-size:26px}}
.gc b,.tc b{{font-size:17px;line-height:1.25}} .gc small,.tc small{{color:#66625B;font-size:12.5px}}
.tc small{{display:block}} .tc em{{position:static;margin-left:auto}} .tc .tx{{display:flex;flex-direction:column}}
.gc em,.tc em{{position:absolute;top:8px;right:10px;font-style:normal;font-weight:800;font-size:13px;background:#F3F0E8;border-radius:999px;padding:0 8px}}
.gc.on{{background:var(--c);border-color:var(--c);color:#fff}} .gc.on small{{color:#fffd}} .gc.on em{{background:#fff3;color:#fff}}
.tc.on{{background:#1B1A18;border-color:#1B1A18;color:#fff}} .tc.on small{{color:#fffc}} .tc.on em{{background:#fff3}}
.tc{{--c:#1B1A18}}
.bar{{position:sticky;top:0;z-index:2;background:#F6F2E8f2;backdrop-filter:blur(4px);border-bottom:1px solid #E4DCCB;margin-top:12px}}
.bar .in{{max-width:1240px;margin:auto;padding:10px 24px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.bar input{{font:inherit;font-size:16px;border:2px solid #B9B09C;border-radius:999px;padding:7px 16px;flex:1;min-width:12em;max-width:420px;background:#fff}}
#now{{font-weight:700}} #reset{{font:inherit;font-size:14px;border:none;background:none;text-decoration:underline;cursor:pointer;color:#66625B}}
.chips{{display:flex;gap:6px;flex-wrap:wrap}} .chips button{{font:inherit;font-size:13.5px;border:1px solid #D8CFBB;background:#fff;border-radius:999px;padding:3px 11px;cursor:pointer}}
.chips button:hover{{border-color:#1B1A18}}
main{{max-width:1240px;margin:auto;padding:16px 24px 40px}}
.tip{{background:#FFF7E0;border:1px solid #F2D27A;border-radius:12px;padding:12px 16px;font-size:15px;margin-bottom:18px}}
section{{margin-bottom:28px}} section h2{{font-size:22px;margin-bottom:10px;display:flex;align-items:center;gap:8px}}
section h2 span{{font-size:28px}} section h2 small{{font-size:14px;color:#66625B;font-weight:500}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}}
.it{{display:flex;flex-direction:column;background:#fff;border:1px solid #E4DCCB;border-radius:16px;overflow:hidden;color:inherit;text-decoration:none;transition:transform .15s,box-shadow .15s}}
.it:hover,.it:focus-visible{{transform:translateY(-3px);box-shadow:0 8px 22px #0002;outline:none;border-color:var(--c)}}
.th{{position:relative;aspect-ratio:16/9;background:#EDE7DA;overflow:hidden;display:block}}
.th img{{width:100%;height:100%;object-fit:cover;display:block}}
.th.sh img{{object-fit:contain;background:#111}}
.play{{position:absolute;inset:0;margin:auto;width:46px;height:46px;border-radius:50%;background:#000a;color:#fff;display:grid;place-items:center;font-size:18px;padding-left:3px;opacity:.85;transition:transform .15s}}
.it:hover .play{{transform:scale(1.12);background:var(--c)}}
.ph{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font-size:52px;background:color-mix(in srgb,var(--c) 16%,#fff)}}
.ph i{{font-size:13px;font-style:normal;color:#66625B;max-width:90%;text-align:center}}
.tag{{position:absolute;left:8px;top:8px;font-size:12px;font-weight:700;border-radius:999px;padding:2px 9px;color:#fff}}
.t-0{{background:#D7306E}}.t-1{{background:#1773EA}}.t-2{{background:#3F8A5B}}
.bd{{display:flex;flex-direction:column;gap:3px;padding:10px 14px 14px}}
.gl{{font-size:12.5px;font-weight:700;color:var(--c)}}
.it b{{font-size:15.5px;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.it .src{{color:#66625B;font-size:12.5px}} .it p{{font-size:14.5px;margin-top:4px;background:#F6F2E8;border-radius:8px;padding:6px 9px}}
footer{{text-align:center;color:#66625B;font-size:13px;padding:20px}} footer a{{color:inherit}}
.empty{{color:#66625B;padding:30px 0;text-align:center;font-size:17px}}
@media (max-width:980px){{.groups{{grid-template-columns:repeat(4,1fr)}}}}
@media (max-width:600px){{.groups{{grid-template-columns:repeat(2,1fr)}}.types{{grid-template-columns:1fr 1fr 1fr}}.tc{{flex-direction:column;align-items:flex-start}}.tc small{{display:none}}header,.pick,.bar .in,main{{padding-left:14px;padding-right:14px}}}}
</style></head><body>
<header><h1>靈感資料庫</h1><p>給特殊需求孩子設計教案時，先看看別人怎麼做。點下面的圖卡挑類別和形式；每個連結都在 2026 年 12 月實際打開確認過，影片內容由各頻道提供，使用前請自己看過一次。</p></header>
<div class="pick">
<h2>① 想練什麼？（點一下選類別）</h2>
<div class="groups" id="groups">{gcards}</div>
<h2>② 想看哪種？（可不選）</h2>
<div class="types" id="types">{tcards}</div>
</div>
<div class="bar"><div class="in">
<span id="now"></span>
<input type="search" id="q" placeholder="搜尋，例如：洗手、剪刀、作息表" aria-label="搜尋">
<div class="chips" id="chips">{"".join(f'<button>{w}</button>' for w in ["洗手", "刷牙", "穿衣", "剪刀", "夾子", "顏色", "形狀", "作息表", "社會故事", "工作系統"])}</div>
<button id="reset" hidden>清除篩選</button>
</div></div>
<main>
<div class="tip"><b>怎麼用</b>　看到喜歡的點子，用 Chrome 打開，請 AI 幫你做活動分析和分級（簡報裡有指令），再改成適合你那位孩子的版本。<b>不要照抄</b>：很多影片是給一般孩子的，要拿掉比快、計分、太吵的部分。</div>
{"".join(f'<section data-sec="{n}"><h2><span>{ic}</span>{n} <small>{d}</small></h2><div class="grid">' + "".join(c for c, it in zip(cards, items) if it["group"] == n) + '</div></section>' for n, ic, d, _ in GROUPS if gcount[n])}
<p class="empty" id="empty" hidden>沒有符合的項目，換一張圖卡或清除篩選試試看。</p>
</main>
<footer>{len(items)} 筆　｜　<a href="https://mattsue1003.github.io/slp-activity-app/">回到簡報</a></footer>
<script>
let g='',t='';const q=document.getElementById('q'),now=document.getElementById('now'),reset=document.getElementById('reset');
function apply(){{const s=q.value.trim().toLowerCase();let n=0;
 document.querySelectorAll('.it').forEach(a=>{{const ok=(!g||a.dataset.g===g)&&(!t||a.dataset.t===t)&&(!s||a.textContent.toLowerCase().includes(s));a.hidden=!ok;if(ok)n++}});
 document.querySelectorAll('section').forEach(sec=>sec.hidden=![...sec.querySelectorAll('.it')].some(a=>!a.hidden));
 document.getElementById('empty').hidden=n>0;
 now.textContent=[g||'全部類別',t,s&&'「'+s+'」'].filter(Boolean).join(' · ')+'：'+n+' 筆';
 reset.hidden=!(g||t||s)}}
document.getElementById('groups').addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;
 g=b.dataset.g;document.querySelectorAll('.gc').forEach(x=>x.classList.toggle('on',x===b));apply();
 document.querySelector('.bar').scrollIntoView({{behavior:'smooth'}})}});
document.getElementById('types').addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;
 t=t===b.dataset.t?'':b.dataset.t;document.querySelectorAll('.tc').forEach(x=>x.classList.toggle('on',x.dataset.t===t));apply()}});
document.getElementById('chips').addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;q.value=q.value===b.textContent?'':b.textContent;apply()}});
reset.onclick=()=>{{g='';t='';q.value='';document.querySelectorAll('.gc').forEach((x,i)=>x.classList.toggle('on',i===0));document.querySelectorAll('.tc').forEach(x=>x.classList.remove('on'));apply()}};
q.oninput=apply;apply();
</script></body></html>
'''
(ROOT / "inspire.html").write_text(doc, encoding="utf-8")
print("inspire.html", len(items), "items", gcount, tcount)
