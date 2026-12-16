"""Build a single offline HTML presentation (and a static print version) from the deck's slide files."""
import base64, json, pathlib, re, html
D=pathlib.Path("/home/claude/deck/project"); F=pathlib.Path("/home/claude/Xettat/web/fonts")
deck=json.loads((D/"deck.json").read_text())
css=(D/"deck.css").read_text().replace("'Inter Tight'","'Inter Display'")
faces=""
for fam,w,f in [("Inter",400,"inter-400"),("Inter",500,"inter-500"),("Inter",600,"inter-600"),("Inter",700,"inter-600"),("Inter Display",600,"inter-display-600"),("Inter Display",700,"inter-display-700"),("Inter Display",800,"inter-display-700")]:
    b=base64.b64encode((F/f"{f}.woff").read_bytes()).decode()
    faces+=f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff;base64,{b}) format("woff")}}\n'
slides=[]; notes=[]
for sid in deck["order"]:
    s=(D/"slides"/f"{sid}.html").read_text()
    m=re.search(r"<aside>(.*?)</aside>",s,re.S); notes.append(m.group(1).strip() if m else "")
    s=re.sub(r"<aside>.*?</aside>","",s,flags=re.S)
    slides.append(s)
shell='''
html,body{margin:0;height:100%;background:#050507;overflow:hidden}
.viewport{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}
.stage{position:relative;width:1920px;height:1080px;transform-origin:center center;flex:none}
.stage>section{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;display:none}
.stage>section.active{display:block;animation:slidein .45s ease both}
@keyframes slidein{from{opacity:0}}
.hud{position:fixed;right:18px;bottom:14px;font:500 13px/1 Inter,Arial,sans-serif;color:#6b6b76;opacity:.0;transition:opacity .3s;user-select:none}
body:hover .hud{opacity:1}
.progress{position:fixed;left:0;bottom:0;height:3px;background:linear-gradient(90deg,#2DD4BF,#818CF8);transition:width .35s ease}
.notes{position:fixed;left:0;right:0;bottom:0;max-height:38vh;overflow:auto;background:rgba(10,10,13,.96);border-top:1px solid #2A2A33;color:#E4E4E7;font:400 18px/1.55 Inter,Arial,sans-serif;padding:18px 28px;display:none}
.notes.on{display:block}
.help{position:fixed;left:18px;bottom:14px;font:500 13px/1 Inter,Arial,sans-serif;color:#6b6b76;opacity:0;transition:opacity .3s}
body:hover .help{opacity:1}
@media print{.hud,.help,.notes,.progress{display:none}}
'''
js='''
const S=[...document.querySelectorAll(".stage>section")], N=%s, stage=document.querySelector(".stage");
const hud=document.querySelector(".hud"), bar=document.querySelector(".progress"), notes=document.querySelector(".notes");
let h0=1;try{h0=parseInt(location.hash.slice(1))||1;}catch(e){}
let i=Math.max(0,Math.min(S.length-1,h0-1));
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);stage.style.transform=`scale(${k})`;}
function show(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle("active",j===i));
  hud.textContent=`${i+1} / ${S.length}`;bar.style.width=`${(i+1)/S.length*100}%%`;notes.textContent=N[i]||"";try{history.replaceState(null,"","#"+(i+1));}catch(e){}}
addEventListener("keydown",e=>{const k=e.key;
  if(["ArrowRight","ArrowDown","PageDown"," ","Enter"].includes(k)){e.preventDefault();show(i+1);}
  else if(["ArrowLeft","ArrowUp","PageUp","Backspace"].includes(k)){e.preventDefault();show(i-1);}
  else if(k==="Home")show(0); else if(k==="End")show(S.length-1);
  else if(k==="f"||k==="F"){try{const r=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();if(r&&r.catch)r.catch(()=>{});}catch(e){}}
  else if(k==="n"||k==="N")notes.classList.toggle("on");
  else if(k==="r"||k==="R")show(i);});
addEventListener("click",e=>{if(e.target.closest(".notes"))return;(e.clientX<innerWidth*0.25)?show(i-1):show(i+1);});
let tx=null;addEventListener("touchstart",e=>tx=e.touches[0].clientX,{passive:true});
addEventListener("touchend",e=>{if(tx===null)return;const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>40)show(d<0?i+1:i-1);tx=null;});
addEventListener("resize",fit);fit();show(i);
'''%json.dumps(notes,ensure_ascii=False)
title=html.escape(deck["title"])
page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{faces}{css}{shell}</style></head>
<body>
<div class="viewport"><div class="stage">
{"".join(slides)}
</div></div>
<div class="progress"></div><div class="hud"></div>
<div class="help">→ / space: next · ← previous · F full screen · N speaker notes · R replay animation</div>
<div class="notes"></div>
<script>{js}</script>
</body></html>'''
out=pathlib.Path("/home/claude/Xettat/presentation"); out.mkdir(exist_ok=True)
(out/"xettat-presentation.html").write_text(page)
# static version for the PDF: every slide shown, final state, one per page
static=page.replace("</style>",'@page{size:1920px 1080px;margin:0}*{animation:none!important;transition:none!important}.stage{transform:none!important;width:1920px!important;height:auto!important}.viewport{position:static!important;display:block!important}html,body{overflow:visible!important;height:auto!important}.stage>section{display:block!important;position:relative!important;page-break-after:always;break-after:page}.progress,.hud,.help,.notes{display:none!important}</style>',1).replace("<script>","<script>/*",1).replace("</script>","*/</script>",1)
pathlib.Path("/tmp/deck_static.html").write_text(static)
print(len(slides),"slides", round(len(page)/1024),"KB")
