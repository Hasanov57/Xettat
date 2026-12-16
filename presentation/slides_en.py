# English slide texts (final test numbers); writes /home/claude/deck/project/slides/*.html
import pathlib
P=pathlib.Path("/home/claude/deck/project/slides")
NAMES="Samir Hasanov · Ramil Mammadaliyev · Elmin Seyidov · Elmir Asgarov"
def mark(src,dst): return "".join(f'<span class="t">{b}</span>' if a!=b else b for a,b in zip(src,dst))
def hbars(rows,width=1000,delay0=.5):
    out=[]
    for i,(name,val,color) in enumerate(rows):
        out.append(f'''<div style="display:flex;align-items:center;gap:24px">
<p class="body" style="width:420px">{name}</p>
<div style="width:{width}px;height:44px;background:#16161C;border-radius:8px"><div class="bar" style="width:{val:.1f}%;height:44px;border-radius:8px;background:{color};animation-delay:{delay0+i*.12:.2f}s"></div></div>
<p class="body mono" style="width:200px;text-align:right;color:#F4F4F5;font-weight:600">{round(val,1)}%</p>
</div>''')
    return "\n".join(out)
S={}
S["cover"]=f'''<section id="cover" style="padding:128px" lang="en">
<div class="glow-a breathe"></div>
<div class="glow-b breathe"></div>
<div class="glow-c"></div>
<p class="float f1 t" style="left:1180px;top:150px;width:80px;font-size:72px">ə</p>
<p class="float f2 v" style="left:1640px;top:300px;width:80px;font-size:56px">ş</p>
<p class="float f3 t" style="left:1720px;top:690px;width:80px;font-size:48px">ö</p>
<p class="float f1 v" style="left:1080px;top:820px;width:80px;font-size:52px">ğ</p>
<p class="float f2 t" style="left:1500px;top:880px;width:80px;font-size:44px">ç</p>
<div style="position:relative;display:flex;flex-direction:column;height:824px;justify-content:space-between">
<div>
<p class="eyebrow a1">Deep Learning final project — Track 3, industry product</p>
<h1 class="a2" style="font-size:120px;line-height:1;font-weight:800;letter-spacing:-.045em">Xəttat</h1>
<p class="a3" style="font-size:44px;line-height:1.25;font-weight:600;font-family:'Inter Tight','Inter',Arial,sans-serif;margin-top:28px;letter-spacing:-.02em">Type on an English keyboard.</p>
<p class="a3 grad" style="font-size:44px;line-height:1.25;font-weight:600;font-family:'Inter Tight','Inter',Arial,sans-serif;letter-spacing:-.02em;width:1100px">Xəttat puts the Azerbaijani letters back.</p>
</div>
<div class="a4" style="background:rgba(18,18,23,.86);border:1px solid #2A2A33;border-radius:28px;padding:36px 48px;width:1100px">
<p class="small" style="margin-bottom:8px">typed</p>
<p class="restored typed-out">uzumun suyu uzume sicradi</p>
<p class="small restored-in" style="margin-top:20px;margin-bottom:8px;color:#2DD4BF">restored by Xəttat</p>
<p class="restored restored-in">{mark("uzumun suyu uzume sicradi","üzümün suyu üzümə sıçradı")}</p>
</div>
<div class="a5" style="display:flex;justify-content:space-between;align-items:flex-end">
<p class="body">{NAMES}<br><span class="dim">Team 14 · M201 Deep Learning, Cohort II 2026</span></p>
<p style="font-size:32px;font-weight:600" class="t">xettat.vercel.app</p>
</div>
</div>
<aside>Speaker: Samir. Start with the sentence on screen: most of us type Azerbaijani like this every day, on an English keyboard. Watch the letters come back: that is Xəttat. Introduce the team in one sentence.</aside>
</section>'''
S["problem"]='''<section id="problem" style="padding:128px" data-transition="fade" lang="en">
<div class="glow-a"></div>
<div style="position:relative">
<p class="eyebrow a1">The problem</p>
<h2 class="title a2">One spelling, two different words.</h2>
</div>
<div style="position:relative;display:flex;gap:48px;margin-top:96px;align-items:stretch">
<div class="card a3" style="flex:1;padding:56px">
<p class="small">typed</p>
<p class="big dim" style="margin-top:16px">seher</p>
</div>
<div class="card a4" style="flex:1;padding:56px;border-color:#14B8A6">
<p class="small">“sabah <b style="color:#F4F4F5">seher</b> saat 9-da”</p>
<p class="big t" style="margin-top:16px">səhər</p>
<p class="body" style="margin-top:20px">morning (time)</p>
</div>
<div class="card a5" style="flex:1;padding:56px;border-color:#818CF8">
<p class="small">“<b style="color:#F4F4F5">seherin</b> merkezi”</p>
<p class="big v" style="margin-top:16px">şəhər</p>
<p class="body" style="margin-top:20px">city (place)</p>
</div>
</div>
<p class="lead a6">Many people type Azerbaijani on an English keyboard: on phones, work laptops, shared computers. The reader has to guess, and a simple find-and-replace cannot.</p>
<aside>Speaker: Samir. The same typed word “seher” can be səhər, morning, or şəhər, city. Only the sentence tells which. That is why we need a model that reads context, not a dictionary.</aside>
</section>'''
cells=[]
for c,a,o,k in [("s","convert","ş","t"),("h","delete","","red"),("i","keep","i",""),("r","—","r",""),("i","keep","i",""),("n","—","n",""),(" ","","",""),("c","convert","ç","t"),("h","delete","","red"),("a","keep","a",""),("y","—","y","")]:
    if c==" ": cells.append('<div style="width:28px"></div>'); continue
    col={"t":"#2DD4BF","red":"#F87171","":"#9A9AA6"}[k]; border={"t":"#14B8A6","red":"#F87171","":"#2A2A33"}[k]
    cells.append(f'''<div style="display:flex;flex-direction:column;align-items:center;gap:14px;width:118px">
<div class="card" style="padding:18px 0;width:104px;text-align:center"><p style="font-size:48px;font-weight:600">{c}</p></div>
<p style="font-size:24px;color:{col};font-weight:600">{a}</p>
<div class="card" style="padding:18px 0;width:104px;text-align:center;border-color:{border}"><p style="font-size:48px;font-weight:600;color:{col if k else '#F4F4F5'}">{o or "∅"}</p></div>
</div>''')
S["hard"]='''<section id="hard" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Why it is hard</p>
<h2 class="title a2">Every letter is a decision, and people type in different ways.</h2>
<div style="display:flex;gap:48px;margin-top:72px">
<div class="a3" style="flex:1.1">
<p class="small" style="margin-bottom:20px">7 letters hide behind ASCII stand-ins</p>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
'''+"\n".join(f'<div class="card" style="padding:24px 28px"><p style="font-size:40px;font-weight:600">{a} <span class="dim">→</span> <span class="t">{b}</span></p></div>' for a,b in [("e","ə"),("i","ı"),("o","ö"),("u","ü"),("c","ç"),("s","ş"),("g","ğ"),("I","İ")])+'''
</div>
</div>
<div class="a4" style="flex:1">
<p class="small" style="margin-bottom:20px">plus other habits</p>
<table class="tbl">
<tr><th>Habit</th><th>Typed</th><th>Meant</th></tr>
<tr><td>sh / ch / gh</td><td>shirin chay</td><td class="hi">şirin çay</td></tr>
<tr><td>a for ə</td><td>manim adim</td><td class="hi">mənim adım</td></tr>
<tr><td>w for ş (Soviet-era)</td><td>iwler</td><td class="hi">işlər</td></tr>
<tr><td>mixed-in English</td><td>meeting-den</td><td class="hi">meeting-dən</td></tr>
</table>
</div>
</div>
<div class="a5" style="display:flex;gap:24px;align-items:baseline;margin-top:56px">
<p class="num">67.4%</p>
<p class="body">of sentences come out fully right with the best word-frequency dictionary: one in three still has an error.</p>
</div>
<aside>Speaker: Samir. Seven letters, eight with capital İ, and each one is its own decision. People also type ş as sh or w, ə as a, and mix in English words. A word-frequency dictionary gets 96.1% of words right on our test set, but only two sentences in three come out fully right. Our goal is the whole sentence being right.</aside>
</section>'''
S["demo"]='''<section id="demo" style="padding:128px;background:#0A0A0D" data-transition="fade" lang="en">
<div class="glow-b"></div>
<div class="glow-a"></div>
<div style="position:relative;display:flex;flex-direction:column;height:824px;justify-content:center;align-items:center;text-align:center">
<p class="eyebrow a1">Live demo</p>
<h2 class="a2 grad" style="font-size:120px;font-weight:800;letter-spacing:-.045em;line-height:1">xettat.vercel.app</h2>
<div class="a3" style="display:flex;gap:24px;margin-top:72px">
<div class="card" style="width:440px;text-align:left"><h3>1. On any website</h3><p>Type in Gmail or WhatsApp Web, press <b style="color:#F4F4F5">Ctrl Shift Space</b>.</p></div>
<div class="card" style="width:440px;text-align:left"><h3>2. The hard cases</h3><p>səhər vs şəhər, sh and w spellings, English words left alone.</p></div>
<div class="card" style="width:440px;text-align:left"><h3>3. Offline</h3><p>Wi-Fi off: it still works, nothing is sent anywhere.</p></div>
</div>
</div>
<aside>Speaker: Samir. Demo script (2 minutes): 1) In a Gmail draft type “sabah seher saat 9-da gorusek, meeting linkini share edersen?” and press Ctrl+Shift+Space. 2) On the site type “seherin merkezinde” and “seher yemeyi”, then “awagidaki iwler”. 3) Turn Wi-Fi off and try again. If there is no internet: backup video. Then: “What you just saw runs as one 4 MB model.”</aside>
</section>'''
lab="".join(" " if a==" " else ('<span class="t">C</span>' if a!=b else "·") for a,b in zip("Seherde sirin cay icdik","Şəhərdə şirin çay içdik"))
S["data"]=f'''<section id="data" style="padding:128px" data-transition="fade" lang="en">
<div class="glow-c"></div>
<div style="position:relative">
<p class="eyebrow a1">Data · self-supervised</p>
<h2 class="title a2">Correct text is free labelled data: we strip the letters, the model learns to put them back.</h2>
</div>
<div class="a3" style="position:relative;display:flex;align-items:center;gap:28px;margin-top:56px">
<div class="card" style="flex:1;padding:32px 36px"><p class="small">correct sentence</p><p style="font-size:36px;font-weight:500;margin-top:8px">Şəhərdə şirin çay içdik</p></div>
<p style="font-size:48px" class="dim">→</p>
<div class="card" style="flex:1;padding:32px 36px"><p class="small">diacritics stripped = input</p><p style="font-size:36px;font-weight:500;margin-top:8px" class="dim">Seherde sirin cay icdik</p></div>
<p style="font-size:48px" class="dim">→</p>
<div class="card" style="flex:1.25;padding:32px 36px;border-color:#14B8A6"><p class="small">labels (C = convert)</p><p style="font-size:34px;font-weight:500;margin-top:8px">{lab}</p></div>
</div>
<div style="position:relative;margin-top:56px;display:flex;flex-direction:column;gap:22px">
<div class="a4" style="display:flex;align-items:center;gap:24px"><p class="body" style="width:420px">Wikipedia (az)</p><div style="flex:1"><div class="bar" style="width:51%;height:40px;border-radius:8px;background:#2DD4BF;animation-delay:.6s"></div></div><p class="body mono" style="width:260px;text-align:right">3.02M sentences</p></div>
<div class="a5" style="display:flex;align-items:center;gap:24px"><p class="body" style="width:420px">HPLT 2.0 web text</p><div style="flex:1"><div class="bar" style="width:51%;height:40px;border-radius:8px;background:#818CF8;animation-delay:.75s"></div></div><p class="body mono" style="width:260px;text-align:right">3.00M sentences</p></div>
<div class="a6" style="display:flex;align-items:center;gap:24px"><p class="body" style="width:420px">Subtitles (spoken language)</p><div style="flex:1"><div class="bar" style="width:1.5%;height:40px;border-radius:8px;background:#FBBF24;animation-delay:.9s"></div></div><p class="body mono" style="width:260px;text-align:right">81k sentences</p></div>
</div>
<p class="small a6" style="margin-top:28px">Training sentences per source. Combined: ≈5.9M after removing ≈136k web copies of held-out sentences.</p>
<aside>Speaker: Elmin. Nobody has to label anything: we take correct Azerbaijani text, strip the diacritics, and the original is the answer. C marks the letters that must be converted. Three sources: encyclopedic Wikipedia, everyday web text from HPLT, and subtitles for spoken language. Documents in the old alphabet or already typed without diacritics are filtered out; 77% of subtitle chunks were dropped for that reason, which itself shows how common the problem is.</aside>
</section>'''
S["split"]='''<section id="split" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Data · splits</p>
<h2 class="title a2">Split by document, fixed before any experiment, with no leakage.</h2>
<div style="display:flex;gap:56px;margin-top:72px">
<div class="a3" style="flex:1.6">
<table class="tbl" style="font-size:26px">
<tr><th>Source</th><th>Documents</th><th>Train</th><th>Validation</th><th>Test</th></tr>
<tr><td>Wikipedia</td><td class="mono">196,158</td><td class="mono">3,019,454</td><td class="mono">34,476</td><td class="mono">36,890</td></tr>
<tr><td>HPLT web</td><td class="mono">358,505</td><td class="mono">3,000,000</td><td class="mono">85,748</td><td class="mono">100,626</td></tr>
<tr><td>Subtitles</td><td class="mono">698 chunks</td><td class="mono">80,932</td><td class="mono">1,879</td><td class="mono">1,660</td></tr>
</table>
<p class="small" style="margin-top:20px">Sentence counts. Web training capped at 3M.</p>
</div>
<div class="a4" style="flex:1;display:flex;flex-direction:column;gap:20px">
<div class="card" style="padding:28px 32px"><h3>A whole document goes to one split</h3><p>A hash of the document id decides: sentences of one article can never be in both train and test.</p></div>
<div class="card" style="padding:28px 32px"><h3>Leak-free merge</h3><p>Any training sentence found in any source’s validation or test set is removed.</p></div>
<div class="card" style="padding:28px 32px"><h3>Test once</h3><p>All tuning on validation; the test sets were read once, at the end.</p></div>
</div>
</div>
<aside>Speaker: Elmin. If we split by sentence, near-identical sentences from the same article would land in both train and test and inflate the result. So the split is by document and was fixed with a seed before training. When merging the three sources we removed every training sentence that appears in any validation or test set: that took out about 136 thousand web copies, mostly of Wikipedia.</aside>
</section>'''
S["styles"]='''<section id="styles" style="padding:128px" data-transition="fade" lang="en">
<div class="glow-a"></div>
<div style="position:relative">
<p class="eyebrow a1">Data · typing styles</p>
<h2 class="title a2">One correct sentence, six ways to type it: the model learns from all of them.</h2>
</div>
<div class="a3" style="position:relative;margin-top:64px">
<table class="tbl" style="font-size:32px">
<tr><th style="width:460px">Style</th><th>What the user types</th></tr>
<tr><td>standard</td><td>Seherde sirin cay icdik</td></tr>
<tr><td>sh / ch / gh</td><td>Sheherde shirin chay ichdik</td></tr>
<tr><td>a for ə</td><td>Saharda sirin cay icdik</td></tr>
<tr><td>w for ş</td><td>Weherde wirin cay icdik</td></tr>
<tr><td>mixed, partly correct</td><td>Şeherde sirin çay icdik</td></tr>
<tr><td>English words added</td><td>Seherde <span class="v">meeting</span>-den sonra sirin cay icdik</td></tr>
</table>
</div>
<p class="lead a4" style="font-size:28px">All must become <span class="t">Şəhərdə şirin çay içdik</span>. English words must stay untouched, and letters already typed correctly must never be broken.</p>
<aside>Speaker: Elmin. Real users do not all type the same way, so from one correct sentence we generate inputs in several styles, freshly at every training step. The w style is handled by a fixed rule before the model, because in Azerbaijani a w can only be ş. We insert English words so the model learns to leave them alone.</aside>
</section>'''
S["task"]=f'''<section id="task" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Method · task formulation</p>
<h2 class="title a2">Not translation: one small decision per letter.</h2>
<div class="a3" style="display:flex;gap:10px;margin-top:64px;align-items:flex-start">
<div style="display:flex;flex-direction:column;gap:14px;width:150px;padding-top:28px">
<p class="small">input</p><p class="small" style="margin-top:52px">decision</p><p class="small" style="margin-top:42px">output</p>
</div>
{"".join(cells)}
</div>
<div class="a4" style="display:flex;gap:24px;margin-top:56px">
<div class="card" style="flex:1;padding:28px 32px"><h3>3 classes</h3><p>keep, convert (e→ə, s→ş …), delete (the h of sh, ch, gh). Cross-entropy loss.</p></div>
<div class="card" style="flex:1;padding:28px 32px"><h3>Masked argmax</h3><p>Only legal decisions per letter: an “r” never changes, the model cannot invent letters.</p></div>
<div class="card" style="flex:1;padding:28px 32px"><h3>Two-sided context</h3><p>Every decision sees the whole sentence around it.</p></div>
</div>
<aside>Speaker: Ramil. Instead of generating new text, which can hallucinate, we tag every letter with one of three decisions. Convert turns e into ə or s into ş; delete removes the h of sh, ch and gh. At prediction time we mask the decisions that are impossible for that letter and pick the most likely of the rest. So the output keeps every letter that should not change.</aside>
</section>'''
def mcard(cls,chip,chipcls,name,arch,params,pcolor,acc,ms,border=""):
    return f'''<div class="card {cls}" style="flex:1{border}">
<p class="{chipcls}" style="display:inline-block">{chip}</p>
<h3 style="margin-top:24px;font-size:40px">{name}</h3>
<p>{arch}</p>
<p class="num" style="margin-top:28px;font-size:48px;color:{pcolor}">{params}</p><p class="small">parameters</p>
<p class="num" style="margin-top:18px;font-size:48px">{acc}</p><p class="small">word accuracy (test, Wikipedia)</p>
<p class="num" style="margin-top:18px;font-size:48px">{ms}</p><p class="small">per sentence, CPU, PyTorch</p>
</div>'''
S["models"]=f'''<section id="models" style="padding:128px" data-transition="fade" lang="en">
<div class="glow-b"></div>
<div style="position:relative">
<p class="eyebrow a1">Method · three model families</p>
<h2 class="title a2">A small recurrent model ties a pretrained model 55× its size.</h2>
</div>
<div style="position:relative;display:flex;gap:32px;margin-top:56px">
{mcard("a3","chosen","pill","Character BiLSTM","from scratch · 3 layers · 256 per direction","3.96M","#2DD4BF","98.75%","44 ms",";border-color:#14B8A6")}
{mcard("a4","from scratch","chip","Character Transformer","6 encoder layers · d=256","4.9M","#A5B4FC","98.63%","21 ms")}
{mcard("a5","pretrained, fine-tuned","chip","ByT5-small encoder","byte-level · tagging head","217.7M","#FBBF24","98.68%","683 ms")}
</div>
<aside>Speaker: Ramil. We compared three families on the same data and the same held-out test set. All three are within 0.12 points of each other, which is the size of the seed-to-seed variation we measured, so we call it a tie; size and speed decided. The BiLSTM is 55 times smaller than ByT5 and 15 times faster on a CPU. Why is it this good? The decision depends mostly on nearby letters and words, a bidirectional LSTM captures that very efficiently, and we have millions of training sentences.</aside>
</section>'''
def tcard(cls,num,color,text): return f'<div class="card {cls}"><p class="num" style="color:{color}">{num}</p><p class="small" style="margin-top:8px">{text}</p></div>'
S["training"]=f'''<section id="training" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Method · training on a 20 GB GPU slice</p>
<h2 class="title a2">Built for the compute: resumable, mixed precision, early stopping.</h2>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:56px">
{tcard("a3","20 GB","#2DD4BF","A100 MIG slice (2g.20gb), shared with the cohort")}
{tcard("a3","bf16","#2DD4BF","mixed precision; AdamW, warm-up + cosine schedule")}
{tcard("a3","5 h 09 m","#2DD4BF","training time of the final BiLSTM (v2)")}
{tcard("a4","6.4 GB","#A5B4FC","ByT5 peak memory after gradient checkpointing (it ran out of memory before)")}
{tcard("a4","auto-resume","#A5B4FC","jobs stop at 7 h 45 m and requeue themselves from the last checkpoint")}
{tcard("a4","3 seeds","#A5B4FC","final setups retrained with seeds 42/43/44: spread ±0.01 on standard text")}
</div>
<p class="lead a5" style="font-size:28px">A Slurm job queue ran data preparation, training, evaluation and export in sequence, overnight.</p>
<aside>Speaker: Ramil. Everything is shaped by the shared 20 GB GPU slice. Mixed precision halves memory; ByT5 first ran out of memory, so we turned on gradient checkpointing and the peak dropped to 6.4 GB. Jobs have a time limit, so training saves checkpoints and requeues itself, which let long runs go unattended overnight. Early stopping on validation word accuracy keeps the best checkpoint. We retrained the final setups with three seeds to know how much of a difference is noise.</aside>
</section>'''
S["results"]=f'''<section id="results" class="withfoot" data-transition="fade" lang="en">
<p class="eyebrow a1">Evaluation · headline result</p>
<h2 class="title a2">Neural models cut wrong sentences from one in three to about one in nine.</h2>
<div class="a3" style="display:flex;flex-direction:column;gap:22px;margin-top:56px">
{hbars([("Word frequency",67.42,"#3F3F4A"),("Bigram",71.85,"#3F3F4A"),("Char Transformer",87.90,"#818CF8"),("ByT5-small encoder",88.43,"#FBBF24"),("Char BiLSTM",88.95,"#2DD4BF")])}
</div>
<p class="small a4" style="margin-top:20px;margin-left:444px">Sentences restored fully correctly (%), held-out Wikipedia test set, 36,890 sentences.</p>
<div class="a5" style="display:flex;gap:24px;margin-top:36px">
<div class="card" style="flex:1;padding:24px 32px"><p class="body"><b style="color:#F4F4F5">Word accuracy:</b> word frequency 96.05 · bigram 96.66 · Transformer 98.63 · ByT5 98.68 · <span class="t">BiLSTM 98.75</span></p></div>
</div>
<div class="footer"><span>Doing nothing leaves 31.7% of words correct. Test set read once, after all tuning.</span><span>13</span></div>
<aside>Speaker: Elmir. Word accuracy hides the difference: every method gets more than 96% of words right. The honest measure for a user is the whole sentence: with a frequency dictionary only two sentences in three are fully right, with the BiLSTM almost nine in ten. The three neural models are within about one point of each other on sentences; the BiLSTM is the best and also the smallest.</aside>
</section>'''
rows=[]
for i,(n,a,b) in enumerate([("standard",98.80,98.58),("sh / ch / gh",81.66,98.50),("a for ə",58.53,97.53),("mixed",78.51,98.19)]):
    fa=str(round(a,1)); fb=str(round(b,1))
    rows.append(f'''<div style="display:flex;align-items:center;gap:24px">
<p class="body" style="width:320px">{n}</p>
<div style="flex:1;display:flex;flex-direction:column;gap:8px">
<div style="display:flex;align-items:center;gap:16px"><div style="width:900px;height:30px;background:#16161C;border-radius:6px"><div class="bar" style="width:{a:.1f}%;height:30px;border-radius:6px;background:#4B4B57;animation-delay:{.5+i*.15:.2f}s"></div></div><p class="small mono" style="width:120px">{fa}%</p></div>
<div style="display:flex;align-items:center;gap:16px"><div style="width:900px;height:30px;background:#16161C;border-radius:6px"><div class="bar" style="width:{b:.1f}%;height:30px;border-radius:6px;background:#2DD4BF;animation-delay:{.58+i*.15:.2f}s"></div></div><p class="small mono t" style="width:120px;font-weight:600">{fb}%</p></div>
</div></div>''')
S["robust"]=f'''<section id="robust" class="withfoot" data-transition="fade" lang="en">
<p class="eyebrow a1">Evaluation · robustness</p>
<h2 class="title a2">Training on many typing styles fixed the model’s blind spots.</h2>
<div class="a3" style="display:flex;gap:32px;margin-top:44px;align-items:center">
<span style="display:inline-block;width:28px;height:16px;background:#4B4B57;border-radius:4px"></span><p class="small">trained on standard typing only</p>
<span style="display:inline-block;width:28px;height:16px;background:#2DD4BF;border-radius:4px;margin-left:24px"></span><p class="small">final model, all styles</p>
</div>
<div class="a4" style="display:flex;flex-direction:column;gap:26px;margin-top:32px">
{"".join(rows)}
</div>
<div class="a5" style="display:flex;gap:24px;margin-top:36px">
<div class="card" style="flex:1;padding:24px 32px"><p class="body">English words broken: <b class="dim">5.7%</b> → <b class="t">0.0%</b></p></div>
<div class="card" style="flex:1;padding:24px 32px"><p class="body">w for ş (rule + model): <b class="t">98.7%</b> word accuracy</p></div>
</div>
<div class="footer"><span>Word accuracy, 5,000 held-out test sentences per style.</span><span>14</span></div>
<aside>Speaker: Elmir. The first model had only seen standard typing. When people type sh, or a for ə, it dropped to 82% and 59%. After training on all styles every style is above 97.5%, and English words are no longer broken. The price is small: 0.2 points on clean standard text. Seed reruns vary by 0.2 to 0.3 points on the hard styles, far below gains of 17 and 39 points.</aside>
</section>'''
S["real"]=f'''<section id="real" class="withfoot" data-transition="fade" lang="en">
<div class="glow-a"></div>
<div style="position:relative">
<p class="eyebrow a1">Evaluation · real messages</p>
<h2 class="title a2">On our team’s real messages, 98.4% of words come out right.</h2>
</div>
<div class="a3" style="position:relative;display:flex;flex-direction:column;gap:22px;margin-top:72px">
{hbars([("Doing nothing",34.38,"#3F3F4A"),("First model (standard only)",97.01,"#4B4B57"),("Final model, as shipped",98.44,"#2DD4BF")])}
</div>
<p class="small a4" style="position:relative;margin-top:20px;margin-left:444px">Word accuracy on 66 real messages written by a team member; corrected versions written by hand.</p>
<div class="a5" style="position:relative;display:flex;gap:24px;margin-top:48px">
<div class="card" style="flex:1;padding:28px 32px"><p class="body">Messages fully correct: <b class="dim">75.8%</b> → <b class="t">84.8%</b></p></div>
<div class="card" style="flex:1;padding:28px 32px"><p class="body">Existing open tool (aztext) on our Wikipedia validation: <b class="dim">41.9%</b> word accuracy</p></div>
</div>
<div class="footer"><span>Real messages are informal: English words, slang, typos. 66 messages: small, one author.</span><span>15</span></div>
<aside>Speaker: Elmir. Generated test data is clean; real messages are not. So we also tested on 66 real chat messages one of us wrote, with hand-written corrections. The shipped model, the 4 MB file users actually run, gets 98.4% of words and 85% of messages fully right. For comparison, the existing open-source tool reached 42% of words on our Wikipedia validation set. The set is small, so we read it as a sanity check that synthetic results carry over, not as a ranking.</aside>
</section>'''
S["errors"]='''<section id="errors" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Evaluation · what still goes wrong</p>
<h2 class="title a2">Most remaining errors are words with two real spellings.</h2>
<div class="a3" style="margin-top:56px">
<table class="tbl" style="font-size:30px">
<tr><th>Case</th><th>Typed</th><th>Xəttat</th><th>Correct</th><th>Why</th></tr>
<tr><td>two real words</td><td>yeni</td><td>yeni</td><td class="hi">yəni</td><td>both are words; weak context</td></tr>
<tr><td>imperative verb</td><td>goye uc!</td><td>göyə üç!</td><td class="hi">göyə uç!</td><td>imperatives are rare in Wikipedia and web text</td></tr>
<tr><td>English stem + suffix</td><td>teammatelere</td><td>teammatələrə</td><td class="hi">teammatelərə</td><td>the English part changes too</td></tr>
<tr><td>abbreviation</td><td>gpu</td><td>gpü</td><td class="hi">gpu</td><td>looks like an Azerbaijani word</td></tr>
<tr><td>very short context</td><td>sabah seher gorusek</td><td>sabah şəhər görüşək</td><td class="hi">sabah səhər görüşək</td><td>three words; with a final “?” it is right</td></tr>
</table>
</div>
<p class="lead a4" style="font-size:28px">Team-built hard set of 107 sentences from confusable pairs: <span class="t">64 fully right</span>; misses cluster in imperatives (dön, düş, uç) and pairs like şal / sal.</p>
<aside>Speaker: Elmir. We read every error. The biggest group is pairs where both spellings are real words, like yeni and yəni, the most frequent error in the real messages. To probe this, a teammate built a deliberately hard set of 107 sentences from confusable pairs: 64 come out fully right. The failures cluster in two places: imperative verbs such as dön, düş, uç, which are rare in encyclopedic and web text, and noun pairs like şal and sal. These are known weak points we plan to fix: conversational training data rich in imperatives, and a word-level language model to re-rank ambiguous pairs.</aside>
</section>'''
S["deploy"]='''<section id="deploy" style="padding:128px" data-transition="fade" lang="en">
<div class="glow-a"></div>
<div style="position:relative">
<p class="eyebrow a1">Product · deployment</p>
<h2 class="title a2">One 4 MB model, three ways to use it, no server needed.</h2>
</div>
<div style="position:relative;display:flex;gap:28px;margin-top:56px">
<div class="card a3" style="flex:1"><h3>Browser extension</h3><p>Any text field on any site: Ctrl Shift Space or right-click. Runs inside the browser.</p></div>
<div class="card a4" style="flex:1"><h3>Website and demo</h3><p>xettat.vercel.app: try it, download the extension. The model runs on the visitor’s device.</p></div>
<div class="card a5" style="flex:1"><h3>Docker API</h3><p>docker run -p 8000:8000 xettat. CPU only, model inside the image. Tested by CI on every change.</p></div>
</div>
<div class="a6" style="position:relative;display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:40px">
<div><p class="num t">4.0 MB</p><p class="small" style="margin-top:8px">int8 model (from 15.9 MB), 99.95% of decisions unchanged</p></div>
<div><p class="num t">21 ms</p><p class="small" style="margin-top:8px">per sentence in the browser, on our laptop’s CPU</p></div>
<div><p class="num v">0.3 s</p><p class="small" style="margin-top:8px">model load; ~36 MB memory</p></div>
<div><p class="num v">5.4 ms</p><p class="small" style="margin-top:8px">per sentence in the API, one CPU thread</p></div>
</div>
<aside>Speaker: Samir. The trained model is exported to ONNX and quantized to 8-bit integers: 4 MB instead of 16, with 99.95% of decisions unchanged; on every test set it scores within 0.06 points of the full model, except 0.16 on the a-for-ə style, the cost of a deliberately cautious setting. The same file runs in three places: the extension, the website and the Docker API. In the browser it takes 21 ms per sentence on an ordinary laptop, so it feels instant, and nothing leaves the device. The Chrome Web Store does not accept developers from Azerbaijan yet, so we distribute the extension from our site.</aside>
</section>'''
S["extras"]='''<section id="extras" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Product · beyond the model</p>
<h2 class="title a2">Two helpers around the network, clearly kept apart from it.</h2>
<div style="display:flex;gap:32px;margin-top:56px">
<div class="card a3" style="flex:1;padding:48px">
<p class="pill" style="display:inline-block">rule, before the model</p>
<h3 style="margin-top:24px;font-size:40px">w → ş</h3>
<p style="margin-top:12px">The Azerbaijani alphabet has no w, so a w in an Azerbaijani word can only be ş. English words stay.</p>
<p style="font-size:34px;margin-top:32px;font-weight:500"><span class="dim">awagidaki iwler</span> → <span class="t">aşağıdakı işlər</span></p>
<p class="num t" style="margin-top:36px;font-size:56px">98.7%</p><p class="small">word accuracy when every ş is typed as w</p>
</div>
<div class="card a4" style="flex:1;padding:48px">
<p class="pill" style="display:inline-block;background:rgba(248,113,113,.14);color:#F87171">suggestions, website only</p>
<h3 style="margin-top:24px;font-size:40px">Abbreviations and typos</h3>
<p style="margin-top:12px">Suggestions from a 362k-word frequency list, shown as a red underline. Never changed automatically.</p>
<p style="font-size:34px;margin-top:32px;font-weight:500"><span style="text-decoration:underline wavy #F87171;text-underline-offset:8px">slm</span> → <span class="t">salam</span> · <span style="text-decoration:underline wavy #F87171;text-underline-offset:8px">prblem</span> → <span class="t">problem</span></p>
<p class="num t" style="margin-top:36px;font-size:56px">52% · 0.47%</p><p class="small">first suggestion right · correct words flagged by mistake</p>
</div>
</div>
<aside>Speaker: Samir. Two additions that are not deep learning, and we say so openly. The w rule handles the Soviet-era habit of typing ş as w. Typo suggestions come from word frequencies in our corpus; they only underline, the user decides. We tuned them to flag fewer than half a percent of correct words, accepting that only half of the first suggestions are right.</aside>
</section>'''
S["limits"]='''<section id="limits" style="padding:128px" data-transition="fade" lang="en">
<p class="eyebrow a1">Limitations and next steps</p>
<h2 class="title a2">Known weak points, and how we plan to fix them.</h2>
<div style="display:flex;gap:56px;margin-top:64px">
<div class="a3" style="flex:1">
<p class="small" style="margin-bottom:20px">Limitations</p>
<div class="col">
<div class="card" style="padding:28px 32px"><p>Words with two real spellings (yeni / yəni, şal / sal) and imperative verbs (dön, uç): 64 of 107 hard sentences right.</p></div>
<div class="card" style="padding:28px 32px"><p>English words with Azerbaijani suffixes are only partly handled.</p></div>
<div class="card" style="padding:28px 32px"><p>The real-message test set is small (66 messages, one author).</p></div>
</div>
</div>
<div class="a4" style="flex:1">
<p class="small" style="margin-bottom:20px">Next steps</p>
<div class="col">
<div class="card" style="padding:28px 32px;border-color:#14B8A6"><p>Conversational training data rich in imperatives, and a word-level language model to re-rank ambiguous pairs.</p></div>
<div class="card" style="padding:28px 32px;border-color:#14B8A6"><p>A learned spelling corrector that can insert letters (sequence-to-sequence).</p></div>
<div class="card" style="padding:28px 32px;border-color:#14B8A6"><p>Store release (Edge Add-ons) and a larger real-user test set from many writers.</p></div>
</div>
</div>
</div>
<aside>Speaker: Elmir. Say plainly what does not work yet: these follow directly from the error analysis on the previous slide. Then three next steps, each tied to one limitation. Hand over to questions.</aside>
</section>'''
S["close"]=f'''<section id="close" style="padding:128px" lang="en">
<div class="glow-a breathe"></div>
<div class="glow-b breathe"></div>
<div style="position:relative;display:flex;flex-direction:column;height:824px;justify-content:center">
<p class="eyebrow a1">Thank you</p>
<h2 class="a2" style="font-size:120px;font-weight:800;letter-spacing:-.045em;line-height:1.02">Questions?</h2>
<p class="a3 dim" style="font-size:44px;line-height:1.3;font-weight:600;margin-top:40px;font-family:'Inter Tight','Inter',Arial,sans-serif">sabah seher gorusek?</p>
<p class="restored-in grad" style="font-size:44px;line-height:1.3;font-weight:600;font-family:'Inter Tight','Inter',Arial,sans-serif;width:900px">sabah səhər görüşək?</p>
<div class="a4" style="display:flex;gap:64px;margin-top:80px">
<div><p class="small">Try it</p><p class="body" style="color:#F4F4F5;font-weight:600">xettat.vercel.app</p></div>
<div><p class="small">Code</p><p class="body" style="color:#F4F4F5;font-weight:600">github.com/Hasanov57/Xettat</p></div>
<div><p class="small">Team 14</p><p class="body" style="color:#F4F4F5;font-weight:600">{NAMES}</p></div>
</div>
</div>
<aside>Everyone. Thank the jury; each of us can take questions on any part.</aside>
</section>'''
for k,v in S.items(): (P/f"{k}.html").write_text(v)
print(len(S),"slides written")
