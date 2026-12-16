import json, base64, io
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="/home/claude/Xettat/runs/"
def curve(run):
    batch=int(next(l.split(":")[1] for l in open(R+run+"/config.yaml") if l.strip().startswith("batch_size")))
    xs,ys=[],[]
    for l in open(R+run+"/metrics.jsonl"):
        r=json.loads(l)
        if "val_word_acc" in r: xs.append(r["step"]*batch/1e6); ys.append(100*r["val_word_acc"])
    return xs,ys
INK,INK2,GRID="#F4F4F5","#A1A1AA","#2A2A33"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":15,"axes.edgecolor":"#3F3F4A","axes.labelcolor":INK2,
 "xtick.color":INK2,"ytick.color":INK2,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,
 "grid.color":GRID,"grid.linewidth":1,"axes.axisbelow":True})
fig,ax=plt.subplots(figsize=(9.6,5.6),dpi=110)
fig.patch.set_alpha(0); ax.set_facecolor("none")
for run,lab,c in [("byt5_v1","ByT5 217.7M*","#FBBF24"),("transformer_v1","Transformer 4.9M","#818CF8"),("bilstm_v1","BiLSTM 3.96M","#2DD4BF")]:
    x,y=curve(run); ax.plot(x,y,color=c,lw=3)
    i=max(range(len(y)),key=y.__getitem__); ax.plot([x[i]],[y[i]],"o",color=c,ms=8,mec="#0B0B0F",mew=2)
    off={"transformer_v1":(10,-26),"bilstm_v1":(10,10)}.get(run,(10,0)); ax.annotate(lab,(x[-1],y[-1]),xytext=off,textcoords="offset points",color=c,fontsize=15,va="center",fontweight="bold")
ax.set_xlim(0,20); ax.set_ylim(96,99.4)
ax.set_xlabel("training sentences seen (millions)"); ax.set_ylabel("validation word accuracy (%)")
fig.text(0.13,0.005,"* ByT5 validated on a 2,000-sentence subset, reads ≈0.4 pt high",color=INK2,fontsize=12)
fig.tight_layout(rect=(0,0.04,0.86,1))
buf=io.BytesIO(); fig.savefig(buf,format="png",transparent=True); open("/tmp/fig_dark.png","wb").write(buf.getvalue())
open("/home/claude/deckgen/fig_dark.b64","w").write(base64.b64encode(buf.getvalue()).decode())
print(len(buf.getvalue())//1024,"KB")
