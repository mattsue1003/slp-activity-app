# 靈感資料庫：python3 make_inspire.py → inspire.html
# 資料在 data/inspire.json（每一筆：group, type, title, source, url, note）；連結都要先實際打開確認過才放進來。
import json, pathlib, html
ROOT = pathlib.Path(__file__).parent
items = json.loads((ROOT / "data" / "inspire.json").read_text(encoding="utf-8"))
GROUPS = ["配對", "分類", "排序", "精細動作", "生活自理", "結構化教學與視覺提示"]
TYPES = ["影片", "Shorts", "圖文"]
esc = html.escape

def gkey(g):
    for x in GROUPS:
        if g.startswith(x[:2]):
            return x
    return g

for it in items:
    it["group"] = gkey(it["group"])
cards = []
for it in items:
    cards.append(f'''<a class="it" href="{esc(it["url"])}" target="_blank" rel="noopener" data-g="{esc(it["group"])}" data-t="{esc(it["type"])}">
  <span class="tag t-{TYPES.index(it["type"]) if it["type"] in TYPES else 2}">{esc(it["type"])}</span><b>{esc(it["title"])}</b>
  <small class="src">{esc(it.get("source", ""))}</small><p>{esc(it["note"])}</p></a>''')

doc = f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>靈感資料庫｜特殊需求孩子的教案點子</title>
<meta name="description" content="依配對、分類、排序、精細動作、生活自理、結構化教學整理的影片、Shorts 和圖文資源，給設計教案時找靈感。">
<style>
*{{box-sizing:border-box;margin:0}}
body{{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:#F6F2E8;color:#2B2A28;line-height:1.55}}
header{{padding:22px 24px 10px;max-width:1200px;margin:auto}}
h1{{font-size:clamp(26px,4vw,38px)}} header p{{color:#6B665C;margin-top:6px;font-size:15px}}
.bar{{position:sticky;top:0;z-index:2;background:#F6F2E8ee;backdrop-filter:blur(4px);padding:10px 24px;border-bottom:1px solid #E4DCCB}}
.bar .in{{max-width:1200px;margin:auto;display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
.bar button{{font:inherit;font-weight:700;font-size:15px;border:2px solid #2B2A28;background:#fff;border-radius:999px;padding:5px 14px;cursor:pointer}}
.bar button.on{{background:#2B2A28;color:#fff}} .bar .sp{{width:14px}}
.bar input{{font:inherit;font-size:15px;border:2px solid #B9B09C;border-radius:999px;padding:5px 14px;min-width:12em}}
main{{max-width:1200px;margin:auto;padding:18px 24px 40px}}
section{{margin-bottom:26px}} section h2{{font-size:21px;margin-bottom:10px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.it{{display:flex;flex-direction:column;gap:4px;background:#fff;border:1px solid #E4DCCB;border-radius:14px;padding:14px 16px;color:inherit;text-decoration:none;transition:transform .15s,box-shadow .15s}}
.it:hover,.it:focus-visible{{transform:translateY(-2px);box-shadow:0 6px 18px #0001;outline:none;border-color:#2B2A28}}
.it b{{font-size:16px}} .it .src{{color:#6B665C;font-size:13px}} .it p{{font-size:14.5px;margin-top:2px}}
.tag{{align-self:flex-start;font-size:12px;font-weight:700;border-radius:999px;padding:1px 9px;color:#fff}}
.t-0{{background:#D7306E}}.t-1{{background:#1773EA}}.t-2{{background:#3F8A5B}}
.tip{{background:#FFF7E0;border:1px solid #F2D27A;border-radius:12px;padding:12px 16px;font-size:15px;margin-bottom:18px}}
footer{{text-align:center;color:#6B665C;font-size:13px;padding:20px}} footer a{{color:inherit}}
.empty{{color:#6B665C;padding:20px 0}}
</style></head><body>
<header><h1>靈感資料庫</h1><p>給特殊需求孩子設計教案時，先看看別人怎麼做。每個連結都在 2026 年 12 月實際打開確認過；影片內容由各頻道提供，使用前請自己看過一次。</p></header>
<div class="bar"><div class="in" id="bar">
<button class="on" data-g="">全部</button>{"".join(f'<button data-g="{g}">{g}</button>' for g in GROUPS)}
<span class="sp"></span>{"".join(f'<button data-t="{t}">{t}</button>' for t in TYPES)}
<input type="search" id="q" placeholder="搜尋，例如：洗手、剪刀" aria-label="搜尋">
</div></div>
<main>
<div class="tip"><b>怎麼用</b>　看到喜歡的點子，用 Chrome 打開，請 AI 幫你做活動分析和分級（簡報裡有指令），再改成適合你那位孩子的版本。<b>不要照抄</b>：很多影片是給一般孩子的，要拿掉比快、計分、太吵的部分。</div>
{"".join(f'<section data-sec="{g}"><h2>{g}</h2><div class="grid">' + "".join(c for c, it in zip(cards, items) if it["group"] == g) + '</div></section>' for g in GROUPS if any(it["group"] == g for it in items))}
<p class="empty" id="empty" hidden>沒有符合的項目。</p>
</main>
<footer>{len(items)} 筆　｜　<a href="https://mattsue1003.github.io/slp-activity-app/">回到簡報</a></footer>
<script>
let g='',t='';const q=document.getElementById('q');
function apply(){{const s=q.value.trim().toLowerCase();let n=0;
 document.querySelectorAll('.it').forEach(a=>{{const ok=(!g||a.dataset.g===g)&&(!t||a.dataset.t===t)&&(!s||a.textContent.toLowerCase().includes(s));a.hidden=!ok;if(ok)n++}});
 document.querySelectorAll('section').forEach(sec=>sec.hidden=![...sec.querySelectorAll('.it')].some(a=>!a.hidden));
 document.getElementById('empty').hidden=n>0}}
document.getElementById('bar').addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;
 if('g' in b.dataset){{g=b.dataset.g;document.querySelectorAll('[data-g]').forEach(x=>x.tagName==='BUTTON'&&x.classList.toggle('on',x===b))}}
 else{{t=t===b.dataset.t?'':b.dataset.t;document.querySelectorAll('button[data-t]').forEach(x=>x.classList.toggle('on',x.dataset.t===t))}} apply()}});
q.oninput=apply;
</script></body></html>
'''
(ROOT / "inspire.html").write_text(doc, encoding="utf-8")
print("inspire.html", len(items), "items")
