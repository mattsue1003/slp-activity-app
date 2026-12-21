# 12/21（一）09:00–11:00 聽語系研究生「活動分析、活動分級，再用 AI 把手作教案變成 App」
# 講師：蔡欣潔 護理師（協助授課）；教材設計：鍾孟修 職能治療師
# 引擎沿用 ../ai-activity-homecare/deck.html，外觀是紙白底、墨綠字、粉圓字
# python3 make_deck.py → deck.html；zsh build.sh → index.html
import re, html, pathlib
ROOT = pathlib.Path(__file__).parent
SRC = (ROOT.parent / "ai-activity-homecare" / "deck.html").read_text()
GH = "https://mattsue1003.github.io/"
VIDS = GH + "therapy-session-videos/"
esc = html.escape

first = SRC.index('<!-- 1 封面 -->')
head = SRC[:first]
tail = SRC[SRC.rindex('</section>') + len('</section>'):]
tail = tail.replace("aiact-", "slpapp-")
# 嵌入頁保險：切到那一頁就強制載入 iframe（延遲載入有時不會觸發，上課時會看到空白）
tail = tail.rstrip() + """
<script>
(function(){
  function wake(){ var m=location.hash.match(/^#s(\\d+)$/), all=document.querySelectorAll('section.slide'); var s=all[(m?+m[1]:1)-1]; if(!s) return;
    s.querySelectorAll('iframe').forEach(function(f){ if(f.dataset.woke) return; f.dataset.woke=1; f.loading='eager'; var u=f.getAttribute('src'); f.setAttribute('src',u); }); }
  addEventListener('hashchange',function(){setTimeout(wake,60)}); addEventListener('load',function(){setTimeout(wake,300)});
  document.addEventListener('click',function(){setTimeout(wake,120)}); document.addEventListener('keyup',function(){setTimeout(wake,120)});
})();
/* 點一下放大：文字方塊、表格、圖片在原地放大到整頁，再點一下或按 Esc 縮回 */
(function(){
  var SEL='.box,.note,.prompt,table,.gal>*,.vs>*,.five>*,.dev>*,.stair>*,.kp,figure,img,ol.ol>li,.learn>*,.cover-main .meta>div,.end-zoom', cur=null, undo=[];
  function ok(el){ return el && !el.closest('a,button,input,textarea,select,label,iframe,.embed aside .qrbtn,nav,header') && !el.matches('img.q'); }
  function close(){ if(!cur) return; cur.classList.remove('zoomed'); cur.style.transform=''; undo.forEach(function(u){u[0].style.overflow=u[1]; u[0].style.zIndex=u[2];}); undo=[]; cur=null; }
  function open(el){
    var sl=el.closest('section.slide'); if(!sl) return;
    el.classList.add('zoomed'); var R=sl.getBoundingClientRect(), E=el.getBoundingClientRect();
    var x0=Math.max(R.left,0), y0=Math.max(R.top,0), x1=Math.min(R.right,innerWidth), y1=Math.min(R.bottom,innerHeight);
    var k=Math.min((x1-x0)*0.94/E.width,(y1-y0)*0.92/E.height,3.4); if(k<1.08){ el.classList.remove('zoomed'); return; }
    var st=document.querySelector('.stage')||sl, S=st.offsetWidth? st.getBoundingClientRect().width/st.offsetWidth : 1;
    var tx=((x0+x1)/2-(E.left+E.width/2))/S, ty=((y0+y1)/2-(E.top+E.height/2))/S;
    for(var a=el.parentElement;a&&a!==sl.parentElement;a=a.parentElement){ undo.push([a,a.style.overflow,a.style.zIndex]); a.style.overflow='visible'; if(a!==sl) a.style.zIndex='50'; }
    cur=el; el.classList.add('zoomed'); el.style.transform='translate('+tx+'px,'+ty+'px) scale('+k+')';
  }
  document.addEventListener('click',function(e){
    if(cur){ e.preventDefault(); e.stopPropagation(); close(); return; }
    if(!ok(e.target)) return; var el=e.target.closest('.ic>div')||e.target.closest(SEL); if(!el||!ok(el)) return; if(el.matches('li')){ if(el.closest('[data-stepper]')) return; el=el.closest('.box,.note,.kp')||el; }
    if(String(getSelection())) return; open(el);
  },true);
  addEventListener('keydown',function(e){ if(cur){ close(); if(e.key==='Escape'){e.stopPropagation();} } },true);
  addEventListener('hashchange',close); addEventListener('resize',close);
})();
/* 文字自動放大：每頁量剩餘空間，把字放到剛好不超出版面為止（先整頁一起放，再讓還有空位的方塊多放一點） */
(function(){
  var BLK='.box,.note,.prompt,.kp,.ic>div,table,.lv3>*,.vs>*,.five>*,.dev>*,.stair>*,.can>*', MAXG=1.7, MAXX=1.3, base=new WeakMap(), done=new WeakMap(), t=0;
  function texts(sl){ var out=[], seen=new Set(), h2=sl.querySelector('h2'), w=document.createTreeWalker(sl,NodeFilter.SHOW_TEXT), n;
    while(n=w.nextNode()){ if(!n.nodeValue.trim()) continue; var e=n.parentElement; if(seen.has(e)) continue; seen.add(e);
      if(!e.offsetParent||e.closest('h2,nav,button,svg,script,style,[data-nofit]')) continue;
      if(h2&&(e.compareDocumentPosition(h2)&Node.DOCUMENT_POSITION_FOLLOWING)) continue;
      if(!base.has(e)) base.set(e,parseFloat(getComputedStyle(e).fontSize)); out.push(e); }
    return out; }
  function reset(sl){ sl.querySelectorAll('[data-af]').forEach(function(e){ e.style.removeProperty('font-size'); e.removeAttribute('data-af'); }); }
  function fitSlide(sl){
    reset(sl); var T=texts(sl); if(!T.length) return 1;
    var G=T.map(function(){return 1});
    [].forEach.call(sl.querySelectorAll(BLK),function(b){ var o=getComputedStyle(b).overflowY; if(o==='auto'||o==='scroll'||b.scrollHeight-b.clientHeight<=2) return;
      var idx=[]; T.forEach(function(e,i){ if(b.contains(e)) idx.push(i); }); var k=1;
      while(k>0.72&&b.scrollHeight-b.clientHeight>2){ k-=0.03; idx.forEach(function(i){ G[i]=k; T[i].style.setProperty('font-size',(base.get(T[i])*k).toFixed(2)+'px','important'); T[i].setAttribute('data-af',''); }); } });
    var watch=[sl], seen=new Set([sl]);
    T.forEach(function(e){ for(var a=e;a&&a!==sl;a=a.parentElement){ if(seen.has(a)) break; seen.add(a); watch.push(a); } });
    watch=watch.filter(function(a){return a.clientHeight>0}).map(function(a){ return [a, Math.max(0,a.scrollHeight-a.clientHeight)+1, Math.max(0,a.scrollWidth-a.clientWidth)+1]; });
    var media=[].map.call(sl.querySelectorAll('img,iframe,figure,video'),function(m){ return [m,m.offsetHeight,m.offsetWidth]; }).filter(function(m){return m[1]>0});
    function bad(){ for(var i=0;i<watch.length;i++){ var w=watch[i]; if(w[0].scrollHeight-w[0].clientHeight>w[1]||w[0].scrollWidth-w[0].clientWidth>w[2]) return true; }
      for(i=0;i<media.length;i++){ var m=media[i]; if(m[0].offsetHeight<m[1]*0.93||m[0].offsetWidth<m[2]*0.93) return true; } return false; }
    function apply(){ T.forEach(function(e,i){ e.style.setProperty('font-size',(base.get(e)*G[i]).toFixed(2)+'px','important'); e.setAttribute('data-af',''); }); }
    function search(idx,from,cap){ var lo=1, hi=cap, keep=idx.map(function(i){return G[i]});
      function set(k){ idx.forEach(function(i,j){ G[i]=keep[j]*k; }); apply(); }
      set(hi); if(!bad()) return hi; for(var n=0;n<6;n++){ var mid=(lo+hi)/2; set(mid); if(bad()) hi=mid; else lo=mid; } set(lo); return lo; }
    var all=T.map(function(_,i){return i}), g=search(all,1,MAXG);
    var groups=new Map(); T.forEach(function(e,i){ var b=e.closest(BLK); if(!b||!sl.contains(b)) return; var key=b.parentElement; if(!groups.has(key)) groups.set(key,[]); groups.get(key).push(i); });
    groups.forEach(function(idx){ search(idx,1,Math.min(MAXX,MAXG*1.12/g)); });
    return g; }
  function run(force){ if(document.body.classList.contains('scroll')){ document.querySelectorAll('section.slide').forEach(reset); return; }
    var sl=document.querySelector('section.slide.on'); if(!sl) return; var st=sl.querySelector('[data-stepper] li.on, [data-stepper] .on'), key=innerWidth+'x'+innerHeight+'|'+(st?[].indexOf.call(st.parentElement.children,st):'');
    if(!force&&done.get(sl)===key) return; done.set(sl,key); fitSlide(sl); }
  function later(ms,force){ clearTimeout(t); t=setTimeout(function(){run(force)},ms||80); }
  if(document.fonts&&document.fonts.addEventListener) document.fonts.addEventListener('loadingdone',function(){later(60,true)});
  document.addEventListener('load',function(e){ if(e.target&&e.target.tagName==='IMG'&&e.target.closest('section.slide.on')) later(80,true); },true);
  window.__autofit=fitSlide;
  function clip(){ var sl=document.querySelector('section.slide.on'); if(!sl) return; [].forEach.call(sl.querySelectorAll('.embed aside .prompt'),function(p){ if(!p.classList.contains('zoomed')) p.classList.toggle('clip',p.scrollHeight-p.clientHeight>8); }); }
  addEventListener('hashchange',function(){setTimeout(clip,500)}); addEventListener('load',function(){setTimeout(clip,900)}); addEventListener('resize',function(){setTimeout(clip,400)});
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(function(){ later(200); });
  addEventListener('hashchange',function(){later(40)}); addEventListener('resize',function(){later(200)});
  document.addEventListener('click',function(){later(140)}); document.addEventListener('keyup',function(){later(140)});
})();
</script>
"""

head = head.replace("<title>讓 AI 想點子做出好玩活動｜長照居家陪伴</title>", "<title>活動分析・活動分級・手作教案變 App｜聽語系研究生</title>\n<meta name=\"claude:search\" content=\"兩小時實作課的網頁簡報，共 76 頁：活動分析、活動分級，再用 AI 把手作教案變成教學 App。用方向鍵逐頁翻，內含可複製的指令、勾選清單和一個三關分級的示範小遊戲。白底粗黑字、彩色小方塊的簡報風格。\">")
head = head.replace('<b>AI × 陪伴</b><span>不知道帶個案玩什麼？讓 AI 想點子做出好玩活動</span>', '<b>手作教案 × AI</b><span>活動分析・活動分級・把手作教案變成 App</span>')
assert "手作教案 × AI" in head

THEME = r"""
<style>
/* 圖卡式說明：Gemini 生成的插圖＋一句重點 */
.ic{display:grid;grid-template-columns:repeat(var(--n,4),minmax(0,1fr));gap:14px;flex:1;min-height:0}
.ic.r2{grid-template-rows:repeat(2,minmax(0,1fr));gap:12px}
.ic>div{display:flex;flex-direction:column;min-height:0;background:var(--paper);border:1.5px solid var(--line);border-top:6px solid var(--c);border-radius:14px;overflow:hidden;cursor:zoom-in;transition:transform .22s ease,box-shadow .22s ease}
.ic img{flex:1 1 0;min-height:0;width:100%;object-fit:cover;display:block}
.ic .tx{padding:10px 14px 12px;display:flex;flex-direction:column;gap:3px}
.ic h3{font-size:23px;color:var(--c);line-height:1.25;display:flex;align-items:center}
.ic p{font-size:17px;line-height:1.45}.ic p b{color:var(--ink)}
.ic .n{display:inline-grid;place-items:center;flex:none;width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;font-size:17px;font-style:normal;margin-right:8px}
.ic.r2 .tx{flex-direction:row;align-items:center;gap:12px;padding:8px 14px}.ic.r2 h3{font-size:21px;white-space:nowrap}.ic.r2 p{font-size:16.5px;color:var(--muted)}
.ic.tall img{object-position:50% 70%}
.kp{flex:1;display:flex;flex-direction:column;justify-content:center;gap:6px;border-left:6px solid var(--c)}.kp h3{font-size:26px;color:var(--c)}.kp p{font-size:19px;line-height:1.5}
.lv3.big p{font-size:21px}.lv3.big h3{font-size:30px}.lv3.big .say{font-size:18px}
.labr{display:flex;flex-direction:column;gap:14px;min-width:0;min-height:0;justify-content:space-between}.labr>*{flex:1 1 auto}.labr .prompt{font-size:19px;line-height:1.7}.labr .note{font-size:18.5px;align-items:center}.labr .ol{font-size:22px!important;justify-content:space-evenly}.labr .kp p{font-size:20px}
section[data-title='App 指令六要素'] .prompt{font-size:21.5px!important;line-height:1.85!important;justify-content:flex-start!important}
.labshot{margin:0;min-height:0;border-radius:14px;overflow:hidden;background:#0b0b0d;display:flex;align-items:center;justify-content:center;border:1.5px solid var(--line)}
.labshot img{max-width:100%;max-height:100%;object-fit:contain;display:block}
/* 點一下放大 */
.slide li.zoomed,.slide .learn>.zoomed,.slide .meta>.zoomed{background:var(--paper);padding:10px 16px}
.slide :is(.box,.note,.prompt,table,.gal>*,.vs>*,.five>*,.dev>*,.stair>*,.kp,figure,img:not(.q),ol.ol>li,.learn>*){cursor:zoom-in;transition:transform .22s ease,box-shadow .22s ease}
.slide a :is(.box,.note,img),.slide a img,.slide label *{cursor:pointer}
.slide .zoomed{position:relative;z-index:900!important;cursor:zoom-out!important;box-shadow:0 0 0 300vmax rgba(27,26,24,.62),0 18px 50px rgba(0,0,0,.35)!important;border-radius:14px}
.slide img.zoomed{background:#fff}
@media (prefers-reduced-motion:reduce){.slide :is(.box,.note,.prompt,table,img){transition:none}}
/* ── 本堂課新增的版型（外觀沿用玩轉世代簡報：白底、粗黑字、彩色小方塊） ── */
.cover h1 em{font-style:normal;color:var(--mag)}
.embed{grid-template-columns:minmax(0,1fr) 300px;max-height:none}
.embed iframe{min-height:0}
.embed{grid-template-rows:minmax(0,1fr);min-height:0}
.embed aside{justify-content:space-between;min-height:0;overflow:hidden}
.embed aside .prompt{flex:1 1 0;min-height:0;max-height:none;overflow:auto}
.embed aside .prompt.zoomed{flex:none;overflow:visible;width:min(640px,50vw);height:max-content;align-self:flex-end}
.embed aside .prompt.clip:not(.zoomed)::after{content:'點一下看完整指令';position:sticky;bottom:-14px;display:block;margin:8px -16px -14px;padding:7px 0;text-align:center;font:800 13px var(--f-display);letter-spacing:.08em;color:var(--ink);background:linear-gradient(transparent,var(--code) 35%)}
.qrbtn{display:grid;grid-template-columns:84px minmax(0,1fr);gap:12px;align-items:center;background:var(--paper);border:1.5px solid var(--ink);border-radius:10px;padding:10px;text-decoration:none;color:var(--ink);font-weight:900;font-size:16px;line-height:1.4}
.qrbtn:hover{background:var(--soft)}
.qrbtn img{width:84px;height:84px;display:block;background:#fff;border-radius:4px}
.qrbtn small{display:block;font-weight:400;font-size:13px;color:var(--muted)}
.route{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;flex:1;min-height:0}
.route.r3{grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.route .box{display:flex;flex-direction:column;justify-content:space-between;gap:10px;padding:24px 26px;border-top:6px solid var(--c)}
.route h3{font-size:30px;color:var(--c)}.route .sub{font-size:16px;color:var(--muted)}
.route ul{margin:0;padding-left:1.2em;display:flex;flex-direction:column;gap:8px;font-size:19px;line-height:1.5}
.route .fit{font-size:17px;background:color-mix(in srgb,var(--c) 10%,var(--paper));border-radius:10px;padding:10px 14px}
.route.r3 .box{padding:20px 20px}.route.r3 h3{font-size:25px}.route.r3 ul{font-size:17px}.route.r3 .fit{font-size:15.5px}.route.r3 .sub{font-size:14.5px}
.six{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;flex:1;min-height:0}
.six .box{display:flex;flex-direction:column;justify-content:space-evenly;gap:6px;padding:16px 20px;border-left:6px solid var(--c)}
.six h3{font-size:24px;color:var(--c)}.six p{font-size:17px;line-height:1.5}.six .eg{font-size:15.5px;color:var(--muted)}
.lv3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;flex:1;min-height:0}
.lv3 .box{display:flex;flex-direction:column;justify-content:space-between;gap:8px;padding:20px 22px;border-top:6px solid var(--c)}
.lv3 h3{font-size:27px;color:var(--c)}.lv3 p{font-size:17.5px;line-height:1.55}.lv3 p b{color:var(--ink)}
.lv3 .say{font-size:16px;font-weight:700;background:color-mix(in srgb,var(--c) 12%,var(--paper));border-radius:8px;padding:9px 12px}
.gal{display:grid;grid-template-columns:repeat(var(--n,3),minmax(0,1fr));gap:14px;flex:1;min-height:0;grid-auto-rows:minmax(0,1fr)}
.gal figure{margin:0;display:flex;flex-direction:column;gap:6px;min-height:0;border:1.5px solid var(--line);border-radius:12px;padding:8px 8px 10px;background:var(--paper)}
.gal figure img{width:100%;flex:1;min-height:0;object-fit:contain;border-radius:7px;background:transparent}
.coverqr{position:absolute;right:64px;top:50%;transform:translateY(-50%);width:236px;z-index:2;display:flex;flex-direction:column;align-items:center;gap:10px;padding:18px 16px 16px;border:2px solid var(--ink);border-radius:16px;background:var(--paper);box-shadow:0 8px 24px rgba(60,50,30,.12);text-decoration:none;color:var(--ink);text-align:center}
.coverqr img{width:190px;height:190px;background:#fff;display:block}
.coverqr b{font-size:21px;line-height:1.3}.coverqr small{font-size:14px;color:var(--muted)}
body.scroll .coverqr{top:24px;transform:none;width:196px;padding:12px 12px 10px;gap:6px}
body.scroll .coverqr img{width:150px;height:150px}
body.scroll .coverqr small{display:none}
@media (max-width:900px){.coverqr{display:none}.slide .pair{grid-template-columns:minmax(0,1fr)}.slide .pair .row2{grid-template-columns:minmax(0,1fr)}.slide .pair .box>img{flex:none}.slide .five{grid-template-columns:minmax(0,1fr)}}
.five small b{font-size:inherit;color:var(--ink);display:inline}
.ptop .prompt{justify-content:flex-start!important}
.check6 .check{gap:6px}.check6 .check label{padding:7px 14px;font-size:17px;line-height:1.35}.check6 .check small{font-size:14px;line-height:1.4}
.labbig .prompt .lab{font-size:19px;letter-spacing:.02em;color:var(--ink);text-transform:none}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;flex:1;min-height:0}
.pair .box{display:flex;flex-direction:column;gap:10px;padding:16px 18px;border-top:6px solid var(--c);min-height:0}
.pair .box h3{font-size:25px;color:var(--c)}
.pair .box>img{width:100%;flex:1;min-height:0;object-fit:contain;border-radius:8px}
.pair .row2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:12px;align-items:center}
.pair .row2 .ol{font-size:16px;gap:4px}
.gal figcaption{font-size:16px;line-height:1.4}.gal figcaption b{display:block;font-size:18px}
.vs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;flex:1;min-height:0}
.vs .box{display:flex;flex-direction:column;gap:10px;padding:16px 18px;border-top:6px solid var(--c);min-height:0}
.vs .box img{width:100%;flex:1;min-height:0;object-fit:contain;border-radius:8px;border:1px solid var(--line);background:#F7F5EF}
.vs h3{font-size:25px;color:var(--c)}.vs p{font-size:17.5px;line-height:1.55}
.five{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.five div{border-top:5px solid var(--c);background:var(--soft);border-radius:0 0 10px 10px;padding:10px 12px;display:flex;flex-direction:column;gap:4px}
.five b{font-size:22px;color:var(--c)}.five small{font-size:16.5px;line-height:1.5;color:var(--ink)}
.five div{padding:14px 16px;gap:8px}
.pfill>.prompt{font-size:19.5px;line-height:1.75;display:flex;flex-direction:column;justify-content:flex-start}.pfill>.prompt .lab{font-size:13px;margin-bottom:12px}
.gal .gnote{display:flex;flex-direction:column;justify-content:space-evenly;gap:10px;border:0;padding:0;background:none}.gal .gnote .note{flex:1;align-items:center}
.sheet{width:100%;border-collapse:collapse}
.sheet td{border:1px solid var(--line);padding:10px 14px;font-size:17px;line-height:1.5;vertical-align:top;background:var(--paper)}
.sheet td:first-child{width:23%;font-weight:900;background:var(--soft)}
.sheet small{color:var(--muted);font-size:14px;display:block}
.time{display:inline-block;font-family:var(--f-display);font-weight:800;background:var(--ink);color:var(--paper);border-radius:999px;padding:1px 10px;font-size:.8em;vertical-align:middle;margin-left:8px;letter-spacing:0}
.agenda strong{font-size:20px}.agenda small{font-size:14.5px}.agenda em{font-size:14px}
.adj th{font-size:15px}.adj td{font-size:17px}
.adj.sm td{font-size:15.5px;padding:8px 9px}
.adj.k8 td{padding:7px 10px!important;font-size:16.5px}
.ladder.l6{gap:6px}.ladder.l6 div{padding:6px 14px}.ladder.l6 div i{width:36px;height:36px}.ladder.l6 div{grid-template-columns:36px 1fr}
@media (min-width:901px){
  .can .box{display:flex;flex-direction:column;justify-content:space-evenly}
  .can{flex:1;min-height:0}.can h3{font-size:26px}.can p{font-size:18.5px}.can .eg{font-size:16px;margin-top:0}
  .two .box{justify-content:space-evenly}
  .formula b{font-size:21px}.formula small{font-size:15.5px}
  .prompt{font-size:17px}
  .note{font-size:17.5px}
  .mech{flex:1;min-height:0}.mech .box{justify-content:space-between}
  .mech p,.lv3 p{font-size:17.5px}
  .adj td{padding:11px 10px}
  .tbl.grow{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center}.tbl.grow table{height:100%}
}
@media (max-width:900px){.route,.route.r3,.six,.lv3{grid-template-columns:minmax(0,1fr)}.embed{grid-template-columns:minmax(0,1fr)}.embed iframe{min-height:520px}}
</style>
"""
head = head.replace('<header class="bar">', THEME + '<header class="bar">', 1)

def A(url, text):
    return f'<a class="go" href="{url}" target="_blank" rel="noopener">{text} ↗</a>'
def ex(slug, title, desc):
    return (f'<a class="ex" href="{GH}{slug}/" target="_blank" rel="noopener"><div class="ph"><img src="img/ex/{slug}.jpg" alt="{esc(title)} 畫面" loading="lazy"></div>'
            f'<div class="row"><span><b>{esc(title)}</b><small>{esc(desc)}</small></span><img class="q" src="img/qr/{slug}.svg" alt="{esc(title)} QR code"></div></a>')
def prompt(lab, text):
    return f'<div class="prompt"><div class="lab">{lab}<button class="copy">複製</button></div>{text}</div>'
def note(c, b, t):
    return f'<div class="note" style="--c:var(--{c})"><b>{b}</b><span>{t}</span></div>'
def qrbtn(url, qr, title, sub):
    return f'<a class="qrbtn" href="{url}" target="_blank" rel="noopener"><img src="img/qr/{qr}.svg" alt="{esc(title)} QR code"><span>{title} ↗<small>{sub}</small></span></a>'
def slide(title, c, eyebrow, h2, body, cls=""):
    return f'''<section class="slide{cls}" data-title="{esc(title)}">
  <div class="eyebrow" style="--c:var(--{c})"><span class="sq"></span>{eyebrow}</div>
  <h2>{h2}</h2>
{body}
</section>
'''
def stepper(c, eyebrow, title, h2, steps, right_extra):
    lis = "".join(f'<li data-img="{img}" data-cap="{esc(cap)}"><span class="n">{i+1}</span><div><b>{b}</b><p>{p}</p></div></li>' for i, (img, cap, b, p) in enumerate(steps))
    return slide(title, c, eyebrow, h2, f'''  <div class="stepper" data-stepper>
    <ol class="steps">{lis}</ol>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <figure class="shot" style="flex:1"><div class="stepbar"></div><div class="frame"><img alt=""></div><figcaption><span class="cap"></span><span class="hint">↓ 下一步</span></figcaption></figure>
      {right_extra}
    </div>
  </div>''')
def table(head_cells, rows, cls="adj", colors=None):
    colors = colors or ["blue", "amber", "mag", "green", "sky", "ink", "blue", "amber", "mag"]
    th = "".join(f"<th>{h}</th>" for h in head_cells)
    trs = "".join("<tr>" + "".join(f'<td style="--c:var(--{colors[i % len(colors)]})">{c}</td>' if j == 0 else f"<td>{c}</td>" for j, c in enumerate(r)) + "</tr>" for i, r in enumerate(rows))
    return f'<div class="tbl grow"><table class="{cls}"><tr>{th}</tr>{trs}</table></div>'

DECK = "https://mattsue1003.github.io/slp-activity-app/"
REPO = "https://github.com/mattsue1003/slp-activity-app/tree/main/apps"
def exa(key, href, title, desc):
    return (f'<a class="ex" href="{href}" target="_blank" rel="noopener"><div class="ph"><img src="img/ex/{key}.jpg" alt="{esc(title)} 畫面" loading="lazy"></div>'
            f'<div class="row"><span><b>{esc(title)}</b><small>{esc(desc)}</small></span><img class="q" src="img/qr/{key}.svg" alt="{esc(title)} QR code"></div></a>')
def embed(title, c, eyebrow, h2, src, qr, items, extra, qtitle="開新分頁玩", qsub="手機掃 QR，或點這裡"):
    lis = "".join(f"<li>{i}</li>" for i in items)
    href = src if src.startswith("http") else DECK + src
    return slide(title, c, eyebrow, h2, f'''  <div class="embed">
    <iframe src="{src}" title="{esc(title)}" loading="lazy" allow="fullscreen"></iframe>
    <aside>
      {qrbtn(href, qr, qtitle, qsub)}
      <ol class="ol" style="font-size:16.5px;gap:8px">{lis}</ol>
      {extra}
    </aside>
  </div>''')

S = []

# ───────── 1 封面
S.append('''<!-- 1 封面 -->
<section class="slide cover" data-title="封面">
  <div class="confetti" aria-hidden="true">
    <i style="left:70%;top:9%;width:46px;height:46px;background:var(--blue)"></i>
    <i style="left:84%;top:16%;width:22px;height:22px;background:var(--lime);animation-delay:-2s"></i>
    <i style="left:93%;top:8%;width:30px;height:30px;background:var(--mag);animation-delay:-1s"></i>
    <i style="left:80%;top:80%;width:54px;height:54px;background:var(--amber);animation-delay:-3s"></i>
    <i style="left:93%;top:62%;width:26px;height:26px;background:var(--sky);animation-delay:-1.5s"></i>
  </div>
  <div class="cover-main" style="position:relative;max-width:1000px">
  <div class="eyebrow"><span class="sq"></span>聽語系研究生　自閉症兒童教學　實作課</div>
  <h1 style="font-size:66px;line-height:1.16"><span class="en">手作教案 <b>×</b> AI</span>先會<em>拆</em>、再會<em>調</em>，<br>把手作教案變成 App</h1>
  <p class="lede" style="font-size:25px;color:var(--ink)">活動分析、活動分級的概念與實作，再用 AI 下指令做出自己的教學 App</p>
  <div class="meta" style="grid-template-columns:repeat(4,minmax(0,max-content))">
    <div><small>時間</small><strong>12/21（一）09:00–11:00</strong></div>
    <div><small>使用工具</small><strong>Gemini、ChatGPT、教案知識庫</strong></div>
    <div><small>講師</small><strong>蔡欣潔 護理師</strong></div>
    <div><small>教材設計</small><strong>鍾孟修 職能治療師</strong></div>
  </div>
  </div>
  <a class="coverqr" href="https://mattsue1003.github.io/slp-activity-app/" target="_blank" rel="noopener"><img src="img/qr-deck.svg" alt="本簡報 QR code"><b>掃描帶走<br>這份簡報</b><small>手機打開就能翻頁、複製指令</small></a>
</section>
''')
S.append("@@AGENDA@@")

# ───────── 開場
S.append(slide("你們已經在做的事，和三個常見的卡關", "mag", "開場　先想一想", "繪本＋手作已經很好了，常卡在這三件事",
'''  <div class="pain">
    <div class="box" style="--c:var(--blue)"><div class="q">「孩子做到一半卡住，我不確定是聽不懂，還是哪裡做不到。」</div><div class="a"><b>今天的答案</b>：活動分析。把活動拆成步驟，看每一步需要什麼能力。<br>→ 第一段</div></div>
    <div class="box" style="--c:var(--mag)"><div class="q">「同一份教具，有的孩子一下就做完，有的完全做不了。」</div><div class="a"><b>今天的答案</b>：活動分級。同一個活動調成三個難度，每個孩子都有剛剛好的挑戰。<br>→ 第二段</div></div>
    <div class="box" style="--c:var(--green)"><div class="q">「教具做了好幾個晚上，用一兩次就破了，題目也換不了。」</div><div class="a"><b>今天的答案</b>：用 AI 把教案變成 App。題目隨時換、可以一直練、每一關就是一個級別。<br>→ 第三段</div></div>
  </div>
''' + note("mag", "今天的原則", "App 不取代繪本和手作。<b>先分析、再分級，最後才請 AI 動手</b>；最懂孩子的人是你，不是 AI。")))

S.append(slide("你們帶過的活動，每一個都可以拆、可以調", "mag", "開場　從你們的教案出發", "你們帶過的這些活動，每一個都可以拆、可以調、可以變 App",
table(["你們帶過的活動", "主要在練什麼", "分級可以轉的旋鈕", "可以變成的 App 玩法"], [
    ["疊疊杯", "輪流、等待、大小、「還要」「高高」", "杯子數量、等待的時間", "排順序：從大排到小"],
    ["繪本共讀（買東西主題）", "共同注意、指認、命名", "問句：指一指 → 這是什麼 → 為什麼", "聽指令點圖"],
    ["玩具車、工程車", "動詞：推、裝、倒；表達要求", "一步驟 → 兩步驟指令", "配對：車子和它的聲音"],
    ["切水果玩具", "水果名稱、「切」「給我」", "選項數量：2 → 3 → 6", "配對、分類：水果／不是水果"],
    ["昆蟲觸感手作＋觸摸書", "觸覺形容詞、身體部位", "材料的觸感、選項相似度", "線索猜謎：一個一個給提示"],
    ["故事順序拼圖", "先後順序、因果、說故事", "3 張 → 4 張 → 5 張", "排順序，再說一次"],
    ["聖誕點點貼", "一對一對應、顏色、數量", "點的數量、貼紙大小", "數一數、點一樣多的"],
], cls="adj sm", colors=["mag", "blue", "amber", "green", "sky", "ink", "mag"]) +
note("mag", "說明", "<b>孩子的照片不放進簡報，也不放進 AI。</b>今天的實作，就從這些教案裡選一個。")))

# ───────── 第一段 活動分析
S.append(slide("活動分析是什麼", "blue", "第一段　活動分析", "活動分析：把活動拆開，看每一步需要什麼",
'<div style="display:grid;grid-template-columns:minmax(0,9fr) minmax(0,4fr);gap:18px;flex:1;min-height:0"><div class="ic tall" style="--n:4"><div style="--c:var(--blue)"><img src="img/ill/steps-1.webp" alt="小熊看著桌上的蘋果貼紙" loading="lazy"><div class="tx"><h3><i class="n">1</i>看</h3><p>找到蘋果貼紙</p></div></div><div style="--c:var(--blue)"><img src="img/ill/steps-2.webp" alt="小熊用兩隻手撕下貼紙" loading="lazy"><div class="tx"><h3><i class="n">2</i>撕</h3><p>兩手撕下來</p></div></div><div style="--c:var(--blue)"><img src="img/ill/steps-3.webp" alt="小熊把貼紙貼到毛毛蟲圖畫上" loading="lazy"><div class="tx"><h3><i class="n">3</i>貼</h3><p>對準、貼上</p></div></div><div style="--c:var(--blue)"><img src="img/ill/steps-4.webp" alt="小熊舉起作品開心笑" loading="lazy"><div class="tx"><h3><i class="n">4</i>給人看</h3><p>舉起來分享</p></div></div></div><div style="display:flex;flex-direction:column;gap:12px;min-width:0"><div class="box kp" style="--c:var(--blue)"><h3>① 拆步驟</h3><p>一步只有<b>一個動作</b>，寫成看得見的行為。</p></div><div class="box kp" style="--c:var(--mag)"><h3>② 看需求</h3><p>這一步要用到什麼能力？<b>哪一步超過孩子現在的能力？</b></p></div>' + note("blue", "對聽語人的用處", "孩子沒反應，不一定是語言問題。<b>拆開看，才知道要教什麼、改什麼。</b>　<small class=\"muted\">參考：AOTA 實務架構第四版（2020）。插圖用 Gemini 生成。</small>") + "</div></div>"))

S.append(slide("活動需求的六個面向", "blue", "第一段　活動分析　看需求", "每一個步驟，從六個面向問一次",
'''  <div class="six">
    <div class="box" style="--c:var(--blue)"><h3>感覺</h3><p>要看、要聽、要摸什麼？</p><p class="eg">膠水黏黏的、鈴鼓很大聲、圖卡太花</p></div>
    <div class="box" style="--c:var(--mag)"><h3>動作</h3><p>坐多久？手要做什麼？</p><p class="eg">撕、剪、捏、對準、雙手一起用</p></div>
    <div class="box" style="--c:var(--amber)"><h3>認知</h3><p>要注意多久、記住幾件事？</p><p class="eg">配對、分類、順序、兩步驟指令</p></div>
    <div class="box" style="--c:var(--green)"><h3>語言溝通</h3><p>要聽懂什麼、要表達什麼？</p><p class="eg">聽指令、指認、命名、短句、輪流說</p></div>
    <div class="box" style="--c:var(--sky)"><h3>社會情緒</h3><p>要等、要輪流、要接受失敗嗎？</p><p class="eg">等老師發材料、跟同學共用、被糾正</p></div>
    <div class="box" style="--c:var(--ink)"><h3>環境與材料</h3><p>在哪裡做？東西好拿、好分辨嗎？</p><p class="eg">座位、桌面雜物、材料大小、流程提示</p></div>
  </div>
''' + note("amber", "小提醒", "不用每一格都寫滿。<b>先找出要求最高的那一格</b>，通常就是孩子卡住的地方。")))

S.append(slide("範例：繪本共讀＋貼水果手作", "blue", "第一段　活動分析　範例", "範例：讀完毛毛蟲繪本，做「毛毛蟲吃水果」貼貼畫",
table(["步驟", "需要的能力", "常見的卡關點"], [
    ["1　坐好聽故事", "坐著 5 分鐘、看著書、聽連續的語句", "坐不住；圖太多不知道看哪裡"],
    ["2　回答「毛毛蟲吃了什麼？」", "記住剛剛的內容、聽懂問句、指認或說出名稱", "聽懂了但說不出來；問句太長"],
    ["3　從盒子裡拿指定的水果貼紙", "聽指令、在 6–8 個裡面找出一個", "選項太多；一直拿自己喜歡的那個"],
    ["4　撕下貼紙", "指尖捏、雙手配合、忍受黏黏的觸感", "撕不起來；不喜歡黏的感覺"],
    ["5　貼到毛毛蟲肚子的格子裡", "對準位置、依照順序（第一天、第二天…）", "貼歪就生氣；不知道順序"],
    ["6　說一說作品、收拾", "用短句敘述、聽到「結束了」能停下來", "不想結束；不知道什麼時候算做完"],
]) + note("blue", "看這張表", "六個步驟裡，只有第 2、3、6 步主要在練語言。<b>第 1、4、5 步卡住，孩子就走不到你要教的地方。</b>")))

S.append(slide("同樣做不到，原因不同，做法就不同", "blue", "第一段　活動分析　找卡關點", "同樣「拿不到正確的貼紙」，原因可能有四種",
'<div class="ic " style="--n:4"><div style="--c:var(--blue)"><img src="img/ill/why-1.webp" alt="小熊歪頭困惑沒有動作" loading="lazy"><div class="tx"><h3>沒有動作</h3><p><b>原因</b>\u3000指令太長</p><p><b>做法</b>\u3000只說「拿蘋果」＋圖卡</p></div></div><div style="--c:var(--amber)"><img src="img/ill/why-2.webp" alt="桌上排滿貼紙，小熊眼花" loading="lazy"><div class="tx"><h3>隨便拿一個</h3><p><b>原因</b>\u3000選項太多</p><p><b>做法</b>\u30008 個減到 2 個</p></div></div><div style="--c:var(--mag)"><img src="img/ill/why-3.webp" alt="小熊抱著蘋果貼紙不放" loading="lazy"><div class="tx"><h3>只拿同一個</h3><p><b>原因</b>\u3000太喜歡、不想換</p><p><b>做法</b>\u3000先拿喜歡的，再換指定的</p></div></div><div style="--c:var(--green)"><img src="img/ill/why-4.webp" alt="小熊手指黏到貼紙皺眉" loading="lazy"><div class="tx"><h3>伸手又縮回</h3><p><b>原因</b>\u3000不喜歡黏黏的</p><p><b>做法</b>\u3000換磁鐵、魔鬼氈</p></div></div></div>' + note("mag", "重點", "<b>先觀察、再調整。</b>「做法」那一行，就是下一段的活動分級。")))

S.append(slide("體驗站①：先玩三個網頁教案，再拆它", "blue", '第一段　體驗站①<span class="time">8 分鐘</span>', "體驗站①：拿出手機，先當孩子玩一個，再拆它",
'<div class="exgrid" style="--m:3;flex:1">' + "".join(ex(*i) for i in [
    ("something-strange", "哪裡怪怪的", "找出圖裡不合理的地方，再說為什麼"),
    ("emotion-bear-class", "熊熊心情教室", "看熊臉辨識情緒，有語音"),
    ("sticker-creation", "標籤貼紙畫生成器", "圓點貼紙貼出圖畫，三段難度"),
]) + "</div>" +
note("blue", "玩完回答三題", "① 玩一題要做哪幾個步驟？　② 哪一步對孩子要求最高，是六個面向的哪一個？　③ 你會先調哪裡？<b>下一頁起可以投影一起玩。</b>")))
S.append(embed("體驗：哪裡怪怪的", "blue", "第一段　體驗站①　投影一起玩", "一起玩：哪裡怪怪的？找到了，還要說得出為什麼", GH + "something-strange/", "something-strange",
    ["先找出不合理的地方（視覺搜尋）", "再說「為什麼怪」（語言表達、因果）", "同一張圖，兩種難度的要求"], note("blue", "拆拆看", "孩子找得到但說不出來，卡在哪一個面向？")))
S.append(embed("體驗：熊熊心情教室", "blue", "第一段　體驗站①　投影一起玩", "一起玩：熊熊心情教室，從表情到「什麼時候會這樣」", GH + "emotion-bear-class/", "emotion-bear-class",
    ["共 9 站，挑一兩站玩就好", "看臉 → 說名稱 → 連到情境", "注意它怎麼給提示、怎麼結束"], note("blue", "拆拆看", "這一站的語言要求是指認、命名，還是敘述？")))
S.append(embed("體驗：標籤貼紙畫生成器", "blue", "第一段　體驗站①　投影一起玩", "一起玩：標籤貼紙畫，跟你們的點點貼是同一種活動", GH + "sticker-creation/", "sticker-creation",
    ["選圖案，切換三種玩法、三段難度", "印出來就是手作教具", "看它怎麼把「難度」做成選項"], note("blue", "拆拆看", "它轉了哪幾個旋鈕？點的大小、數量，還是有沒有顏色提示？")))

S.append(embed("影片練習①：看治療師怎麼帶，拆步驟", "blue", '第一段　影片練習①<span class="time">8 分鐘</span>', "影片練習①：選一支影片，看 1 分鐘，拆步驟",
    VIDS + "?embed=1", "therapy-session-videos", ["按<b>隨機抽一支</b>，或用篩選挑", "先看 <b>1 分鐘</b>，不用看完", "回答<b>活動分析</b>那一題", "和旁邊的同學對答案"],
    note("blue", "62 支影片", "治療師帶學齡前孩子做活動，個別、團體都有。"), qtitle="開新分頁看", qsub="手機掃 QR，自己挑一支"))

S.append(slide("實作①：分析自己的一個教案", "blue", '第一段　實作①<span class="time">10 分鐘</span>', "實作①：拿一個你正在用的手作教案，拆開來看",
'''  <div class="cols" style="--n:2;gap:22px">
    <ul class="check">
      <li><label><input type="checkbox" id="p1"><span><b>選一個教案</b><br><small class="muted">最近帶過的手作教案，或剛剛玩的那個網頁教案。</small></span></label></li>
      <li><label><input type="checkbox" id="p2"><span><b>寫出 5–8 個步驟</b><br><small class="muted">一個步驟一個動作，從坐下到收拾。</small></span></label></li>
      <li><label><input type="checkbox" id="p3"><span><b>每一步寫需要的能力</b><br><small class="muted">用六個面向想，寫最重要的一兩個就好。</small></span></label></li>
      <li><label><input type="checkbox" id="p4"><span><b>圈出卡關的那一步</b><br><small class="muted">想一個孩子，他是在哪一步停下來的？</small></span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + prompt("公版指令・把（　）填好再貼（先自己拆，再對照）", "我是語言治療的研究生，在帶（年齡）的自閉症兒童。我的活動是：（　　　）。請幫我做活動分析：1. 拆成 6–8 個步驟，每步一個動作；2. 每一步列出需要的感覺、動作、認知、語言溝通、社會情緒能力；3. 指出自閉症兒童最可能卡住的 3 個步驟和原因。用表格、繁體中文。") +
note("amber", "保護孩子", "不要輸入孩子的姓名、照片、診斷書內容。寫「5 歲、會說單詞、不喜歡黏黏的」就夠了。") + '''
    </div>
  </div>'''))

# ───────── 第二段 活動分級
S.append(slide("教案知識庫範例：練習拆步驟", "blue", "第一段　延伸範例　教案知識庫", "知識庫裡現成的步驟教學：拿來練習「拆步驟、看需求」",
'<div class="exgrid" style="--m:4">' + "".join(exa(*i) for i in [
    ("kb-torn-paper-mosaic", "https://mattsue1003.github.io/torn-paper-mosaic/", "撕貼畫馬賽克教學", "撕、貼的動作需求最明顯：指尖力量、雙手協調"),
    ("kb-paper-cut-workshop", "https://mattsue1003.github.io/paper-cut-workshop/", "對摺剪紙工坊", "每一摺、每一剪都是一個步驟，動畫逐步示範"),
    ("kb-origami-classroom", "https://mattsue1003.github.io/origami-classroom/", "摺紙教室 3D 動畫", "平面圖說不清的那一摺，就是卡關點"),
    ("kb-brick-building-instructions-generator", "https://mattsue1003.github.io/brick-building-instructions-generator/", "積木題庫生成器", "像說明書一步一步拼，可以自己出題"),
]) + "</div>" +
note("blue", "課後練習", "挑一個，用實作①的方法拆成 5–8 步，再圈出<b>要求最高的那一步</b>：是動作、認知，還是感覺？")))

S.append(slide("活動分級是什麼", "mag", "第二段　活動分級", "活動分級：把難度調到「剛剛好的挑戰」",
'<div class="ic " style="--n:3"><div style="--c:var(--mag)"><img src="img/ill/grade-1.webp" alt="桌上堆滿貼紙和積木，小熊抱頭" loading="lazy"><div class="tx"><h3>太難</h3><p>挫折、推開、離座、哭鬧</p></div></div><div style="--c:var(--green)"><img src="img/ill/grade-2.webp" alt="桌上三張貼紙，小熊專心伸手" loading="lazy"><div class="tx"><h3>剛剛好</h3><p>要一點努力，<b>大部分做得到</b></p></div></div><div style="--c:var(--blue)"><img src="img/ill/grade-3.webp" alt="桌上一張貼紙，小熊打哈欠" loading="lazy"><div class="tx"><h3>太簡單</h3><p>很快做完、開始亂玩</p></div></div></div>' + note("mag", "分級和調整", "<b>分級</b>：活動不變，把要求調高或調低。<b>調整</b>：改工具或材料（貼紙換磁鐵）。先調整讓他做得到，再分級讓他進步。")))

S.append(slide("孩子的遊戲能力階梯", "mag", "第二段　活動分級　先看孩子在哪一層", "先看孩子在哪一層：從他做得到的那一層開始",
'''  <div class="dev">
    <div class="ladder" style="--c:var(--sky)">
      <p class="muted" style="font-weight:700">遊戲能力的階梯（孩子由下往上長）</p>
      <div style="--c:var(--mag)"><i>4</i><span><b>自主、複雜規則</b><small>輪流出題、計分、自己說故事。可以請他當小老師</small></span></div>
      <div class="mid" style="--c:var(--amber)"><i>3</i><span><b>簡單規則</b><small>一句話講得完的規則：「一樣的就拿走」「輪到你」</small></span></div>
      <div class="mid" style="--c:var(--green)"><i>2</i><span><b>配對、分類</b><small>找一樣的、分顏色、排大小。很多孩子從這裡開始</small></span></div>
      <div style="--c:var(--blue)"><i>1</i><span><b>感覺、動作</b><small>摸、敲、疊、推、倒。疊疊杯、玩具車、觸摸書在這一層</small></span></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;min-width:0">
      <div class="box" style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly"><h3 style="color:var(--green);font-size:26px">用在分級</h3>
        <ul class="bio" style="font-size:18.5px;gap:12px">
          <li><b>先觀察</b>：他會配對嗎？聽得懂一句話的規則嗎？</li>
          <li><b>暖身放低一層</b>：先成功，才會想玩下去。</li>
          <li><b>挑戰只加一點</b>：多一個選項、多一張卡就好。</li>
          <li><b>App 也有層次</b>：第 1 層的孩子需要實物，不急著用平板。</li>
        </ul></div>
''' + note("green", "跟 AI 說", "「他會配對，但兩個步驟的規則會忘記」，AI 就知道要設計在第 2、3 層。") + '''
    </div>
  </div>'''))

S.append(slide("四大遊戲機制：配對、組合、排序、線索", "mag", "第二段　活動分級　一份圖卡四種玩法", "一份水果圖卡，四種玩法：配對、組合、排序、線索",
'''  <div class="mech">
    <div class="box" style="--c:var(--mag)"><h3>配對</h3><p>找一樣的。</p><p><b>簡單</b>　實物配實物。</p><p><b>難</b>　實物配圖卡、圖卡配文字。</p><p class="say">「蘋果的好朋友在哪裡？」</p></div>
    <div class="box" style="--c:var(--amber)"><h3>組合</h3><p>同一組的放一起。</p><p><b>簡單</b>　只分 2 類。</p><p><b>難</b>　3 類，或「紅色的水果」。</p><p class="say">「這個要放哪裡？」</p></div>
    <div class="box" style="--c:var(--blue)"><h3>排序</h3><p>照大小或先後排好。</p><p><b>簡單</b>　只排 3 張。</p><p><b>難</b>　5 張，或抽掉一張問少了誰。</p><p class="say">「毛毛蟲先吃什麼？」</p></div>
    <div class="box" style="--c:var(--green)"><h3>線索</h3><p>聽提示，猜是哪一張。</p><p><b>簡單</b>　桌上留 2 張讓他選。</p><p><b>難</b>　換他給提示、老師猜。</p><p class="say">「猜猜我藏了哪一個？」</p></div>
  </div>
''' + note("green", "為什麼先學這四個", "<b>知道是哪一種，就知道怎麼分級、請 AI 做哪一種 App。</b>")))

S.append(slide("可以調的八個旋鈕", "mag", "第二段　活動分級　怎麼調", "八個旋鈕：一次只轉一個",
table(["旋鈕", "變簡單 ←", "→ 變難"], [
    ["選項數量", "2 選 1", "3 選 1 → 6 選 1 → 相似的選項"],
    ["提示多寡", "示範、指給他看、圖卡提示", "只說一次 → 不給提示"],
    ["材料", "實物 → 照片", "彩色圖卡 → 線條圖 → 文字"],
    ["語言要求", "指認、點選", "單詞 → 短句 → 說出順序和原因"],
    ["步驟數量", "一個步驟、一步一指令", "兩步驟 → 自己完成整個流程"],
    ["動作要求", "大張、厚卡、魔鬼氈", "小貼紙、要對準、用剪刀"],
    ["時間與份量", "3 題就結束", "5 題 → 10 題；等待變長"],
    ["社會情境", "一對一", "和老師輪流 → 和一個同學輪流 → 小組"],
], cls="adj k8", colors=["mag", "amber", "blue", "green", "sky", "ink", "mag", "amber"]) +
note("amber", "為什麼一次只轉一個", "同時把選項變多、提示拿掉，孩子失敗時你不知道是哪一個造成的。")))

S.append(slide("提示階層就是一種分級", "mag", "第二段　活動分級　你們已經會的", "你們熟悉的提示階層，就是在做分級",
'<div class="ic r2" style="--n:3"><div style="--c:var(--green)"><img src="img/ill/prompt-1.webp" alt="小熊自己貼，老師在旁邊看" loading="lazy"><div class="tx"><h3><i class="n">0</i>獨立完成</h3><p>只說一次指令</p></div></div><div style="--c:var(--blue)"><img src="img/ill/prompt-2.webp" alt="老師舉起蘋果圖卡" loading="lazy"><div class="tx"><h3><i class="n">1</i>視覺提示</h3><p>給他看圖卡</p></div></div><div style="--c:var(--sky)"><img src="img/ill/prompt-3.webp" alt="老師用手指指著貼紙" loading="lazy"><div class="tx"><h3><i class="n">2</i>手勢提示</h3><p>指一下、看一下</p></div></div><div style="--c:var(--amber)"><img src="img/ill/prompt-4.webp" alt="老師對小熊說話" loading="lazy"><div class="tx"><h3><i class="n">3</i>口語提示</h3><p>「紅紅圓圓的那個」</p></div></div><div style="--c:var(--mag)"><img src="img/ill/prompt-5.webp" alt="老師示範貼貼紙" loading="lazy"><div class="tx"><h3><i class="n">4</i>示範</h3><p>做一次給他看</p></div></div><div style="--c:var(--ink)"><img src="img/ill/prompt-6.webp" alt="老師扶著小熊的手一起貼" loading="lazy"><div class="tx"><h3><i class="n">5</i>肢體協助</h3><p>扶著手一起做</p></div></div></div>' + note("green", "怎麼用", "<b>先等 3–5 秒</b>再提示；記下今天用到第幾層；連續成功就少給一層。App 的「給我提示」按鈕就是這個。")))

S.append(slide("自閉症孩子的分級，多想四件事", "mag", "第二段　活動分級　自閉症兒童", "帶自閉症的孩子，分級時多想這四件事",
'''  <div class="can">
    <div class="box" style="--c:var(--blue)"><h3>① 可以預期</h3><p>開始、過程、結束都看得見：流程圖、「還有 3 題」、固定的結束方式。</p><p class="eg">變難時，流程和版面不要跟著變。</p></div>
    <div class="box" style="--c:var(--mag)"><h3>② 感覺負荷</h3><p>聲音、光線、觸感可能就是最難的那一格。先調環境，再調題目。</p><p class="eg">音效可以關、畫面不要閃、材料換觸感。</p></div>
    <div class="box" style="--c:var(--amber)"><h3>③ 用他的興趣</h3><p>題目換成他喜歡的主題（車子、恐龍、數字），同樣的難度，願意做得更久。</p><p class="eg">興趣是動機，不是獎賞而已。</p></div>
    <div class="box" style="--c:var(--green)"><h3>④ 不比快</h3><p>不計時、不搶答、不扣分。重複、簡單、做得到，比刺激重要。</p><p class="eg">成功的次數夠多，再加一點點難度。</p></div>
  </div>
  <div class="noterow" style="--k:2">''' + note("blue", "每個孩子不一樣", "有的孩子喜歡音效、有的會摀耳朵。上面是起點，以你對這個孩子的觀察為準。") + note("mag", "變難的訊號要清楚", "跟孩子說「今天多一個選項喔」，不要偷偷變難。") + "</div>"))

S.append(slide("範例：同一本繪本，三個級別", "mag", "第二段　活動分級　範例", "同一本毛毛蟲繪本，分成三個級別",
'''  <div class="lv3">
    <div class="box" style="--c:var(--blue)"><h3>第 1 級　找一樣的</h3><p><b>做法</b>　老師拿出蘋果圖卡，孩子從 2 張裡面找一樣的。</p><p><b>提示</b>　範例一直放在桌上（視覺提示）。</p><p><b>語言要求</b>　指或拿，不用說。</p><p class="say">「找一樣的。」</p></div>
    <div class="box" style="--c:var(--amber)"><h3>第 2 級　聽指令選</h3><p><b>做法</b>　不給範例，只說「毛毛蟲想吃蘋果」，從 3 張裡面選。</p><p><b>提示</b>　等 5 秒，需要時才指一下。</p><p><b>語言要求</b>　聽懂名稱；鼓勵跟著說「蘋果」。</p><p class="say">「毛毛蟲想吃蘋果。」</p></div>
    <div class="box" style="--c:var(--mag)"><h3>第 3 級　排順序、說故事</h3><p><b>做法</b>　把 1 個蘋果、2 個梨子、3 個李子依故事順序排好。</p><p><b>提示</b>　只在一開始示範第一張。</p><p><b>語言要求</b>　用「先…再…最後…」說一次。</p><p class="say">「毛毛蟲先吃什麼？」</p></div>
  </div>
''' + note("green", "等一下會看到", "這三個級別，就是示範 App 裡的第 1、2、3 關。<b>手作怎麼分級，App 就怎麼分關。</b>")))

S.append(slide("什麼時候升級、降級", "mag", "第二段　活動分級　怎麼決定", "看孩子的表現決定：升一級、留在這一級，還是降一級",
'  <div class="lv3 big">\n    <div class="box" style="--c:var(--green)"><h3>升一級</h3><p>不用提示，<b>5 題對 4 題</b></p><p><b>連續兩次</b>上課都這樣</p><p class="say">一次只轉一個旋鈕</p></div>\n    <div class="box" style="--c:var(--amber)"><h3>留在這一級</h3><p>有時對、有時要提示</p><p>換題目、換主題，<b>難度不變</b></p><p class="say">這就是剛剛好的位置</p></div>\n    <div class="box" style="--c:var(--mag)"><h3>降一級</h3><p>連續答錯、推開、離座</p><p>退回做得到的那一級，<b>用成功結束</b></p><p class="say">降級是找回起點</p></div>\n  </div>\n' + note("blue", "經驗做法", "「5 題對 4 題、連續兩次」是方便記錄的起點，不是固定標準，請依孩子和督導的建議調整。")))

S.append(embed("影片練習②：同一支影片，寫出三階", "mag", '第二段　影片練習②<span class="time">8 分鐘</span>', "影片練習②：回到剛剛那支影片，寫出三階",
    VIDS + "?embed=1", "therapy-session-videos", ["打開<b>剛剛那一支</b>（有「看過」標記）", "回答<b>活動分級</b>那一題", "寫簡單版、現在的版本、進階版", "<b>一次只改一個旋鈕</b>"],
    note("mag", "想問 AI", "按「複製給 AI 的指令」貼到 Gemini。<b>實測它看得到影片，回答會附時間點。</b>"), qtitle="開新分頁看", qsub="手機掃 QR，自己挑一支"))

S.append(slide("實作②：把教案分成三級", "mag", '第二段　實作②<span class="time">8 分鐘</span>', "實作②：把剛剛拆好的教案，分成三個級別",
'''  <div class="cols" style="--n:2;gap:22px">
    <div class="tbl" style="padding:14px"><table class="sheet">
      <tr><td>卡關的那一步</td><td>　<small>例：從盒子裡拿指定的水果貼紙</small></td></tr>
      <tr><td>我要轉哪個旋鈕</td><td>　<small>例：選項數量、提示多寡</small></td></tr>
      <tr><td>第 1 級</td><td>　<small>例：2 選 1，範例放在旁邊</small></td></tr>
      <tr><td>第 2 級</td><td>　<small>例：3 選 1，只聽指令</small></td></tr>
      <tr><td>第 3 級</td><td>　<small>例：依故事順序排，再說一次</small></td></tr>
      <tr><td>過關的樣子</td><td>　<small>例：不用提示，5 題對 4 題</small></td></tr>
    </table></div>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + prompt("公版指令・把（　）填好再貼", "這是我的活動分析（貼上剛剛的表格）。孩子卡在第（　）步，原因是（　　　）。請依「選項數量、提示多寡、材料、語言要求」這些旋鈕，設計三個級別：每一級寫做法、老師說的一句話、給什麼提示、過關的樣子。一次只改變一個旋鈕，並再給一個「今天狀況不好」時用的最簡單版本。") +
note("mag", "兩個人互相看", "把第 1 級念給旁邊的同學聽：他照著做，做得出來嗎？做不出來，就是還不夠具體。") + '''
    </div>
  </div>'''))

# ───────── 第三段 手作教案變 App
S.append(slide("教案知識庫範例：分級和四種玩法", "mag", "第二段　延伸範例　教案知識庫", "看別人怎麼分級，也看四種玩法各長什麼樣子",
'<div class="exgrid" style="--m:3">' + "".join(exa(*i) for i in [
    ("kb-scissors-cut-generator", "https://mattsue1003.github.io/scissors-cut-generator/", "分級｜小剪刀練習單", "五級分級，一級只多一個要求，附 30 分鐘教案"),
    ("kb-line-tracing-practice", "https://mattsue1003.github.io/line-tracing-practice/", "分級｜運筆練習紙本", "30 種運筆模式，印出剛剛好的難度"),
    ("kb-foot-aninmal", "https://mattsue1003.github.io/foot-aninmal/", "配對｜這是誰的腳印", "腳印配動物三選一，可列印配對卡"),
    ("kb-socks", "https://mattsue1003.github.io/socks/", "組合（分類）｜襪子配對桌遊", "依顏色、花紋把襪子配對、分類"),
    ("kb-numbermaze", "https://mattsue1003.github.io/numbermaze/", "排序｜數字接龍迷宮", "依順序一格一格接下去，可調難度"),
    ("kb-insect-guess-quiz", "https://mattsue1003.github.io/insect-guess-quiz/", "線索｜猜猜我是誰台灣昆蟲", "照片逐步變清楚、提示一個一個開"),
]) + "</div>" +
note("mag", "看的時候想一想", "它轉了哪一個旋鈕？第 1 級到最難那級，<b>只改了選項、提示，還是材料？</b>")))

S.append(slide("為什麼把手作教案變成 App", "green", "第三段　手作教案變 App", "手作和 App 各有強項：手作先教，App 接著練",
'''  <div class="route">
    <div class="box" style="--c:var(--amber)"><h3>手作教具</h3><span class="sub">你們現在的做法，請繼續</span>
      <ul><li><b>摸得到</b>：撕、貼、拿、放，有真實的感覺和動作</li><li><b>面對面</b>：共同注意、眼神、輪流都在這裡發生</li><li><b>作品帶得走</b>：給家長看、回家再說一次</li></ul>
      <p class="fit"><b>限制</b>　做一份很花時間、題目固定、容易壞、難度不好調。</p></div>
    <div class="box" style="--c:var(--green)"><h3>App（平板、手機）</h3><span class="sub">今天要學的</span>
      <ul><li><b>題目隨時換</b>：同一個玩法，換成車子、恐龍、他的生活照</li><li><b>每一關就是一個級別</b>：分級直接做進去</li><li><b>回饋一致</b>：每次答對的反應都一樣，孩子好預期</li></ul>
      <p class="fit"><b>限制</b>　沒有實物操作；孩子可能只想自己滑，不看人。</p></div>
  </div>
''' + note("green", "建議的順序", "<b>繪本共讀 → 手作操作 → App 練習和換題目 → 回到實物和生活。</b>App 是其中一站，不是全部。")))


S.append(slide("什麼是 App：不用上架，網頁就是 App", "green", "第三段　手作教案變 App", "什麼是 App？不用上架，一個網址就是 App",
'''  <div class="route">
    <div class="box" style="--c:var(--muted)"><h3>上架的 App</h3><span class="sub">App Store、Google Play</span>
      <ul><li>要<b>開發者帳號</b>、要繳費</li><li>要<b>送審</b>，常要好幾天</li><li>iPhone、Android <b>各做一次</b></li></ul>
      <p class="fit"><b>適合</b>　公司要長期經營、要收費的產品。</p></div>
    <div class="box" style="--c:var(--green)"><h3>網頁 App（今天做的都是）</h3><span class="sub">一個網址，掃 QR 就能玩</span>
      <ul><li><b>不用上架</b>，做好就有網址</li><li>電腦、手機、平板<b>都能玩</b></li><li>可以<b>放到桌面</b>變成小圖示</li></ul>
      <p class="fit"><b>放到桌面</b>　iPhone：Safari 分享 → 加入主畫面。Android：Chrome 右上角 ⋮ → 加到主畫面。</p></div>
  </div>
''' + note("green", "試試看", "掃一個 QR、加到手機桌面、按全螢幕：<b>跟上架的 App 用起來一樣。</b>")))

S.append(slide("體驗站②：五個示範 App，每個都是三關", "green", '第三段　體驗站②<span class="time">10 分鐘</span>', "體驗站②：五個示範 App，都從你們的手作教案變來的",
'<div class="exgrid" style="--m:5;flex:1">' + "".join(exa(*i) for i in [
    ("app-demo", DECK + "demo.html", "毛毛蟲吃水果", "配對 → 聽指令 → 排順序"),
    ("app-cups", DECK + "apps/cups.html", "疊疊杯", "排序：3、4、5 個杯子"),
    ("app-sort", DECK + "apps/sort.html", "放進哪一個籃子", "分類：2 類、3 類、很像的 3 類"),
    ("app-clue", DECK + "apps/clue.html", "猜猜我是誰", "線索：越給越少"),
    ("app-dots", DECK + "apps/dots.html", "聖誕點點貼", "一對一 → 顏色 → 數量"),
]) + "</div>" +
'<div class="noterow" style="--k:2">' + note("green", "每人挑兩個玩", "三關都玩到結束畫面。記下：<b>第 1 關到第 3 關，它只改了哪一個旋鈕？</b>") +
note("amber", "都可以拿去改", f"五個都是單一檔案，{A(REPO, '下載程式檔')}，交給 AI 換題目就是你的 App。<b>右上角「老師設定」可以調難度。</b>") + "</div>"))
S.append(embed("示範 App：疊疊杯", "green", "第三段　體驗站②　排序機制", "疊疊杯：從最大的開始疊，每一關多一個杯子", "apps/cups.html", "app-cups",
    ["<b>手作原型</b>　疊疊杯", "<b>旋鈕</b>　數量：3 → 4 → 5 個", "<b>語言</b>　大、小、最大、還要、高高"],
    prompt("做出這個 App 的指令", "用 Canvas 做平板小遊戲「疊疊杯」：4–6 歲自閉症兒童，老師陪玩。畫面下方有幾個大小、顏色不同的杯子，孩子從最大的開始依序點，點對的杯子會疊到上方的塔。分三關：3 個、4 個、5 個杯子，每關 3 題。點錯不扣分，只說「找更大的」。不計時、可關聲音、有完成畫面。圖片用我上傳的圖，不要用表情符號。右上角要有「老師設定」：可以調每關幾題、選項數量、答錯幾次後亮出答案；幾乎全對時自動進下一關。繁體中文。")))
S.append(embed("示範 App：放進哪一個籃子", "green", "第三段　體驗站②　組合（分類）機制", "放進哪一個籃子：類別越來越多、越來越像", "apps/sort.html", "app-sort",
    ["<b>手作原型</b>　切水果玩具、玩具車", "<b>旋鈕</b>　類別：2 類 → 3 類 → 水果／蔬菜／點心", "<b>語言</b>　類別名稱、「這是吃的」"],
    prompt("做出這個 App 的指令", "用 Canvas 做平板小遊戲「放進哪一個籃子」：畫面中間出現一張物品圖片，下方有籃子，孩子點正確的籃子。第 1 關分「吃的／車子」，第 2 關加「動物」，第 3 關分「水果／蔬菜／點心」，每關 6 題。答錯的籃子變淡可再選，不扣分、不計時、可關聲音。圖片用我上傳的圖，不要用表情符號。右上角要有「老師設定」：可以調每關幾題、選項數量、答錯幾次後亮出答案；幾乎全對時自動進下一關。繁體中文。")))
S.append(embed("示範 App：猜猜我是誰", "green", "第三段　體驗站②　線索機制", "猜猜我是誰：線索越給越少，選項越來越多", "apps/clue.html", "app-clue",
    ["<b>手作原型</b>　昆蟲觸感手作、觸摸書", "<b>旋鈕</b>　提示：三個全給 → 一個一個給 → 只給一個", "<b>語言</b>　聽懂描述、推測；第 3 關換孩子出題"],
    prompt("做出這個 App 的指令", "用 Canvas 做平板小遊戲「猜猜我是誰」：題目是昆蟲和小動物，每個有 3 個第一人稱線索（例如「我有八隻腳」）。第 1 關三個線索全部顯示、2 選 1；第 2 關先給一個，按「再給一個線索」才多一個、3 選 1；第 3 關只給一個線索、4 選 1。線索要朗讀，有「再聽一次」。答錯不扣分。圖片用我上傳的圖，不要用表情符號。右上角要有「老師設定」：可以調每關幾題、選項數量、答錯幾次後亮出答案；幾乎全對時自動進下一關。繁體中文。")))
S.append(embed("示範 App：聖誕點點貼", "green", "第三段　體驗站②　一對一對應", "聖誕點點貼：每一關只多一個要求", "apps/dots.html", "app-dots",
    ["<b>手作原型</b>　聖誕點點貼紙畫", "<b>旋鈕</b>　要求：貼滿 → 指定顏色 → 指定數量", "<b>語言</b>　顏色、數數、「貼好了」"],
    prompt("做出這個 App 的指令", "用 Canvas 做平板小遊戲「聖誕點點貼」：一棵聖誕樹上有虛線圓圈，點圓圈就貼上一個貼紙並唸出數到幾。第 1 關每個圈圈貼一個（3–5 個）；第 2 關要先選顏色，只能貼指定的顏色；第 3 關有 8 個圈圈，只貼指定的數量，貼好按「貼好了」，可以點一下拿掉。不計時、不扣分、可關聲音。圖片用我上傳的圖，不要用表情符號。右上角要有「老師設定」：可以調每關幾題、選項數量、答錯幾次後亮出答案；幾乎全對時自動進下一關。繁體中文。")))

S.append(slide("兩條路線：AI 做專屬 App、改別人做好的", "green", "第三段　手作教案變 App　兩條路線", "兩條路線：先自己做一個，再學會改別人的",
'''  <div class="route">
    <div class="box" style="--c:var(--mag)"><h3>路線 A　AI 做專屬 App</h3><span class="sub">Gemini Canvas 或 ChatGPT　約 15 分鐘</span>
      <ul><li>用打字描述玩法和三個關卡</li><li>提示和回饋照你的教案設計</li><li>追問修改，發布成連結</li></ul>
      <p class="fit"><b>適合</b>　你自己的教案、特定孩子的提示方式。</p></div>
    <div class="box" style="--c:var(--green)"><h3>路線 B　改別人做好的</h3><span class="sub">教案知識庫　回家慢慢試</span>
      <ul><li>430 則教案可搜尋，兒童適用 146 則</li><li><b>下載程式檔</b>，請 AI 換成你的題目</li><li>今天的示範 App 也能下載來改</li></ul>
      <p class="fit"><b>適合</b>　看到喜歡的教案，想換主題。</p></div>
  </div>
''' + note("amber", "兩條都會用到前半堂", "<b>題目是什麼、分幾關、每關多難</b>，都來自你的活動分析和分級。")))

S.append(slide("路線 A 先玩一下：示範 App「毛毛蟲吃水果」", "mag", "第三段　路線 A　先看成品", "路線 A 的成品長這樣：三關就是剛剛的三個級別",
f'''  <div class="embed">
    <iframe src="demo.html" title="示範 App：毛毛蟲吃水果" loading="lazy"></iframe>
    <aside>
      {qrbtn(DECK + "demo.html", "app-demo", "開新分頁玩", "手機掃 QR，或點這裡")}
      <ol class="ol" style="font-size:17.5px;gap:9px">
        <li><b>第 1 關</b>　看著範例，2 選 1 找一樣的</li>
        <li><b>第 2 關</b>　聽指令，3 選 1；有「給我提示」</li>
        <li><b>第 3 關</b>　從少排到多，再說一次</li>
      </ol>
      {note("green", "找找看", "沒有計時、答錯不扣分、聲音可以關、每關 5 題、有清楚的結束畫面。")}
    </aside>
  </div>'''))

S.append(slide("哪些手作教案適合變成 App", "mag", "第三段　路線 A　選教案", "手作教案怎麼對應到 App 的玩法",
table(["你的手作教案", "變成 App 的玩法", "分級可以轉的旋鈕"], [
    ["圖卡配對、找一樣的", "看範例，點一樣的圖", "選項 2 → 3 → 6 個；相似度"],
    ["聽指令拿東西", "聽語音，點正確的圖", "指令長度；有沒有「再聽一次」"],
    ["故事順序卡", "依順序點選或拖曳", "3 張 → 4 張 → 5 張"],
    ["詞彙分類（吃的／穿的）", "把圖拖進兩個籃子", "2 類 → 3 類；類別的相似度"],
    ["情緒臉譜", "看情境圖，選表情", "2 種 → 4 種情緒；加上「為什麼」"],
    ["輪流遊戲", "畫面顯示「換老師」「換我」", "等待時間；輪流的人數"],
], colors=["blue", "amber", "mag", "green", "sky", "ink"]) +
note("amber", "不適合變成 App 的", "口腔動作、需要真正摸到的感覺經驗、和同學面對面的互動。這些留在手作和真人活動裡。")))

S.append(slide("App 指令六要素", "mag", "第三段　路線 A　下指令", "App 指令六要素：前半堂的分析和分級，直接寫進去",
'''  <div class="formula" style="grid-template-columns:repeat(6,minmax(0,1fr))">
    <div style="--c:var(--blue)"><b>① 給誰用</b><small>年齡、能力、誰陪著玩（不寫姓名）</small></div>
    <div style="--c:var(--amber)"><b>② 教學目標</b><small>聽指令指認水果名稱</small></div>
    <div style="--c:var(--green)"><b>③ 玩法與題目</b><small>怎麼操作、有哪些題目</small></div>
    <div style="--c:var(--mag)"><b>④ 分成三關</b><small>每一關只改一個旋鈕</small></div>
    <div style="--c:var(--sky)"><b>⑤ 提示與回饋</b><small>答對、答錯、提示按鈕</small></div>
    <div style="--c:var(--ink)"><b>⑥ 外觀與限制</b><small>大按鈕、不計時、可關聲音</small></div>
  </div>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:18px">
    <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="bad" style="font-size:17px"><b>不夠清楚</b>　「幫我做一個教自閉症小孩的遊戲。」<br>→ AI 會做出有計時、有扣分、很花俏的遊戲。</div>
''' + note("blue", "不知道怎麼寫", "最後加一句：「開始做之前，先問我 5 個你需要知道的問題。」") + '''
    </div>
''' + prompt("公版指令・六要素，把（　）填好再貼", "請用 Canvas 做一個平板上玩的教學小遊戲網頁「（遊戲名稱）」。①使用者：（年齡、能力）的兒童，由老師（一對一／小組）陪著玩。②目標：（要練的一件事）。③題目：（列出 5–8 個題目），圖片用我上傳的圖，不要用表情符號。④分三關，每關 5 題：第 1 關（最簡單的做法）；第 2 關（只改一個旋鈕）；第 3 關（再改一個旋鈕）。⑤答對：星星加一句「答對了」；答錯：不扣分，錯的選項變淡，可以再選；有「再聽一次」和「給我提示」按鈕。⑥外觀：米白底、大圖大按鈕、不閃爍、不計時、可以關聲音、每關有「完成了」畫面；右上角加「老師設定」，可以調每關幾題、選項數量、答錯幾次後亮出答案；幾乎全對時自動進下一關。繁體中文。") + '''
  </div>'''))

S.append(stepper("amber", "第三段　路線 A　實作：Gemini Canvas", "路線 A 實作：Gemini Canvas 六個步驟", "Gemini Canvas：貼上指令，兩分鐘做出 App", [
    ("img/gem2/menu.jpg", "輸入框左邊的＋ → 更多工具 → Canvas", "按 ＋ → 更多工具 → Canvas", "用 Google 帳號登入 gemini.google.com。輸入框下方出現「Canvas」就對了。"),
    ("img/gem2/prompt.jpg", "先放上 Gemini 生的圖卡表，再貼六要素指令（毛毛蟲吃水果）", "放上圖卡表，貼上指令", "按 ＋ → 上傳檔案，放你生好的圖卡表，再貼公版指令。"),
    ("img/gem2/preview.jpg", "寫完直接顯示預覽；上方有「程式碼／預覽／匯出／分享」", "等它寫完，看預覽", "大約 1–2 分鐘。圖沒出現？請它「改成從網址載入圖片」或按畫面上的選擇檔案。"),
    ("img/gem2/question.jpg", "第 2 關：毛毛蟲想吃「橘子」，3 選 1", "自己玩一次，逐題檢查", "三關都玩。用孩子的眼睛看：知道要點哪裡嗎？有計時、太花俏的，請它拿掉。"),
    ("img/gem2/correct.jpg", "答對：一顆星星加一句「答對了」", "檢查答對、答錯的回饋", "太刺激就說「答對只要一顆星星和一句話」。"),
    ("img/gem2/teacher.jpg", "老師設定：題數、選項數量、答錯幾次後亮出答案、自動進下一關", "打開「老師設定」調難度", "指令有寫，它就會做出來。依孩子當天的狀況調。"),
], f'<div class="noterow" style="--k:2">{qrbtn("https://gemini.google.com/", "gemini", "Gemini", "gemini.google.com")}{qrbtn("https://chatgpt.com/", "chatgpt", "ChatGPT", "備案：一樣貼上指令")}</div>'))

S.append(slide("追問修改：一次改一件事", "mag", "第三段　路線 A　追問修改", "第一版一定不完美：一次請它改一件事",
'''  <div class="cols labbig" style="--n:2;gap:20px">
''' + prompt("太刺激", "請修改：拿掉計時和分數，答對只顯示一顆星星和「答對了」，不要彩帶和閃爍。其他地方不要改。") +
prompt("太難或太簡單", "第 2 關改成先 2 選 1，連續答對 3 題才變成 3 選 1。其他地方不要改。") +
prompt("加上提示階層", "第 2 關答錯一次後，正確答案的外框變成藍色；再錯一次，朗讀「是這一個」並讓正確答案輕輕放大。") +
prompt("換成孩子喜歡的主題", "題目全部換成交通工具：公車、火車、飛機、摩托車、腳踏車、船、救護車。玩法和三關都不變。") +
prompt("讓老師好操作", "加一個老師用的小選單：可以選從第幾關開始、每關幾題（3／5／10）、開關聲音。") +
prompt("看不懂它做了什麼", "請用三句話告訴我這一版改了什麼，還有我應該檢查哪些地方。") + '''
  </div>'''))

S.append(slide("自閉症友善的 App 設計清單", "mag", "第三段　路線 A　檢查設計", "做好之後，用孩子的眼睛檢查這六件事",
'''  <div class="cols" style="--n:2;gap:20px">
    <ul class="check">
      <li><label><input type="checkbox" id="d1"><span><b>畫面乾淨</b><br><small class="muted">一個畫面只做一件事，沒有會動的裝飾。</small></span></label></li>
      <li><label><input type="checkbox" id="d2"><span><b>不計時、不扣分</b><br><small class="muted">答錯可以再選，沒有倒數的壓力。</small></span></label></li>
      <li><label><input type="checkbox" id="d3"><span><b>聲音可以關，沒有突然的大聲</b><br><small class="muted">音效短、音量固定。</small></span></label></li>
    </ul>
    <ul class="check">
      <li><label><input type="checkbox" id="d4"><span><b>看得到進度和結束</b><br><small class="muted">「第 2 題，共 5 題」；有清楚的「完成了」。</small></span></label></li>
      <li><label><input type="checkbox" id="d5"><span><b>每一題的版面都一樣</b><br><small class="muted">按鈕位置固定，變難時只有題目變。</small></span></label></li>
      <li><label><input type="checkbox" id="d6"><span><b>按鈕夠大，點錯不會跳走</b><br><small class="muted">沒有廣告、沒有連到別的網頁的連結。</small></span></label></li>
    </ul>
  </div>
''' + note("blue", "最後一關檢查", "請一位同學當孩子玩一次，你不說話只觀察：他在哪裡停下來？那裡就是要改的地方。")))

S.append(slide("圖片和聲音從哪裡來", "green", "第三段　路線 A　素材", "圖片和聲音：圖用生的，聲音用朗讀",
'''  <div class="can">
    <div class="box" style="--c:var(--amber)"><h3>① 用 Gemini 生圖</h3><p>一次生一張 9 格的物件圖卡表，畫風一致，再上傳給 Canvas。</p><p class="eg">五個示範 App 都用這個做法。</p></div>
    <div class="box" style="--c:var(--blue)"><h3>② 文字先頂著</h3><p>圖還沒好，先請它用大字當選項，確認玩法對了再換圖。</p><p class="eg">不要用表情符號：每台平板長得不一樣。</p></div>
    <div class="box" style="--c:var(--green)"><h3>③ 自己拍的教具照片</h3><p>拍你做的教具、教室裡的實物。Canvas 可以附上圖片請它放進去。</p><p class="eg">只拍物品，不拍孩子。</p></div>
    <div class="box" style="--c:var(--mag)"><h3>④ 語音朗讀</h3><p>指令寫「用瀏覽器的語音朗讀題目，語言 zh-TW，速度慢一點」。</p><p class="eg">各台平板的聲音不太一樣，上課前先試。</p></div>
  </div>
''' + note("amber", "實測經驗", "請 Gemini Canvas 在遊戲裡「自動生成圖片」常常失敗，會變成它自己畫的簡圖。<b>需要好看的圖，先另外做好再上傳。</b>")))

S.append(stepper("mag", "第三段　路線 A　發布：分享連結", "發布：分享連結", "做好的 App 發布成連結：平板、手機打開就能用", [
    ("img/gem2/preview.jpg", "Canvas 右上角：程式碼／預覽、匯出、分享（方框加箭頭）", "按 Canvas 右上角的「分享」", "在預覽畫面上方，「匯出」右邊的圖示。"),
    ("img/gem2/share.jpg", "按下去就產生公開連結，可以直接複製", "複製連結", "出現 share.gemini.google 開頭的連結，貼到自己的 LINE 記事本或教案檔裡。"),
    ("img/gem2/warn.jpg", "第一次打開：Gemini 會先提醒「這個應用程式是由他人打造」", "打開連結，先按「繼續」", "這是 Google 的安全提醒。家長第一次打開也會看到，先跟他們說一聲。"),
    ("img/gem2/shared.jpg", "按繼續後就能玩。實測：從外部網址載入的圖，在分享版出不來", "用平板打開，檢查圖片", "分享前一定要用另一台裝置打開看。圖出不來，改用「任務」做（下一段）。"),
], note("mag", "發布前想一想", "拿到連結的人都能打開。<b>題目裡不要有孩子的姓名、照片、協會的內部資料。</b>不想分享了，到 Gemini「設定 → 你的公開連結」刪除。")))

S.append(slide("上架兩種方式：Gemini 分享連結、GitHub", "mag", "第三段　上架　怎麼選", "App 要給別人用，有兩種上架方式",
table(["", "Gemini 分享連結", "GitHub Pages"], [
    ["怎麼做", "Canvas 右上角按「分享」，10 秒", "開一個倉庫，上傳檔案，打開 Pages，約 5 分鐘"],
    ["網址", "share.gemini.google/一串亂碼", "<b>你的帳號.github.io/你取的名字</b>"],
    ["打開時", "先跳「由他人打造」提醒，要按繼續", "直接打開，像一般網站"],
    ["之後要改", "回 Gemini 改，再分享一次", "上傳新檔蓋掉，<b>網址不變</b>"],
    ["適合", "先給同學、督導試玩", "要長期用、印成 QR 貼在教具上"],
], colors=["ink", "ink", "ink", "ink", "ink"]) + note("mag", "兩種都是公開的", "拿到網址的人都能打開。<b>不放孩子的姓名、照片、協會內部資料。</b>")))

S.append(stepper("mag", "第三段　上架　GitHub 手動上架", "上架到 GitHub：五個步驟", "上架到 GitHub：下載檔案、開倉庫、上傳、打開 Pages", [
    ("img/gem2/preview.jpg", "Canvas 右上角「匯出」→ 下載，得到一個 .html 檔", "從 Canvas 下載程式檔", "按「匯出」下載。把檔名改成 index.html（很重要，見第 4 步）。"),
    ("img/gh/new.jpg", "github.com/new：只要填名字，選 Public", "開一個新倉庫", "登入 github.com，右上角＋ → New repository。名字用英文小寫和連字號，選 Public，按最下面 Create。"),
    ("img/gh/repo.jpg", "倉庫頁：Add file → Upload files", "按 Add file → Upload files", "倉庫就是放這個 App 的資料夾。"),
    ("img/gh/upload.jpg", "把 index.html 拖進來，按下面綠色的 Commit changes", "把檔案拖進去，按 Commit", "實測：檔名不是 index.html，網址打開會是 404，要在網址後面加檔名才看得到。"),
    ("img/gh/pages.jpg", "Settings → Pages：Branch 選 main、/(root)，按 Save；一兩分鐘後上方出現網址", "Settings → Pages，選 main，按 Save", "等一兩分鐘重新整理，出現「Your site is live at…」，那就是你的 App 網址。"),
], note("mag", "之後要更新", "同一個倉庫再上傳一次同名檔案，會直接蓋掉。網址不變，印好的 QR 不用重印。")))

S.append(stepper("mag", "第三段　上架　AI 代理人", "上架到 GitHub：請 AI 代理人透過 Chrome 幫你做", "不想自己按：請 AI 透過你的 Chrome 上架", [
    ("img/gh/ext-install.jpg", "Claude 的安裝頁 claude.com/chrome，按 Add to Chrome（付費方案才有）；ChatGPT 到 Chrome 線上應用程式商店搜尋安裝", "在 Chrome 安裝 AI 的擴充功能", "ChatGPT 或 Claude 擇一。裝好後 Chrome 右上角會多一個圖示。"),
    ("img/gh/repo.jpg", "先自己打開 github.com 確認右上角有頭像，代表已經登入", "Chrome 先登入 GitHub", "只要登入一次。密碼、驗證碼自己打，不交給 AI。"),
    ("img/gh/ai-working.jpg", "上：右上角的擴充功能圖示；中：Chrome 提示 AI 正在操作；下：AI 自己打開開倉庫的頁面，填好名字", "跟 AI 說「透過 Chrome 瀏覽器」上架", "你的 Chrome 已經登入，AI 不用再登入。AI 自己內建的瀏覽器沒有你的登入，常卡在登入畫面。"),
    ("img/gh/ai-confirm.jpg", "按下綠色 Create repository 之前：確認是 Public、名字正確", "按「建立」前，自己看一眼", "倉庫名字對不對、檔案裡有沒有個案資料。"),
    ("img/gh/pages.jpg", "AI 打開 Pages 後回報網址；自己點進去確認畫面正常", "拿到網址，自己打開檢查", "出現「Your site is live at…」就完成。用手機或平板再開一次。"),
], prompt("公版指令・請 AI 上架，把（　）填好再貼", "請透過我的 Chrome 瀏覽器，把這個 index.html 上架到我的 GitHub：開一個公開的新倉庫，名字叫（　　　），上傳檔案，打開 GitHub Pages（main 分支、根目錄）。完成後給我網址，並打開確認畫面正常。每一步要按下確定之前，先讓我看一下。")))

S.append(slide("路線 B：教案知識庫，下載程式檔請 AI 改", "green", "第三段　路線 B　改別人做好的", "教案知識庫：找到喜歡的教案，下載程式檔請 AI 改成你的",
f'''  <div class="embed">
    <iframe src="{GH}lesson-kb/" title="教案知識庫" loading="lazy"></iframe>
    <aside>
      {qrbtn(GH + "lesson-kb/", "lesson-kb", "開啟教案知識庫", "臉書教案整理，可搜尋、篩選")}
      <ol class="ol" style="font-size:17px;gap:9px">
        <li>搜尋「配對」「貼紙」「剪刀」「感覺」，或篩選對象「兒童」</li>
        <li>卡片上按<b>「下載程式檔，改成我的版本」</b></li>
        <li>把檔案上傳給 Gemini 或 ChatGPT，說要改什麼</li>
      </ol>
      {prompt("指令・改成我的版本", "這是一個教案網頁的程式檔。請保留玩法和版面，把題目換成（交通工具 8 種），字再大一點，拿掉計時。改好後給我完整的檔案。")}
    </aside>
  </div>'''))

# ───────── 升級：Gemini 生圖做有質感的圖卡
S.append(slide("升級：用 Gemini 生圖，做出有質感的教材", "amber", "第三段　升級　Gemini 生圖", "示範 App 的圖都是 Gemini 生的：物件一張表，角色一隻熊",
'''  <div class="vs">
    <div class="box" style="--c:var(--blue)"><h3>物件圖卡表</h3><img src="img/ex/obj-sheet.jpg" alt="用 Gemini 生的 9 格物件圖卡表：水果、毛毛蟲、蝴蝶"><p>一次生 9 格，切開就是 9 張圖。<b>五個示範 App 共用了 6 張表、51 個物件。</b></p></div>
    <div class="box" style="--c:var(--amber)"><h3>同一隻角色</h3><img src="img/ex/card-emotion.jpg" alt="用 Gemini 生的小熊表情圖卡做成的 App 畫面"><p>同一隻小熊貫穿表情、動作、故事、情境圖。<b>印出來是手作圖卡，放進 App 是同一套圖。</b></p></div>
  </div>
''' + prompt("公版指令・物件圖卡表，把（　）填好再貼", "請生成一張圖片：正方形 1:1，純白背景，3 欄 3 列共 9 格的物件圖卡表，每格一樣大、格與格之間留寬的白色間隔，不要畫格線或外框。兒童繪本風，蠟筆加水彩、線條圓潤、顏色柔和飽滿。每一格正中央只畫一個物件，大小一致、完整不被切到。由左到右、由上到下依序是：（寫 9 個物件，例如：一顆紅蘋果、一根黃香蕉…）。圖上不要有任何文字、數字或標籤。")))

S.append(stepper("amber", "第三段　升級　Gemini 生圖　實機步驟", "Gemini 生圖四個步驟", "Gemini 生圖：打指令、等一兩分鐘、下載、同一隻角色接著生", [
    ("img/gem/shot-prompt.jpg", "在 Gemini 的輸入框貼上指令（這是第三張「六個日常動作」的指令）", "貼上生圖指令", "打開 gemini.google.com，直接把指令貼進輸入框送出，不用另外選工具。"),
    ("img/gem/shot-result.jpg", "40 秒到 2 分鐘，一張分好格的圖就出來了", "等 40 秒到 2 分鐘", "格子多、指令長時會久一點，看到「思考中」是正常的。上一張還沒生完就送下一句，常常會沒送出去。"),
    ("img/gem/shot-menu.jpg", "滑鼠移到圖上，右上角「⋯」→ 下載", "圖片右上角 ⋯ → 下載", "下載的是大圖（這次是 2688×1512），印 A4 也清楚。"),
    ("img/gem/plant.jpg", "接著說「同一隻小熊、同樣的畫風」，就生出同一個角色的故事卡", "同一隻角色接著生", "同一個對話：開頭寫「同一隻小熊、同樣的畫風」。換新對話：先上傳下一頁的<b>角色設定表</b>，說「照這張的角色」。"),
], note("amber", "先生好一兩張備用", "生圖有每日張數上限，帳號方案不同、上限也不同。<b>上課前先生好一兩張，現場網路慢也不怕。</b>")))

S.append(slide("先做角色設定表：換對話也是同一隻", "amber", "第三段　升級　Gemini 生圖　定角色", "先做一張角色設定表：以後換對話、換天生圖，都是同一隻小熊",
'''  <div class="cols pfill ptop" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:22px">
''' + prompt("角色設定表的指令（只要做一次）", "請生成一張圖片：兒童繪本角色設定表（character reference sheet），純白背景，橫式 16:9。主角是一隻圓臉棕色小熊，淺米色口鼻、圓耳朵、粉紅腮紅，穿素面黃色短袖上衣，沒有褲子和鞋子，身高約 3 個頭身。畫面由左到右排成一列：正面全身站姿、側面全身站姿、背面全身站姿、正面半身微笑特寫。四個姿勢大小一致、彼此分開、不重疊。畫風：溫暖的蠟筆加水彩繪本風，線條圓潤、輪廓用深棕色細線、顏色柔和低彩度，不要陰影過重。畫面右下方放一排 5 個圓形色票：棕色、米色、黃色、粉紅、深棕。圖上不要任何文字、數字、箭頭或外框。") + '''
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0;justify-content:space-between">
''' + note("amber", "為什麼要先做這張", "換一個對話，角色就會變。<b>設定表就是這隻小熊的「身分證」。</b>") +
note("blue", "以後每次怎麼用", "① 開新對話，上傳設定表 ② 開頭寫「照這張設定表的同一隻小熊」 ③ 再貼上角色描述。") +
note("green", "實測", "在 Gemini 約 40 秒生成，一次成功。") + '''
    </div>
  </div>'''))

S.append(slide("生圖指令五要素", "amber", "第三段　升級　Gemini 生圖　下指令", "生圖指令五要素：照這五格填，圖卡就會整齊好切",
'''  <div class="five">
    <div style="--c:var(--blue)"><b>① 格式</b><small>幾欄幾列、每格一樣大、留白間隔</small></div>
    <div style="--c:var(--amber)"><b>② 主角</b><small>同一隻、穿什麼；不用知名卡通角色</small></div>
    <div style="--c:var(--green)"><b>③ 畫風</b><small>蠟筆加水彩繪本風、線條圓潤、顏色柔和</small></div>
    <div style="--c:var(--mag)"><b>④ 每格內容</b><small>一格一個動作，<b>兩格的差別一眼看得出來</b></small></div>
    <div style="--c:var(--ink)"><b>⑤ 不要的＋比例</b><small>不要文字、數字、外框；橫式 16:9</small></div>
  </div>
  <div class="cols pfill" style="--n:2;gap:18px">
''' + prompt("空白範本：把（ ）換掉", "請生成一張圖片：（3 欄 2 列共 6 格）的圖卡表，每一格一樣大，格與格之間留白色間隔，純白背景。主角是（同一隻…的角色，穿…），（蠟筆加水彩繪本風），線條圓潤、顏色柔和。每一格的鏡頭距離、角色大小、背景位置都一樣，只有（表情／動作／步驟）不同，相鄰兩格的差別要一眼看得出來：第 1 格（ ），第 2 格（ ），第 3 格（ ），第 4 格（ ），第 5 格（ ），第 6 格（ ）。圖上不要任何文字、數字或外框。（6 格：橫式 16:9／4 格：正方形 1:1）。") + prompt("實際用的指令：小熊的六種表情", "請生成一張圖片：3 欄 2 列共 6 格的圖卡表，每一格一樣大，格與格之間留白色間隔，純白背景。主角是同一隻圓臉棕色小熊，穿黃色上衣，溫暖的蠟筆加水彩繪本風，線條圓潤、顏色柔和。六格依序是這隻小熊的六種表情，都是半身像、表情清楚：第 1 格開心大笑，第 2 格難過流眼淚，第 3 格生氣皺眉，第 4 格害怕發抖，第 5 格驚訝張大嘴，第 6 格想睡打哈欠。圖上不要任何文字、數字或外框。橫式 16:9。") + '''
  </div>'''))

S.append(slide("一張大圖出好幾格：五張成品", "amber", "第三段　升級　Gemini 生圖　成品", "一次生一張分格大圖，角色和畫風自然一致；五張圖做出五種教案",
'''  <div class="gal" style="--n:3">
    <figure><img src="img/gem/emotion.jpg" alt="小熊六種表情的分格圖"><figcaption><b>表情卡</b>開心、難過、生氣、害怕、驚訝、想睡覺</figcaption></figure>
    <figure><img src="img/gem/action.jpg" alt="小熊六個日常動作的分格圖"><figcaption><b>動作卡</b>吃蘋果、喝水、洗手、刷牙、睡覺、看書</figcaption></figure>
    <figure><img src="img/gem/plant.jpg" alt="小熊種花四格故事"><figcaption><b>故事順序卡</b>放種子、澆水、發芽、開花</figcaption></figure>
    <figure><img src="img/gem/wash.jpg" alt="洗手四步驟分格圖"><figcaption><b>生活流程卡</b>弄濕、搓泡泡、沖乾淨、擦乾</figcaption></figure>
    <figure><img src="img/gem/park.jpg" alt="公園情境圖"><figcaption><b>情境圖</b>五個角色各做一件事，看圖說話</figcaption></figure>
    <div class="gnote">''' + note("amber", "為什麼一次生一整張", "一格一格分開生，角色每次都會長得不太一樣。<b>同一張圖裡的每一格，天生就是同一隻。</b>") +
note("blue", "切圖不用修圖軟體", "後面的「圖卡工坊」會自動照格子切。手機相簿的裁切也可以。") + "</div>\n  </div>"))

S.append(slide("五種圖卡，五種教案設計", "amber", "第三段　升級　教案設計", "五種圖卡對上語言目標：每一種都有三關，也都能印出來變回手作",
table(["圖卡", "語言目標", "第 1 關", "第 2 關", "第 3 關", "印出來的手作玩法"], [
    ["表情卡", "情緒詞彙、說出感受", "找一樣的表情", "聽「哪一張是生氣」", "看圖說出情緒", "配對繪本裡角色的心情；今天的心情板"],
    ["動作卡", "動詞、「誰在做什麼」", "找一樣的動作", "聽指令找圖", "看圖說出動作", "比手畫腳；抽卡做動作"],
    ["故事順序卡", "先後順序、敘事", "接下來是哪一張", "四張排順序", "用「一開始、然後、最後」說故事", "剪開排在絨布板；搭配真的種豆子"],
    ["生活流程卡", "步驟、生活自理", "接下來是哪一步", "四步驟排順序", "邊做邊說", "護貝貼在洗手台旁當視覺提示"],
    ["情境圖", "名詞、誰＋動作、WH 問句", "「小兔子在哪裡」", "「誰在盪鞦韆」", "開放問句，看圖說一說", "印 A3 當大掛圖；貼磁鐵角色"],
], cls="adj sm", colors=["amber", "blue", "green", "mag", "sky"]) +
note("amber", "三關怎麼分", "都是同一個邏輯：<b>先辨識（找一樣）→ 再理解（聽指令）→ 最後表達（說出來）</b>。第 3 關由大人按「說出來了」，App 不判斷孩子說得對不對。")))

S.append(embed("圖卡教案：小熊的心情", "amber", "第三段　升級　圖卡教案①　情緒詞彙", "小熊的心情：找一樣、聽指令、看圖說出來", "cards/index.html?set=emotion", "card-emotion",
    ["<b>第 1 關</b>　上面有範例，2 選 1", "<b>第 2 關</b>　聽「哪一張是害怕」，3 選 1", "<b>第 3 關</b>　孩子說，大人按「說出來了」"],
    note("amber", "帶的時候", "答對後多問一句：「小熊為什麼害怕？」「你什麼時候也會這樣？」"), "開新分頁玩"))
S.append(embed("圖卡教案：小熊種花", "amber", "第三段　升級　圖卡教案②　故事順序", "小熊種花：接下來是哪一張、排順序、看圖說故事", "cards/index.html?set=plant", "card-plant",
    ["<b>第 1 關</b>　前面排好，選下一張", "<b>第 2 關</b>　四張自己排，有提示鈕", "<b>第 3 關</b>　「一開始…然後…最後…」"],
    prompt("這張圖的指令", "同一隻小熊、同樣的畫風，再生成一張圖片：2 欄 2 列共 4 格，每格一樣大、格與格之間留白色間隔、純白背景。四格是一個有先後順序的小故事，全身、每格只有一個動作、背景簡單：第 1 格小熊把一顆種子放進花盆的土裡，第 2 格小熊拿藍色澆水壺幫花盆澆水，第 3 格花盆長出綠色小芽、小熊蹲著看，第 4 格花盆開出一朵大紅花、小熊開心舉高雙手。圖上不要任何文字、數字、箭頭或外框。橫式 16:9。"), "開新分頁玩"))
S.append(embed("圖卡教案：公園裡有誰", "amber", "第三段　升級　圖卡教案③　看圖說話", "公園裡有誰：點圖上的角色回答，從名詞問到「誰在做什麼」", "cards/index.html?set=park", "card-park",
    ["<b>第 1 關</b>　「小兔子在哪裡？」", "<b>第 2 關</b>　「誰在盪鞦韆？」", "<b>第 3 關</b>　開放問句，孩子說"],
    prompt("這張圖的指令", "同樣的畫風，再生成一張圖片：這次不要分格，是一整張公園的情境圖，給孩子看圖說話用。畫面裡有五個角色各做一件事，彼此分開、不重疊、都看得清楚：穿黃色上衣的棕色小熊在溜滑梯，白色小兔子在盪鞦韆，橘色小貓在沙坑用鏟子堆沙，灰色小象坐在長椅上吃三明治，黃色小鴨在池塘裡游泳。背景有一棵大樹、藍天和太陽，整體乾淨不雜亂。圖上不要任何文字或數字。橫式 16:9。"), "開新分頁玩"))
S.append(slide("圖卡教案：小熊在做什麼、洗手四步驟", "amber", "第三段　升級　圖卡教案④⑤　動詞與生活流程", "另外兩組也能直接玩：動作卡練動詞，洗手卡練生活流程",
'''  <div class="pair">
    <div class="box" style="--c:var(--blue)"><h3>④ 小熊在做什麼（動作卡）</h3><img src="img/gem/action.jpg" alt="小熊六個日常動作的分格圖">
      <div class="row2">''' + qrbtn(DECK + "cards/index.html?set=action", "card-action", "開新分頁玩", "手機掃 QR，或點這裡") + '''<ol class="ol"><li><b>第 1 關</b>　找一樣的動作</li><li><b>第 2 關</b>　聽「誰在刷牙」</li><li><b>第 3 關</b>　看圖說出動作</li></ol></div></div>
    <div class="box" style="--c:var(--mag)"><h3>⑤ 洗手四步驟（生活流程卡）</h3><img src="img/gem/wash.jpg" alt="洗手四步驟分格圖">
      <div class="row2">''' + qrbtn(DECK + "cards/index.html?set=wash", "card-wash", "開新分頁玩", "手機掃 QR，或點這裡") + '''<ol class="ol"><li><b>第 1 關</b>　接下來是哪一步</li><li><b>第 2 關</b>　四步驟排順序</li><li><b>第 3 關</b>　邊做邊說</li></ol></div></div>
  </div>
''' + note("amber", "拿來挑毛病", "這兩張刻意保留沒修：動作卡有半身也有全身、洗手卡的踏凳時有時無、第 1 和第 3 格很像。<b>對照後面的檢查清單，你會怎麼改指令？</b>")))
S.append(embed("圖卡工坊：做我的圖卡", "amber", '第三段　升級　自己做<span class="time">動手</span>', "圖卡工坊：上傳你生的圖，自動切格、取名字，馬上有三關", "cards/index.html?make=1", "card-make",
    ["上傳 Gemini 生的分格圖", "選幾欄幾列、詞彙卡或順序卡", "幫每張取名字，按「存起來，開始玩」", "回首頁可以<b>列印圖卡</b>、<b>下載成 App 檔</b>"],
    note("green", "圖不會離開你的裝置", "切圖和儲存都在瀏覽器裡完成，不會上傳。下載的 App 檔可以傳到協會的平板打開。"), "開圖卡工坊", "手機、平板、電腦都能用"))

S.append(slide("生圖之後，先檢查這六件事", "amber", "第三段　升級　Gemini 生圖　檢查", "AI 生的圖很漂亮，但帶到孩子面前之前，先檢查這六件事",
'''  <div class="cols ptop check6" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:22px">
    <ul class="check">
      <li><label><input type="checkbox" id="g1"><span><b>數量和細節對不對</b><br><small class="muted">手指、顏色、物品有沒有畫錯。</small></span></label></li>
      <li><label><input type="checkbox" id="g2"><span><b>相鄰兩格分得出來嗎</b><br><small class="muted">只看這一格，說得出是哪一張嗎？</small></span></label></li>
      <li><label><input type="checkbox" id="g6"><span><b>鏡頭和背景一致嗎</b><br><small class="muted">順序卡只能有「步驟」在變。</small></span></label></li>
      <li><label><input type="checkbox" id="g3"><span><b>有沒有亂碼文字或多餘的東西</b><br><small class="muted">指令一律寫「不要任何文字」。</small></span></label></li>
      <li><label><input type="checkbox" id="g4"><span><b>是不是孩子生活裡看得到的樣子</b><br><small class="muted">洗手台、餐具、食物是孩子熟悉的嗎？</small></span></label></li>
      <li><label><input type="checkbox" id="g5"><span><b>沒有用到別人的角色或孩子的照片</b><br><small class="muted">不用知名卡通角色、不上傳孩子的照片。</small></span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + prompt("兩格太像時，只重畫那一格", "其他三格不要動，只重畫第 3 格：小熊滿是白色泡泡的雙手放在水流下，一大團泡泡正被沖掉、沿著水流掉進水槽。第 1 格的手上完全不要有白色泡泡。") +
prompt("洗手四步驟的指令（改良版）", "照角色設定表的同一隻小熊、同樣的畫風，再生成一張圖片：2 欄 2 列共 4 格，每格一樣大、格與格之間留白色間隔、純白背景，正方形 1:1。四格的鏡頭、小熊大小、洗手台位置完全一樣：小熊都站在同一個木頭小踏凳上，只有手部動作和道具不同，手部畫大、畫清楚。第 1 格水龍頭流出水，雙手伸進水中弄濕，手上沒有泡泡；第 2 格水龍頭關著，雙手搓出很多白色泡泡，旁邊有一塊黃色肥皂；第 3 格水龍頭流出水，一大團泡泡從手上被沖掉、往下流；第 4 格水龍頭關著，用藍色毛巾擦乾雙手。圖上不要任何文字、數字、箭頭或外框。") + '''
    </div>
  </div>'''))

S.append(slide("教案知識庫範例：圖卡變桌遊", "amber", "第三段　延伸範例　教案知識庫", "Gemini 生好的圖卡，還能放進這些生成器，印出來變桌遊",
'<div class="exgrid" style="--m:3">' + "".join(exa(*i) for i in [
    ("kb-dobgenerator", "https://mattsue1003.github.io/dobgenerator/", "九宮格配對卡牌生成器", "上傳自己的圖，每兩張只有一個相同"),
    ("kb-pictureslot", "https://mattsue1003.github.io/pictureslot/", "歡樂配對拉霸機", "上傳圖片生成牌卡，拉霸出哪張就找哪張"),
    ("kb-dog-cat-boardgame", "https://mattsue1003.github.io/dog-cat-boardgame/", "毛孩對對碰桌遊", "兩張一樣時說出名稱：配對＋命名"),
    ("kb-bug-guess", "https://mattsue1003.github.io/bug-guess/", "台灣昆蟲朋友互動教案", "線上猜昆蟲，附可列印圖卡玩法"),
    ("kb-protected-species", "https://mattsue1003.github.io/protected-species/", "守護台灣動物看圖猜一猜", "看圖自由猜或三選一，附 20 張圖卡"),
    ("kb-colorshapebackboradgame", "https://mattsue1003.github.io/colorshapebackboradgame/", "圖案接龍桌遊生成器", "不用識字，練輪流和配對"),
]) + "</div>" +
note("amber", "帶自閉症孩子時", "拉霸機、九宮格原本是搶快的遊戲：<b>改成輪流、不計分、不計時</b>，就是配對和命名的練習。")))

S.append(slide("圖卡遊戲：配對、分類、排序、線索", "blue", "第三段　圖卡遊戲　七個網頁", "同一批圖卡，做出七個遊戲：每個都能平板玩、也能印 A4",
'<div class="exgrid" style="--m:4;flex:1">' + "".join(exa(*i) for i in [
    ("game-match", DECK + "games/match.html", "配對", "找一樣 → 找同類 → 找有關係"),
    ("game-sort", DECK + "games/sort.html", "分類", "看背景 → 看類別 → 聽線索"),
    ("game-order", DECK + "games/order.html", "排序", "大小 → 數量 → 真實大小、生活順序"),
    ("game-sudoku", DECK + "games/sudoku.html", "圖片數獨", "2×2 → 3×3 → 4×4"),
    ("game-bingo", DECK + "games/bingo.html", "圖卡賓果", "印 A4 賓果卡＋平板抽題"),
    ("game-pairs", DECK + "games/pairs.html", "配對牌卡生成器", "上傳 10 張 → 20 或 30 張牌"),
    ("game-puzzle", DECK + "games/puzzle.html", "直線拼圖生成器", "上傳圖片 → 直切、橫切、格子"),
]) + '<div class="box" style="--c:var(--blue);justify-content:center"><b style="font-size:19px">圖從哪裡來？</b><span style="font-size:15px;line-height:1.6">' + A("https://mattsue1003.github.io/bingo-studio/", "賓果工作室") + ' 的 327 張圖，13 個主題。後兩個可以上傳自己的照片，圖只留在這台裝置。</span></div></div>' +
note("blue", "四種認知玩法", "<b>配對</b>（找一樣、找相關）、<b>組合</b>（分類）、<b>排序</b>（大小、數量、順序）、<b>線索</b>（兩隻腳、會飛、紅色的水果）。每個遊戲都是三關，第 1 關到第 3 關只轉一個旋鈕。")))
S.append(embed('圖卡遊戲：配對', "blue", "第三段　圖卡遊戲", '配對：一模一樣 → 同一類 → 有關係', 'games/match.html', 'game-match',
    ['<b>第 1 關</b>\u3000找一模一樣的（2 選 1 → 3 選 1）', '<b>第 2 關</b>\u3000找同一類：小豬跟誰都是動物', '<b>第 3 關</b>\u3000找有關係的：下雨＋雨傘、兔子＋紅蘿蔔', '<b>印 A4</b>\u3000翻牌配對卡，附老師用的說法'],
    prompt("做出這個遊戲的指令", '用 Canvas 做平板配對遊戲：上方一張目標圖，下方 2–3 張選項。第 1 關找一模一樣的；第 2 關找同一類（都是動物）；第 3 關找有關係的（下雨和雨傘），答對時說出關係句。每關 5 題，答錯的選項變淡，不扣分、不計時、可關聲音。圖片用這個網址：https://mattsue1003.github.io/bingo-studio/img/animals-01.webp（編號 01–28）。繁體中文。')))
S.append(embed('圖卡遊戲：分類', "blue", "第三段　圖卡遊戲", '分類：先看背景，再看類別，最後聽線索', 'games/sort.html', 'game-sort',
    ['<b>第 1 關</b>\u3000看背景顏色分：紅色背景／綠色背景', '<b>第 2 關</b>\u3000看類別分：動物、蔬果、交通工具', '<b>第 3 關</b>\u3000聽線索分：兩隻腳／四隻腳', '<b>老師可換</b>\u300011 種規則：會飛、紅色的水果、圓形、愛心…'],
    prompt("做出這個遊戲的指令", '用 Canvas 做平板分類遊戲：畫面中間一張圖卡，下方 2–3 個籃子，孩子點正確的籃子。第 1 關圖卡有紅或綠的背景，照背景分；第 2 關照類別分（動物、蔬果、交通工具）；第 3 關照線索分（兩隻腳、四隻腳）。每關 6 題，答錯的籃子變淡可再選，不扣分、不計時。繁體中文。')))
S.append(embed('圖卡遊戲：排序', "blue", "第三段　圖卡遊戲", '排序：從看得到的大小，到要想一想的順序', 'games/order.html', 'game-order',
    ['<b>第 1 關</b>\u3000同一張圖放大縮小，從小排到大', '<b>第 2 關</b>\u3000數量從少排到多', '<b>第 3 關</b>\u3000真實大小（蝸牛 &lt; 鴨子 &lt; 獅子）或生活順序（起床 → 刷牙 → 吃早餐）', '<b>印 A4</b>\u3000一頁三題，剪下來排'],
    prompt("做出這個遊戲的指令", '用 Canvas 做平板排序遊戲：上方有 3–4 個編號空格，下方是打亂的圖卡，孩子依序點，點對的圖會放進空格。第 1 關同一張圖不同大小；第 2 關同一張圖不同數量；第 3 關排生活順序（起床、刷牙、吃早餐、整理書包）。點錯只提示「找更小的」，不扣分、不計時。繁體中文。')))
S.append(embed('圖卡遊戲：圖片數獨', "blue", "第三段　圖卡遊戲", '圖片數獨：每一橫排、每一直排都不能一樣', 'games/sudoku.html', 'game-sudoku',
    ['<b>第 1 關</b>\u30002×2，只空 1–2 格', '<b>第 2 關</b>\u30003×3，空 3–4 格', '<b>第 3 關</b>\u30004×4，加上「2×2 小方塊也不能一樣」', '<b>填錯時</b>\u3000說出原因：「這一排已經有企鵝了」'],
    prompt("做出這個遊戲的指令", '用 Canvas 做平板圖片數獨：用動物圖片代替數字。先點空格，再點下方的圖填進去。第 1 關 2×2、第 2 關 3×3、第 3 關 4×4。填錯時不扣分，直接說原因，例如「這一排已經有企鵝了」。另外做一個「印 A4」模式，一頁兩題，下方附要剪下來填的圖。繁體中文。')))
S.append(embed('圖卡遊戲：圖卡賓果', "blue", "第三段　圖卡遊戲", '圖卡賓果：印給每個學生，上課用平板抽', 'games/bingo.html', 'game-bingo',
    ['<b>印 A4</b>\u30003×3、4×4、5×5，每張都不一樣，附抽題卡', '<b>第 1 關</b>\u3000抽到時給看圖', '<b>第 2 關</b>\u3000只說名稱，聽了找圖', '<b>第 3 關</b>\u3000只給線索：「長耳朵，愛吃紅蘿蔔」'],
    prompt("做出這個遊戲的指令", '用 Canvas 做圖卡賓果生成器：選主題和格數（3×3、4×4、5×5），產生 N 張每張都不一樣的 A4 賓果卡，另附可剪的抽題卡。上課模式按「抽一張」：第 1 關給看圖，第 2 關只唸名稱，第 3 關只唸線索，按「揭曉」才出現圖。繁體中文。')))
S.append(embed('圖卡遊戲：配對牌卡生成器', "blue", "第三段　圖卡遊戲", '配對牌卡：上傳自己的圖，每種 2 張或 3 張一組', 'games/pairs.html', 'game-pairs',
    ['<b>上傳</b>\u300010 張照片 → 20 張（2 張一組）或 30 張（3 張一組）', '<b>印 A4</b>\u3000一頁 6、12 或 20 張，可加印背面', '<b>平板玩</b>\u3000牌面朝上找 → 翻牌 4 組 → 翻牌 6 組', '<b>雙面列印</b>\u3000背面已經左右對調好'],
    prompt("做出這個遊戲的指令", '用 Canvas 做配對牌卡生成器：可以上傳多張圖片（只在瀏覽器裡處理，不上傳網路），設定每張圖要 2 張或 3 張一組，產生可列印的 A4 牌卡，一頁 6／12／20 張，可加印背面。另外做平板翻牌模式：第 1 關牌面朝上找，第 2、3 關蓋起來翻。繁體中文。')))
S.append(embed('圖卡遊戲：直線拼圖生成器', "blue", "第三段　圖卡遊戲", '直線拼圖：只用直線切，剪刀就能剪', 'games/puzzle.html', 'game-puzzle',
    ['<b>切法</b>\u3000直切長條、橫切長條、格子切', '<b>混 2–3 組</b>\u3000剪好混在一起，各自挑出來拼回去', '<b>外框顏色</b>\u3000每組不同顏色最好分；拿掉就變難', '<b>計時</b>\u3000學員可以比快；帶孩子時關掉'],
    prompt("做出這個遊戲的指令", '用 Canvas 做直線拼圖生成器：上傳圖片，選擇直切、橫切或格子切，以及要切幾塊（2–12）。印 A4 時在圖上畫虛線，每組外框可以不同顏色，方便混在一起再分開。平板模式把碎片打亂，點兩塊就交換，拼好有完成畫面；計時預設關閉。繁體中文。')))
S.append(slide("老師的現成生成器：遊戲簡報、紙本教案、影片", "amber", "第三段　延伸範例　現成生成器", "三個現成生成器：做成簡報、印成紙本、轉成影片",
'<div class="exgrid" style="--m:3">' + "".join(exa(*i) for i in [
    ("tool-slides", "https://mattsue1003.github.io/order-different-slides/", "遊戲簡報生成器", "8 種動腦玩法，可調難度、上傳照片自動去背，下載的 PPT 文字都能改"),
    ("tool-worksheet", "https://mattsue1003.github.io/cognitive-worksheet-generator/", "認知紙本教案生成器", "100 種題型、三段難度，挑好題型和張數就印成 A4"),
    ("tool-video", "https://mattsue1003.github.io/slide-game-video/", "簡報遊戲影片工坊", "圖文配對、相反動作，一鍵轉成 MP4 影片帶操作"),
]) + "</div>" +
'<div class="noterow" style="--k:2">' + note("amber", "原本是給長者用的", "給孩子用時：<b>換成孩子熟悉的照片、難度調到最簡單、題目數量減半</b>。找一樣、影子配對、規律接龍，剛好對上配對和排序。") +
note("green", "每天 10 分鐘", "紙本教案一張設計成至少做 5 分鐘，<b>一天 2 張</b>。影片可以上傳 YouTube，讓家長在家帶著做。") + "</div>"))

S.append(slide("靈感資料庫：看別人怎麼做", "mag", "第三段　找靈感", "沒有點子時：先看別人怎麼做，再改成你那位孩子的版本",
'<div class="exgrid" style="--m:2;grid-template-columns:minmax(0,5fr) minmax(0,4fr)">' + exa("inspire", DECK + "inspire.html", "靈感資料庫", "影片、Shorts、圖文，依六個主題整理，每個連結都確認過打得開") +
'<div style="display:flex;flex-direction:column;gap:12px">' +
'<div class="box" style="--c:var(--mag)"><h3>六個主題</h3><p style="font-size:17px;line-height:1.8">配對　分類　排序<br>精細動作　生活自理<br>結構化教學與視覺提示</p></div>' +
note("mag", "看影片時想三件事", "<b>①這個活動練的是什麼？②哪裡對我的孩子太難、太吵、太快？③我要改哪一個旋鈕？</b>") +
note("amber", "不要照抄", "很多影片是給一般孩子的：<b>拿掉比快、計分、閃爍和大聲的音效</b>。") + '</div></div>'))

S.append(slide("用 Chrome 找靈感：看、問、分級、改、做", "mag", "第三段　找靈感　Chrome 示範", "用 Chrome 一邊看影片或網頁，一邊請 AI 做活動分析和分級",
'''  <div class="cols" style="--n:5;gap:12px;flex:none">
    <div class="box" style="--c:var(--mag)"><b style="font-size:19px">① 看</b><span style="font-size:15px">在 Chrome 打開一支 Shorts 或一個教案網頁</span></div>
    <div class="box" style="--c:var(--blue)"><b style="font-size:19px">② 問</b><span style="font-size:15px">打開 Chrome 內建 Gemini（右上角「問問 Gemini」），請它看這一頁</span></div>
    <div class="box" style="--c:var(--green)"><b style="font-size:19px">③ 分級</b><span style="font-size:15px">拆步驟、找能力、分三級</span></div>
    <div class="box" style="--c:var(--amber)"><b style="font-size:19px">④ 改</b><span style="font-size:15px">換成你那位孩子：語言、提示、感官</span></div>
    <div class="box" style="--c:var(--sky)"><b style="font-size:19px">⑤ 做</b><span style="font-size:15px">生圖卡、PDF 牌卡，印出來或做成 App</span></div>
  </div>
  <div class="cols ptop" style="--n:2;gap:16px">
''' + prompt("②③④ 一次問完（看影片或網頁時）", "請看這一頁的活動：①用活動分析拆成步驟，列出每一步需要的能力（精細動作、認知、語言、社會互動）。②設計三個級別，每一級只改一個條件。③這是給 5 歲、口語少、怕吵的自閉症孩子：請調整材料、提示方式和結束的訊號，拿掉比快和計分。④列出要準備的圖卡，每張一句畫面描述。") +
prompt("⑤ 做成圖卡或 App", "請依上面的圖卡清單，生成一張 2×3 的圖卡：同一隻角色、每格大小和背景一樣、純白底、不要文字。（要做 App：把上面的三個級別貼到 Gemini Canvas，加上「答錯不扣分、不計時、可以關聲音」。）") + '''
  </div>''' + note("mag", "接著做", "圖卡放進第三段的" + A(DECK + "games/pairs.html", "配對牌卡") + "或" + A(DECK + "games/puzzle.html", "直線拼圖") + "生成器，上傳就能印 A4。<b>上課前先確認：</b>「問問 Gemini」按鈕還在分批開放，學校帳號可能看不到；看不到時把網址或影片連結貼到 gemini.google.com 也可以。")))

# ───────── 老師實測（12/20 用 Chrome 的 Gemini 與 ChatGPT 實做）
S.append(slide("老師實測：網頁、圖片、PDF、PPT 怎麼選", "amber", "第三段　老師實測　先選成品", "先想清楚要哪一種成品：網頁、圖片、PDF，還是 PPT",
table(["成品", "什麼時候用", "老師做過的例子", "指令裡要寫"], [
    ["網頁（App）", "孩子要<b>點、拖</b>，要有對錯回饋和關卡", "大家來找碴三關、水果配對、尋寶闖關", "「用<b>網頁</b>呈現」"],
    ["圖片", "只要一張圖，自己再印或放進別的教材", "圖卡表、情境圖、角色設定表", "「用<b>生圖</b>的方式」"],
    ["PDF", "要<b>印出來</b>：繪本、學習單、圖卡、拼圖", "8 頁社會性故事繪本、配對拼圖圖卡包", "「A4 橫式（或直式）<b>PDF</b>」"],
    ["PPT", "要<b>投影</b>給一群孩子看，老師要看提示", "9 頁互動繪本投影版，備忘稿有引導語", "「做成 <b>PPT</b>，16:9」"],
], colors=["blue", "amber", "mag", "green"]) + note("amber", "一句話", "孩子<b>動手點</b>用網頁、<b>印出來</b>用 PDF、<b>大家一起看</b>用 PPT、<b>只要素材</b>用圖片。同一個故事可以先做 PDF，再請它改成 PPT。")))

S.append(slide("老師實測：Gemini 選「任務」，不要用「對話」", "amber", "第三段　老師實測　Gemini", "Gemini 要做繪本、網頁、PDF：選「任務」，不要用「對話」",
'<div style="display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:20px;flex:1;min-height:0"><figure class="labshot"><img src="img/lab/task-toggle.jpg" alt="Gemini 首頁輸入框上方的「對話／任務」切換，已選任務" loading="lazy"></figure><div class="labr"><div class="box kp" style="--c:var(--mag)"><h3>對話</h3><p>做一步就停。常只給文字或程式碼，要一直追問。</p></div><div class="box kp" style="--c:var(--green)"><h3>任務</h3><p>自己生圖、排版、輸出檔案，<b>一次做完</b>。</p></div>@@N1@@</div></div>'.replace("@@N1@@", note("amber", "怎麼確認", "輸入框上方切到<b>任務</b>；做的時候右上角會出現「電腦・完成」。<small class=\"muted\">12/20 用 Pro 帳號實測，免費帳號不一定有這個選項。</small>"))))

S.append(slide("老師實測：一段話做出 8 頁繪本 PDF", "amber", "第三段　老師實測　繪本 PDF", "一段話，做出 8 頁繪本 PDF：說清楚對象、目標、格式",
'<div style="display:grid;grid-template-columns:minmax(0,6fr) minmax(0,6fr);gap:20px;flex:1;min-height:0"><figure class="labshot"><img src="img/lab/book-pdf.jpg" alt="Gemini 做出的繪本 PDF 封面《小熊阿橘學等待》" loading="lazy"></figure><div class="labr">@@P@@</div></div>'.replace("@@P@@", prompt("老師實際說的話（Gemini 任務）", "我是聽語系的碩士生，服務對象是六歲自閉症的小朋友。我希望他可以多表達，學習等待，不要太急著要玩具或糖果。請幫我製作一本繪本，用生圖的方式，A4 橫式，PDF 檔。") + note("green", "它做了什麼", "8 頁水彩繪本，附溝通句型、三個等待動作、共讀指引和提示卡。") + note("blue", "再追問一句", "「文字太小了，可以大一點嗎？」→ 內文放大到 22.5pt，重新輸出。"))))

S.append(slide("老師實測：繪本再加一包配對拼圖圖卡", "amber", "第三段　老師實測　圖卡 PDF", "繪本做完，再請它做一包能動手操作的圖卡",
'<div style="display:grid;grid-template-columns:minmax(0,6fr) minmax(0,6fr);gap:20px;flex:1;min-height:0"><figure class="labshot"><img src="img/lab/puzzle-pdf.jpg" alt="Gemini 做出的需求配對拼圖圖卡 PDF" loading="lazy"></figure><div class="labr">@@P@@</div></div>'.replace("@@P@@", prompt("第一句：要圖卡", "我希望這本繪本可以搭配一些圖卡道具，用拼圖或配對的方式，一邊讀繪本、一邊操作、一邊說出來。") + prompt("第二句：改形狀", "我希望需求配對拼圖是真的拼圖形狀，孩子先靠形狀了解先後順序。") + note("green", "它做了什麼", "卡榫一高一低，拿錯拼不進去。<b>這就是把分級做進教具。</b>"))))

S.append(slide("老師實測：給一張圖，照它的風格做", "amber", "第三段　老師實測　風格參考", "先給一張圖，再說「以此人物和畫風」",
'<div style="display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:20px;flex:1;min-height:0"><figure class="labshot"><img src="img/lab/style-ref.jpg" alt="在 Gemini 上傳一張參考圖，並寫以此人物和畫風設計三個找碴遊戲，用網頁呈現" loading="lazy"></figure><div class="labr"><ol class="ol" style="font-size:20px;gap:12px"><li>按 <b>＋</b> → 上傳檔案，放一張參考圖</li><li>寫「<b>以此人物和畫風</b>」</li><li>說孩子的能力、要做什麼</li><li>最後寫用什麼呈現（網頁、PDF…）</li></ol>@@N@@</div></div>'.replace("@@N@@", note("amber", "參考圖用誰的", "最安全是<b>自己的角色設定表</b>（前面教過）。<small class=\"muted\">簡報裡的參考圖已遮住。</small>"))))

S.append(slide("老師實測：知名角色，兩個工具反應不同", "amber", "第三段　老師實測　角色與版權", "想用孩子喜歡的知名角色？兩個工具的反應不一樣",
'<figure class="labshot" style="flex:none;height:150px"><img src="img/lab/gpt-block.jpg" alt="ChatGPT 回覆：圖像可能違反與第三方內容相似的防範機制" loading="lazy"></figure><div class="lv3" style="margin-top:12px"><div class="box" style="--c:var(--mag)"><h3>ChatGPT</h3><p>知名角色會<b>直接擋下</b>（上圖）。</p><p class="say">換成自己的角色就能做</p></div><div class="box" style="--c:var(--blue)"><h3>Gemini</h3><p>對話常做不出來；<b>任務</b>比較做得出來。</p><p class="say">做得出來，不等於可以用</p></div><div class="box" style="--c:var(--green)"><h3>建議做法</h3><p>把孩子喜歡的<b>特徵</b>做成自己的角色：黃色、圓耳朵、愛吃蘋果。</p><p class="say">先做角色設定表</p></div></div>' + note("mag", "提醒", "角色的著作權屬於原公司。<b>公開分享、放上網、收費</b>的教材，請用自己設計的角色。")))

S.append(slide("老師實測：先請 AI 問你問題", "amber", "第三段　老師實測　ChatGPT", "不知道怎麼寫指令？先請 AI 問你問題",
'<div style="display:grid;grid-template-columns:minmax(0,6fr) minmax(0,6fr);gap:20px;flex:1;min-height:0"><figure class="labshot"><img src="img/lab/gpt-ask.jpg" alt="ChatGPT 列出可勾選的問題：最希望訓練什麼能力、孩子目前的語言能力" loading="lazy"></figure><div class="labr">@@P@@</div></div>'.replace("@@P@@", prompt("加在指令最後", "在製作之前，你有什麼問題需要問我，可以讓這本繪本做得更好？") + note("green", "它會問", "想練的能力、孩子現在的語言、喜歡什麼、故事怎麼進行、要幾頁。<b>用點的就能回答。</b>") + note("blue", "做完再說", "「幫我做成 PPT，讓我可以投影帶孩子。」→ 9 頁投影版，備忘稿有引導語。"))))

S.append(slide("實作③：把一個手作教案變成 App", "green", '第三段　實作③<span class="time">25 分鐘</span>', "實作③：兩人一組，把你的手作教案變成 App",
'''  <div class="cols check6" style="--n:2;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:22px">
    <ul class="check">
      <li><label><input type="checkbox" id="w1"><span><b>選做法</b>　Gemini Canvas 做 App，或 Gemini 生圖做圖卡<span class="time">2′</span><br><small class="muted">第一次用 AI 的同學，先做 App。</small></span></label></li>
      <li><label><input type="checkbox" id="w2"><span><b>把實作①②的內容寫進指令</b><span class="time">5′</span><br><small class="muted">題目、三個級別、提示方式、過關的樣子。</small></span></label></li>
      <li><label><input type="checkbox" id="w3"><span><b>做出第一版，自己玩一次</b><span class="time">6′</span><br><small class="muted">三關都要玩到結束畫面。</small></span></label></li>
      <li><label><input type="checkbox" id="w4"><span><b>追問修改兩次</b><span class="time">6′</span><br><small class="muted">對照友善設計清單，一次改一件事。</small></span></label></li>
      <li><label><input type="checkbox" id="w5"><span><b>交換試玩，分享連結</b><span class="time">6′</span><br><small class="muted">同學當孩子玩，你只觀察；最後把連結貼到班級群組。</small></span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + note("green", "做完要帶走的", "一個可以打開的連結，加上一句話：「這個 App 是哪個教案變的、分成哪三級」。") +
note("amber", "卡住的時候", "把畫面截圖貼給 AI，說「我要的是……，現在是……，請修改」。再不行，開新對話重貼指令。") +
note("blue", "做得快的組", "把題目換成另一個主題，或再加一個「今天狀況不好」用的第 0 關。") + '''
    </div>
  </div>'''))

S.append(slide("帶 App 的時候，大人還是主角", "green", "第三段　帶到孩子面前", "平板是教具，不是保母：帶的時候做這四件事",
'<div class="ic " style="--n:4"><div style="--c:var(--blue)"><img src="img/ill/tablet-1.webp" alt="平板放在小熊和老師中間" loading="lazy"><div class="tx"><h3><i class="n">1</i>平板放中間</h3><p>孩子看螢幕，也看得到你</p></div></div><div style="--c:var(--amber)"><img src="img/ill/tablet-2.webp" alt="小熊指著平板看老師" loading="lazy"><div class="tx"><h3><i class="n">2</i>先說再點</h3><p>等他表達，再讓他點</p></div></div><div style="--c:var(--green)"><img src="img/ill/tablet-3.webp" alt="老師點平板，小熊等待" loading="lazy"><div class="tx"><h3><i class="n">3</i>輪流</h3><p>一題孩子、一題老師</p></div></div><div style="--c:var(--mag)"><img src="img/ill/tablet-4.webp" alt="平板收起來，小熊拿真的蘋果" loading="lazy"><div class="tx"><h3><i class="n">4</i>接回實物</h3><p>玩完回到繪本和教具</p></div></div></div>' + note("mag", "結束也要設計", "先預告「再玩 2 題就收」，一次 5–10 分鐘。<b>固定的結束方式，比突然收走好。</b>")))

# ───────── 收尾
S.append(slide("帶到協會之前的檢查清單", "sky", "收尾　AI 會出錯", "帶到孩子面前之前，檢查這五件事",
'''  <div class="cols" style="--n:2">
    <ul class="check" id="safe">
      <li><label><input type="checkbox" id="k1"><span><b>沒有孩子的個資</b><br><small class="muted">姓名、照片、診斷、協會內部資料都不放進 AI 和 App。</small></span></label></li>
      <li><label><input type="checkbox" id="k2"><span><b>自己從頭玩到尾一次</b><br><small class="muted">每一關、答對、答錯、結束畫面都點過。</small></span></label></li>
      <li><label><input type="checkbox" id="k3"><span><b>題目和答案是對的</b><br><small class="muted">AI 出的題目可能有錯字、錯的配對。</small></span></label></li>
      <li><label><input type="checkbox" id="k4"><span><b>在要用的那台平板試過</b><br><small class="muted">聲音、字的大小、網路，現場常常不一樣。</small></span></label></li>
      <li><label><input type="checkbox" id="k5"><span><b>準備好沒有平板的版本</b><br><small class="muted">沒電、沒網路、孩子今天不想碰螢幕，就用手作。</small></span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + note("mag", "AI 很有自信", "它講錯的時候語氣也很肯定。活動分析和分級的建議，請和督導老師討論後再用。") +
note("blue", "圖片的著作權", "繪本的圖不要掃描放進 App。用自己生的圖、自己拍的實物、自己畫的圖。") +
note("green", "記錄下來", "今天玩到第幾關、用了哪一層提示，寫進紀錄；下次的指令會更準。") + '''
    </div>
  </div>'''))

S.append(slide("提示詞庫", "sky", "收尾　帶回去用", "提示詞庫：把（ ）換掉就能用",
'''  <div class="cols" style="--n:2">
''' + prompt("活動分析", "我在帶（年齡、能力）的自閉症兒童，活動是（ ）。請拆成 6–8 個步驟，每步列出需要的感覺、動作、認知、語言溝通、社會情緒能力，並指出最可能卡住的 3 步。用表格。") +
prompt("活動分級", "孩子卡在（第幾步、原因）。請只調整（選項數量／提示／材料／語言要求）其中一個旋鈕，設計三個級別，每級寫做法、老師說的話、提示、過關的樣子。") +
prompt("看影片練分析", "請看這支影片（貼上 YouTube 網址）。把最主要的一個活動拆成 4–6 步，每步寫需要的能力和可能卡住的地方，再設計簡單版、現在的版本、進階版。看不到影片請直接說，不要用猜的。") +
prompt("做 App（Gemini Canvas）", "用 Canvas 做平板小遊戲：使用者（ ）、目標（ ）、題目（ ）、分三關（ ）、答對答錯的回饋（ ）。圖片用我上傳的圖，不要用表情符號。右上角有「老師設定」可調題數、選項數量、提示時機。不計時、不扣分、可關聲音。繁體中文。") +
prompt("依孩子調整", "這個孩子（做得到什麼、做不到什麼、喜歡什麼、怕什麼）。請把遊戲改成適合他的版本，並說明你改了哪個旋鈕。") +
prompt("給家長的說明", "請用 5 句話寫給家長：這個 App 在練什麼、在家怎麼陪玩、一次玩多久、什麼情況先不要玩。語氣溫和，不用專有名詞。") + '''
  </div>'''))

S.append(slide("一張表帶走：從教案到 App", "sky", "收尾　設計單", "一張表帶走：下一個教案照這六格做",
'''  <div class="tbl grow" style="padding:14px"><table class="sheet" style="height:100%">
    <tr><td>① 教案與目標</td><td>哪一本繪本、哪一個手作、要練的溝通目標<small>例：毛毛蟲繪本＋水果貼貼畫；聽指令指認水果</small></td></tr>
    <tr><td>② 步驟（活動分析）</td><td>5–8 個步驟，一步一個動作<small>例：坐好聽 → 回答 → 拿貼紙 → 撕 → 貼 → 說一說</small></td></tr>
    <tr><td>③ 卡關點與原因</td><td>孩子停在哪一步？是六個面向裡的哪一個？<small>例：第 3 步，選項太多（認知）</small></td></tr>
    <tr><td>④ 三個級別（活動分級）</td><td>轉哪一個旋鈕？每一級長什麼樣子？<small>例：2 選 1 → 3 選 1 只聽指令 → 排順序再說</small></td></tr>
    <tr><td>⑤ App 路線與指令</td><td>六要素指令<small>三個級別＝三關；提示階層＝提示按鈕</small></td></tr>
    <tr><td>⑥ 試玩後要改的</td><td>同學當孩子玩，在哪裡停下來？<small>對照友善設計清單，一次改一件事</small></td></tr>
  </table></div>'''))

S.append(slide("今天帶走三件事", "sky", "收尾　課後試試看", "下一次去協會之前，先試這三件事",
'''  <div class="cols" style="--n:2">
    <ul class="check">
      <li><label><input type="checkbox" id="h1"><span><b>拆一個教案</b>：寫出步驟，圈出一個孩子卡住的那一步</span></label></li>
      <li><label><input type="checkbox" id="h2"><span><b>分三級</b>：只轉一個旋鈕，寫出每一級過關的樣子</span></label></li>
      <li><label><input type="checkbox" id="h3"><span><b>做一個 App</b>：用 Gemini，帶去之前自己玩一次</span></label></li>
    </ul>
    <div style="display:flex;flex-direction:column;gap:14px;min-width:0">
''' + note("blue", "今天三重點", "活動分析找出卡在哪裡｜活動分級調到剛剛好｜AI 把級別做成關卡。") +
note("mag", "記得", "不放孩子的個資；App 不取代手作和面對面；AI 的建議先和督導討論。") +
note("green", "有成就感的一步", "把今天做的連結傳給一位同學，請他回你一句：哪一關最適合他帶的孩子。") + '''
    </div>
  </div>'''))

S.append(slide("更多兒童適用的現成教案", "sky", "收尾　帶回去用", "更多兒童適用的現成教案（都免費，也都能下載來改）",
'<div class="exgrid" style="--m:4">' + "".join(ex(*i) for i in [
    ("lesson-kb", "教案知識庫", "430 則臉書教案整理，可搜尋、下載程式檔"),
    ("therapy-session-videos", "治療師帶活動影片庫", "62 支影片，每支附分析和分級提問"),
    ("emotion-bear-class", "熊熊心情教室", "熊臉情緒辨識互動課，有語音"),
    ("sensory-play-lessons", "感覺遊戲教案庫", "100 個感覺遊戲，步驟圖和帶領話術"),
    ("sticker-creation", "標籤貼紙畫生成器", "圓點貼紙貼出圖畫，三段難度"),
    ("scissors-cut-generator", "小剪刀練習單生成器", "五級分級練習單，附 30 分鐘教案"),
    ("something-strange", "哪裡怪怪的", "找出圖裡不合理的地方，再說為什麼"),
    ("foot-aninmal", "這是誰的腳印", "動物腳印三選一，可列印配對卡"),
]) + "</div>"))

S.append('''<section class="slide cover" data-title="謝謝聆聽">
  <div class="confetti" aria-hidden="true">
    <i style="left:6%;top:10%;width:30px;height:30px;background:var(--mag)"></i>
    <i style="left:93%;top:72%;width:22px;height:22px;background:var(--lime);animation-delay:-2s"></i>
    <i style="left:48%;top:6%;width:18px;height:18px;background:var(--sky);animation-delay:-1s"></i>
    <i style="left:56%;top:84%;width:40px;height:40px;background:var(--amber);animation-delay:-3s"></i>
  </div>
  <div class="eyebrow"><span class="sq"></span>謝謝大家</div>
  <div class="cols" style="--n:2;grid-template-columns:minmax(0,1fr) auto;align-items:center;position:relative">
    <div style="display:flex;flex-direction:column;gap:20px;min-width:0">
      <h2 style="font-size:54px;line-height:1.3">先會拆、再會調，<br>AI 才幫得上忙。</h2>
      <p class="lede" style="font-size:23px">你們做的每一份手作教具，都已經是一份活動設計。今天多了兩個工具把它說清楚，再多一個幫手把它做出來。</p>
      <p style="font-size:19px"><b>講師</b>　蔡欣潔 護理師　｜　<b>教材設計</b>　愛迪樂治療所 鍾孟修 職能治療師</p>
    </div>
    <div class="endqrs">
      <a class="fbcard" href="https://mattsue1003.github.io/slp-activity-app/" target="_blank" rel="noopener"><img src="img/qr-deck.svg" alt="本簡報 QR code"><b>帶走<br>這份簡報</b><span class="fbbtn" style="background:var(--ink)">開啟簡報 ↗</span></a>
      <a class="fbcard" href="https://www.facebook.com/profile.php?id=100063748491881" target="_blank" rel="noopener"><img src="img/qr-fb.svg" alt="粉絲專頁 QR code"><b>粉絲專頁<br>看更多教案</b><span class="fbbtn">前往 ↗</span></a>
    </div>
  </div>
  <p class="muted" style="font-size:14px;position:relative">範例教案皆可免費使用。課堂上的孩子照片與協會資料不放進簡報，也請不要放進 AI。</p>
</section>
''')

# ───────── 地圖
def idx(title):
    for i, s in enumerate(S):
        if f'data-title="{esc(title)}"' in s: return i + 1
    raise KeyError(title)
ag = [("mag", "開場", "三個常見的卡關、你們帶過的活動", "8′", "你們已經在做的事，和三個常見的卡關"),
      ("blue", "活動分析", "拆步驟、看需求｜體驗站①＋影片練習①＋實作①", "25′", "活動分析是什麼"),
      ("mag", "活動分級", "能力階梯、八個旋鈕、三個級別＋影片練習②＋實作②", "25′", "活動分級是什麼"),
      ("green", "體驗站②", "玩五個示範 App，看三關怎麼對上三個級別", "10′", "體驗站②：五個示範 App，每個都是三關"),
      ("mag", "路線 A、B＋Gemini 生圖", "六要素指令、Canvas；Gemini 生圖做圖卡；老師實測：繪本、PDF、PPT", "20′", "兩條路線：AI 做專屬 App、改別人做好的"),
      ("green", "實作③　手作教案變 App", "兩人一組做出來、交換試玩、分享連結", "25′", "實作③：把一個手作教案變成 App"),
      ("sky", "收尾", "檢查清單、提示詞庫、設計單、更多教案", "7′", "帶到協會之前的檢查清單")]
links = "".join(f'<a href="#s{idx(t)}"><span class="no" style="--c:var(--{c})">{i}</span><span><strong>{a}</strong><small>{b}</small></span><em>{m}</em></a>'
                for i, (c, a, b, m, t) in enumerate(ag))
S[S.index("@@AGENDA@@")] = f'''<section class="slide" data-title="今天的地圖">
  <div class="eyebrow" style="--c:var(--amber)"><span class="sq"></span>今天的地圖　120 分鐘</div>
  <h2>少講多做：先玩、再拆、再調，最後自己做出 App</h2>
  <nav class="agenda" aria-label="課程地圖" style="flex:1;align-content:space-evenly">{links}</nav>
  <div class="learn"><span>上完課你會：拆解一個教案的步驟和需求</span><span>把同一個活動分成三個級別</span><span>用 AI 把手作教案做成可以分享的 App</span></div>
</section>
'''

out = head + "".join(S) + tail
for bad in ("ai-activity-homecare", "intergen-ai-play", "鍾孟修 臉書"):
    assert bad not in out, bad
(ROOT / "deck.html").write_text(out)
print("slides:", len(S))
