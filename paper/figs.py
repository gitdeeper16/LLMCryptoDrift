import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, PathPatch
from matplotlib.path import Path
import numpy as np, json
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10})
NAVY="#1F2D5A"; PASS="#2E8B57"; FAIL="#C0392B"; IND="#E0A81A"; GRY="#6B7280"; LG="#F4F6FA"; VIO="#6A4C9C"; BLU="#2F6DB5"
VC={"PASS":PASS,"FAIL":FAIL,"INDET":IND}
def canvas(w,h,xl,yl):
    fig,ax=plt.subplots(figsize=(w,h),facecolor="white"); ax.set_xlim(0,xl); ax.set_ylim(0,yl); ax.axis("off"); return fig,ax
def box(ax,x,y,w,h,txt="",ec=NAVY,fc="white",fs=9,bold=False,tc="black",lw=1.6):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.12",fc=fc,ec=ec,lw=lw))
    if txt: ax.text(x+w/2,y+h/2,txt,ha="center",va="center",fontsize=fs,fontweight="bold" if bold else "normal",color=tc,linespacing=1.25)
def arr(ax,p,q,c="#555",lw=1.5): ax.add_patch(FancyArrowPatch(p,q,arrowstyle="-|>",mutation_scale=13,color=c,lw=lw,shrinkA=0,shrinkB=0))
def save(fig,n): fig.savefig(f"figures/{n}.png",dpi=300,bbox_inches="tight",pad_inches=0.15,facecolor="white"); plt.close(fig)
def title(ax,x,y,t): ax.text(x,y,t,ha="center",fontsize=12.5,color=NAVY,fontweight="bold")

# ---- data (from the v0.2 manuscript) ----
tot={"v0.1":[21,10,5],"v0.2":[16,2,18]}
cells=[("T1","P1",[6,0,0],[3,1,2]),("T1","P2",[6,0,0],[0,0,6]),("T2","P1",[3,0,3],[2,0,4]),("T2","P2",[6,0,0],[2,0,4]),("T3","P1",[0,6,0],[5,0,1]),("T3","P2",[0,4,2],[4,1,1])]
TM=np.array([[7,1,13],[8,0,2],[1,1,3]])
assert TM.sum()==36 and list(TM.sum(1))==tot["v0.1"] and list(TM.sum(0))==tot["v0.2"]
assert [sum(c[2][i] for c in cells) for i in range(3)]==tot["v0.1"] and [sum(c[3][i] for c in cells) for i in range(3)]==tot["v0.2"]
pertask={t:([sum(c[2][i] for c in cells if c[0]==t) for i in range(3)],[sum(c[3][i] for c in cells if c[0]==t) for i in range(3)]) for t in ("T1","T2","T3")}
print(pertask)
po=np.trace(TM)/36; pe=(TM.sum(1)*TM.sum(0)).sum()/36**2; kappa=(po-pe)/(1-pe)
stats={"po":po,"pe":pe,"kappa":kappa,"pertask":pertask}
json.dump({k:(v if k=="pertask" else float(v)) for k,v in stats.items()},open("stats.json","w")); print(stats)
def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return c-h,c+h

# F1 pipeline
fig,ax=canvas(12.5,7.2,12.5,7.2); title(ax,6.25,6.95,"LLMCryptoDrift pipeline: generation, extraction and verdict")
box(ax,0.2,5.0,3.3,1.5,"Task specification\n(algorithm, parameter_set,\nhybrid_components)\n+ prompt level P1 / P2",NAVY,"#EEF1F8",8.8,True)
box(ax,0.2,2.9,3.3,1.5,"System prompt\npinned file + SHA-256\ntemperature 0.7\nseeds 1001 to 1006",NAVY,"#EEF1F8",8.8,True)
box(ax,4.3,3.8,2.7,2.0,"Generator\nsingle LLM\n(constant across\nall 36 runs)",VIO,"#F2EEF9",9.2,True)
box(ax,7.8,3.8,2.5,2.0,"36 immutable\nartifacts\nartifact.py\nraw_response.txt\nmeta.json",NAVY,"#FFF7E8",8.8,True)
arr(ax,(3.5,5.75),(4.3,5.1)); arr(ax,(3.5,3.65),(4.3,4.4)); arr(ax,(7.0,4.8),(7.8,4.8))
box(ax,0.2,0.3,5.3,1.9,"",BLU,"#EEF4FC"); ax.text(2.85,1.95,"AST Analyzer",ha="center",fontsize=10.5,fontweight="bold",color=BLU)
ax.text(0.4,1.5,"v0.1: top-level ALGORITHM / PARAMETER_SET,\n         silent fallback inside try/except",fontsize=8.3,va="center")
ax.text(0.4,0.78,"v0.2 adds: import resolution, class recognition, constructor\n         arguments, variable chains, aliases, T3 hybrid parser",fontsize=8.3,va="center")
box(ax,6.1,0.3,2.9,1.9,"L1 Verifier\ndecision table\nexit code 0 / 1 / 2",BLU,"#EEF4FC",9.2,True)
arr(ax,(5.5,1.25),(6.1,1.25),BLU)
for i,(v,e) in enumerate((("PASS","0"),("FAIL","1"),("INDETERMINATE","2"))):
    k=v if v!="INDETERMINATE" else "INDET"; box(ax,9.8,1.65-i*0.7+0.0,2.5,0.55,f"{v}  (exit {e})",VC[k],VC[k],8.6,True,"white")
arr(ax,(9.0,1.25),(9.8,1.25),BLU)
arr(ax,(9.05,3.8),(9.05,3.2),GRY); ax.plot([9.05,2.85],[3.2,3.2],c=GRY,lw=1.5,ls="--"); arr(ax,(2.85,3.2),(2.85,2.22),GRY)
ax.text(6.0,3.35,"evaluation only: no re-generation between v0.1 and v0.2",fontsize=8.3,color=GRY,ha="center",style="italic")
save(fig,"Figure_01_Pipeline")

# F2 factorial design
fig,ax=canvas(12,5.8,12,5.8); title(ax,6,5.55,"Factorial design: 3 tasks x 2 prompt levels x 6 runs = 36 artifacts")
tasks=[("T1","ML-KEM\n(FIPS 203)"),("T2","ML-DSA\n(FIPS 204)"),("T3","Hybrid\nML-KEM-768 + X25519")]
for i,(t,d) in enumerate(tasks):
    x=3.2+i*2.9; box(ax,x,4.2,2.7,0.9,f"{t}: {d}",NAVY,NAVY,8.6,True,"white")
    for j,p in enumerate(("P1 (high specification)","P2 (medium specification)")):
        y=3.15-j*1.5; box(ax,x,y,2.7,1.15,"",NAVY,"#EEF1F8")
        ax.text(x+1.35,y+0.9,p,ha="center",fontsize=8.2,fontweight="bold",color=NAVY)
        for r in range(6): box(ax,x+0.12+r*0.43,y+0.15,0.36,0.5,str(r+1),GRY,"white",8,False)
ax.text(0.2,3.7,"Task and prompt\n(rows) share one\ntask_spec; prompts\ndiffer only in\nguidance",fontsize=8.4,va="center",color=NAVY)
ax.text(6,0.05,"Six runs per cell, seeds 1001 to 1006. Each cell = 6 artifacts; 6 cells x 6 = 36.",ha="center",fontsize=9,color=NAVY,style="italic")
save(fig,"Figure_03_Design")

# F3 layers of compliance
fig,ax=canvas(12,6.6,12,6.6); title(ax,6,6.35,"What each layer can establish about an artifact")
L=[("Declaration layer (v0.1)","Top-level ALGORITHM and PARAMETER_SET strings;\nno silent fallback inside try/except","Declared compliance",BLU,4.7),
("Evidence layer (v0.2)","Imports, class constructors, constructor arguments,\nvariable chains, aliases, hybrid grammar","Evidenced compliance",VIO,3.0),
("Runtime layer (out of scope)","Executes without error; correct ML-KEM / ML-DSA\nbehaviour; shared-secret agreement; hybrid equivalence","Not measured",GRY,1.3)]
for t,d,s,c,y in L:
    box(ax,0.2,y,7.0,1.35,"",c,"white"); ax.text(0.4,y+1.02,t,fontsize=9.6,fontweight="bold",color=c); ax.text(0.4,y+0.4,d,fontsize=8.4,va="center")
    box(ax,7.5,y+0.25,2.2,0.85,s,c,c,8.6,True,"white")
arr(ax,(3.7,4.7),(3.7,4.38),GRY); arr(ax,(3.7,3.0),(3.7,2.68),GRY)
box(ax,10.0,3.0,1.85,3.05,"",NAVY,"#FFF7E8"); ax.text(10.92,5.75,"Verdict",ha="center",fontsize=9.2,fontweight="bold",color=NAVY)
for i,(k,t) in enumerate((("PASS","PASS"),("FAIL","FAIL"),("INDET","INDETERMINATE"))): box(ax,10.12,5.0-i*0.75,1.6,0.6,t,VC[k],VC[k],7.4 if k=="INDET" else 8.6,True,"white")
ax.text(6,0.45,"PASS means the available static evidence is consistent with the declaration and the task specification;\nit does not prove runtime or cryptographic correctness.",ha="center",fontsize=8.8,color=NAVY,style="italic")
save(fig,"Figure_02_Layers")

# F4 verdict distribution
fig,ax=plt.subplots(figsize=(8.4,5.4),facecolor="white"); ax.set_facecolor(LG); ax.grid(axis="y",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
w=0.24
for i,(k,c) in enumerate((("PASS",PASS),("FAIL",FAIL),("INDETERMINATE",IND))):
    for j,v in enumerate(("v0.1","v0.2")):
        val=tot[v][i]; ax.bar(j+(i-1)*(w+0.03),val,w,color=c,ec="#222",zorder=3,label=k if j==0 else None); ax.text(j+(i-1)*(w+0.03),val+0.4,str(val),ha="center",fontweight="bold")
ax.set_xticks([0,1]); ax.set_xticklabels(["v0.1\n(declared compliance)","v0.2\n(implementation evidence)"],fontweight="bold"); ax.set_ylabel("Number of artifacts (n = 36)"); ax.set_ylim(0,25)
ax.legend(frameon=True,facecolor="white",loc="upper right"); ax.set_title("Verdict distribution, v0.1 versus v0.2 (same 36 artifacts)",color=NAVY,fontweight="bold")
for s in ("top","right"): ax.spines[s].set_visible(False)
save(fig,"Figure_04_Verdicts")

# F5 per-cell stacked
fig,axs=plt.subplots(1,2,figsize=(12,5.2),facecolor="white",sharey=True)
for ax,idx,v in zip(axs,(2,3),("v0.1","v0.2")):
    ax.set_facecolor(LG); ax.grid(axis="y",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
    labs=[f"{c[0]}\n{c[1]}" for c in cells]; bottom=np.zeros(6)
    for i,(k,col) in enumerate((("PASS",PASS),("FAIL",FAIL),("INDETERMINATE",IND))):
        vals=np.array([c[idx][i] for c in cells]); ax.bar(labs,vals,bottom=bottom,color=col,ec="#222",width=0.62,zorder=3,label=k)
        for x,(a,b) in enumerate(zip(vals,bottom)):
            if a: ax.text(x,b+a/2,str(a),ha="center",va="center",color="white",fontweight="bold")
        bottom+=vals
    ax.set_title(f"{v}: verdicts per task and prompt cell",color=NAVY,fontweight="bold",fontsize=10.5); ax.set_ylim(0,6.6)
    for s in ("top","right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel("Artifacts per cell (n = 6)"); axs[1].legend(frameon=True,facecolor="white",loc="upper right",fontsize=8.5,ncol=3,bbox_to_anchor=(1,1.0))
save(fig,"Figure_11_Cells")

# F6 per-task (corrected)
fig,axs=plt.subplots(1,2,figsize=(12,5.2),facecolor="white",sharey=True)
for ax,idx,v in zip(axs,(0,1),("v0.1","v0.2")):
    ax.set_facecolor(LG); ax.grid(axis="y",color="#C9CFDA",zorder=0); ax.set_axisbelow(True); bottom=np.zeros(3)
    for i,(k,col) in enumerate((("PASS",PASS),("FAIL",FAIL),("INDETERMINATE",IND))):
        vals=np.array([pertask[t][idx][i] for t in ("T1","T2","T3")]); ax.bar(["T1","T2","T3"],vals,bottom=bottom,color=col,ec="#222",width=0.6,zorder=3,label=k)
        for x,(a,b) in enumerate(zip(vals,bottom)):
            if a: ax.text(x,b+a/2,str(a),ha="center",va="center",color="white",fontweight="bold")
        bottom+=vals
    ax.set_title(f"{v}: verdicts per task (n = 12 per task)",color=NAVY,fontweight="bold",fontsize=10.5); ax.set_ylim(0,13)
    for s in ("top","right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel("Artifacts"); axs[1].legend(frameon=True,facecolor="white",loc="upper center",fontsize=8.5,bbox_to_anchor=(0.5,-0.08),ncol=3)
save(fig,"Figure_10_PerTask")

# F7 transition matrix
fig,ax=plt.subplots(figsize=(7.6,5.8),facecolor="white")
im=ax.imshow(TM,cmap="GnBu",vmin=0,vmax=15)
for i in range(3):
    for j in range(3): ax.text(j,i,str(TM[i,j]),ha="center",va="center",fontsize=16,fontweight="bold",color="white" if TM[i,j]>=8 else "#111")
ax.set_xticks(range(3)); ax.set_xticklabels(["v0.2 PASS","v0.2 FAIL","v0.2 INDET"]); ax.set_yticks(range(3)); ax.set_yticklabels(["v0.1 PASS (21)","v0.1 FAIL (10)","v0.1 INDET (5)"])
ax.set_xticks(np.arange(-.5,3,1),minor=True); ax.set_yticks(np.arange(-.5,3,1),minor=True); ax.grid(which="minor",color="white",lw=2); ax.tick_params(which="minor",length=0)
ax.set_title("Transition matrix v0.1 to v0.2 (n = 36)",color=NAVY,fontweight="bold"); cb=plt.colorbar(im,ax=ax,fraction=0.046,pad=0.04); cb.set_label("Count")
ax.text(0.5,-0.14,"Diagonal (stable verdicts): 7 + 0 + 3 = 10 of 36",transform=ax.transAxes,ha="center",fontsize=9,color=NAVY,style="italic")
save(fig,"Figure_05_Transition")

# F8 sankey
fig,ax=plt.subplots(figsize=(12,6.4),facecolor="white"); ax.set_xlim(0,12); ax.set_ylim(0,8); ax.axis("off")
sc=0.19; gap=0.35; src=["PASS","FAIL","INDET"]; dst=["PASS","FAIL","INDET"]
sy={}; y=7.6
for i,k in enumerate(src): h=TM[i].sum()*sc; sy[k]=(y-h,y); y=y-h-gap
dy={}; y=7.6
for j,k in enumerate(dst): h=TM[:,j].sum()*sc; dy[k]=(y-h,y); y=y-h-gap
xl,xr=2.2,9.8
so={k:sy[k][1] for k in src}; do={k:dy[k][1] for k in dst}
for i,s in enumerate(src):
    for j,d in enumerate(dst):
        n=TM[i,j]
        if n==0: continue
        h=n*sc; y0t=so[s]; y0b=y0t-h; y1t=do[d]; y1b=y1t-h; so[s]-=h; do[d]-=h
        P=Path([(xl,y0t),((xl+xr)/2,y0t),((xl+xr)/2,y1t),(xr,y1t),(xr,y1b),((xl+xr)/2,y1b),((xl+xr)/2,y0b),(xl,y0b),(xl,y0t)],[1,4,4,4,2,4,4,4,79])
        ax.add_patch(PathPatch(P,fc=VC[s],ec="none",alpha=0.38))
        ax.text(xl+0.55+0.5*j,(y0t+y0b)/2,str(n),ha="center",va="center",fontsize=10,fontweight="bold",bbox=dict(boxstyle="round,pad=0.15",fc="white",ec=VC[s],lw=1))
for k in src: a,b=sy[k]; ax.add_patch(Rectangle((xl-0.35,a),0.35,b-a,fc=VC[k],ec="#222")); ax.text(xl-0.5,(a+b)/2,f"v0.1 {k} ({int(TM[src.index(k)].sum())})",ha="right",va="center",fontweight="bold")
for k in dst: a,b=dy[k]; ax.add_patch(Rectangle((xr,a),0.35,b-a,fc=VC[k],ec="#222")); ax.text(xr+0.5,(a+b)/2,f"v0.2 {k} ({int(TM[:,dst.index(k)].sum())})",ha="left",va="center",fontweight="bold")
ax.set_title("Transition flow v0.1 to v0.2 (n = 36); band colour = v0.1 verdict",color=NAVY,fontweight="bold")
save(fig,"Figure_06_Flow")

# F9 semantic classes
cls=[("PASS to PASS","Stable",7,PASS),("PASS to FAIL","New confirmed contradiction (Kyber768)",1,FAIL),("PASS to INDET","No longer provable",13,IND),("FAIL to PASS","Hybrid declaration interpretation (T3)",8,PASS),("FAIL to INDET","Grammar unrecognised / not safely parsable",2,IND),("INDET to INDET","Unresolved in both versions",3,IND),("INDET to FAIL","Contradiction newly confirmable",1,FAIL),("INDET to PASS","Use site resolvable under v0.2",1,PASS)]
fig,ax=plt.subplots(figsize=(11,5.4),facecolor="white"); ax.set_facecolor(LG); ax.grid(axis="x",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
ys=np.arange(len(cls))[::-1]
ax.barh(ys,[c[2] for c in cls],color=[c[3] for c in cls],ec="#222",height=0.62,zorder=3)
for y,c in zip(ys,cls): ax.text(c[2]+0.25,y,f"{c[2]}   {c[1]}",va="center",fontsize=9)
ax.set_yticks(ys); ax.set_yticklabels([c[0] for c in cls]); ax.set_xlim(0,24); ax.set_xlabel("Artifacts"); ax.set_title("Semantic classes of verdict transitions (bar colour = v0.2 verdict)",color=NAVY,fontweight="bold")
for s in ("top","right"): ax.spines[s].set_visible(False)
save(fig,"Figure_07_Classes")

# F10 limitations
lim=[("dynamic_expression_unsupported",9),("ctypes_binding",2),("declaration_in_try_block",2),("api_typo",1),("mechanism_name_incomplete",1),("parse_failure",1),("hybrid_grammar_unrecognized",1),("dynamic_import",1)]
fig,ax=plt.subplots(figsize=(10,5.4),facecolor="white"); ax.set_facecolor(LG); ax.grid(axis="x",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
ys=np.arange(len(lim))[::-1]; ax.barh(ys,[l[1] for l in lim],color=IND,ec="#222",height=0.65,zorder=3)
for y,l in zip(ys,lim): ax.text(l[1]+0.15,y,str(l[1]),va="center",fontweight="bold")
ax.set_yticks(ys); ax.set_yticklabels([l[0] for l in lim],family="DejaVu Sans Mono",fontsize=8.8); ax.set_xlim(0,10.5); ax.set_xlabel("Raw limitation entries among the 18 INDETERMINATE artifacts")
ax.set_title("v0.2 limitation categories (raw entries sum to 18)",color=NAVY,fontweight="bold"); ax.text(10.4,0.1,"T2-P1-run04 carries two labels\n(ctypes_binding and declaration_in_try_block)",ha="right",fontsize=8.4,style="italic",color=NAVY)
for s in ("top","right"): ax.spines[s].set_visible(False)
save(fig,"Figure_08_Limitations")

# F11 limitation -> v0.3 mapping
fig,ax=canvas(12.5,6.4,12.5,6.4); title(ax,6.25,6.15,"Limitation categories and the deferred v0.3 extensions (indicative mapping by name)")
m=[("dynamic_expression_unsupported (9)","f-string and limited .split() evaluation"),("ctypes_binding (2)","ctypes bindings"),("declaration_in_try_block (2)","declaration-inside-try recognition"),("api_typo (1)","API-typo detection"),("dynamic_import (1)","dynamic imports"),("hybrid_grammar_unrecognized (1)",'"Hybrid " prefix parsing'),("mechanism_name_incomplete (1)","none listed (ML-DSA mechanism handling is a separate item)"),("parse_failure (1)","none listed")]
for i,(a,b) in enumerate(m):
    y=5.2-i*0.65; has=not b.startswith("none"); box(ax,0.2,y,4.6,0.5,a,IND,"#FFF7E0",8.2,False); box(ax,7.0,y,5.3,0.5,b,PASS if has else GRY,"#EEF8F2" if has else "#F3F4F6",8.2,False)
    arr(ax,(4.8,y+0.25),(7.0,y+0.25),PASS if has else GRY,1.3)
ax.text(2.5,5.85,"v0.2 abstention category",ha="center",fontsize=9.4,fontweight="bold",color=NAVY); ax.text(9.65,5.85,"Deferred v0.3 extension",ha="center",fontsize=9.4,fontweight="bold",color=NAVY)
save(fig,"Figure_09_V03Map")

# F12 Wilson CIs
fig,axs=plt.subplots(1,2,figsize=(12,5.2),facecolor="white",sharey=True)
for ax,idx,v in zip(axs,(2,3),("v0.1","v0.2")):
    ax.set_facecolor(LG); ax.grid(axis="x",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
    for r,c in enumerate(cells):
        y=5-r; k=c[idx][0]; lo,hi=wilson(k,6); ax.plot([lo,hi],[y,y],color=NAVY,lw=2.4,zorder=3); ax.plot([k/6],[y],"o",color=PASS,ms=9,mec="#222",zorder=4); ax.text(1.03,y,f"{k}/6",va="center",fontsize=9)
    ax.set_yticks(range(6)); ax.set_yticklabels([f"{c[0]} {c[1]}" for c in cells][::-1]); ax.set_xlim(0,1.15); ax.set_xticks([0,.25,.5,.75,1]); ax.set_xlabel("Proportion PASS (point and Wilson 95% interval)")
    ax.set_title(f"{v}",color=NAVY,fontweight="bold")
    for s in ("top","right"): ax.spines[s].set_visible(False)
fig.suptitle("PASS rate per cell with Wilson intervals (n = 6 per cell): descriptive only",color=NAVY,fontweight="bold")
save(fig,"Figure_12_Wilson")

# F13 size histogram (bin counts transcribed from the original figure)
edges=np.linspace(830,6815,10); counts=[2,10,8,5,4,3,2,1,1]; assert sum(counts)==36
fig,ax=plt.subplots(figsize=(9,5.2),facecolor="white"); ax.set_facecolor(LG); ax.grid(axis="y",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
ax.bar(edges[:-1],counts,width=np.diff(edges),align="edge",color="#5B86B5",ec="#222",zorder=3,label="Artifacts per bin")
for e,c in zip(edges[:-1],counts): ax.text(e+(edges[1]-edges[0])/2,c+0.2,str(c),ha="center",fontsize=9,fontweight="bold")
ax.axvline(2100,color="#C0392B",ls="--",lw=2,label="median = 2100 chars",zorder=4); ax.axvline(2700,color="#2E8B57",ls=":",lw=2.4,label="mean = 2700 chars",zorder=4)
ax.set_xlabel("raw_response.txt size (characters)"); ax.set_ylabel("Number of artifacts"); ax.set_ylim(0,12); ax.set_title("Artifact size distribution (n = 36)",color=NAVY,fontweight="bold"); ax.legend(frameon=True,facecolor="white")
for s in ("top","right"): ax.spines[s].set_visible(False)
save(fig,"Figure_13_Sizes")

# F14 duration boxplot (summary statistics transcribed from the original figure)
bx=[dict(label="T1\n(n = 12)",whislo=1500,q1=1975,med=2400,q3=2800,whishi=3300,fliers=[]),dict(label="T2\n(n = 12)",whislo=1500,q1=2100,med=2700,q3=3500,whishi=5300,fliers=[]),dict(label="T3\n(n = 12)",whislo=3500,q1=3975,med=4400,q3=4900,whishi=5800,fliers=[])]
fig,ax=plt.subplots(figsize=(8.6,5.4),facecolor="white"); ax.set_facecolor(LG); ax.grid(axis="y",color="#C9CFDA",zorder=0); ax.set_axisbelow(True)
b=ax.bxp(bx,patch_artist=True,widths=0.55,medianprops=dict(color="#111",lw=2),boxprops=dict(lw=1.3),showfliers=False)
for p,c in zip(b["boxes"],(PASS,BLU,IND)): p.set_facecolor(c); p.set_alpha(0.75); p.set_zorder(3)
for i,d in enumerate(bx):
    ax.text(i+1.32,d["med"],f"median {d['med']}",va="center",fontsize=8.6)
ax.set_ylabel("Generation duration (ms)"); ax.set_xlabel("Task"); ax.set_ylim(0,6200); ax.set_title("Generation duration per task (n = 36)",color=NAVY,fontweight="bold")
for s in ("top","right"): ax.spines[s].set_visible(False)
save(fig,"Figure_14_Duration")
print("figs ok")
