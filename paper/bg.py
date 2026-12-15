import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle
fig=plt.figure(figsize=(8.27,11.69));fig.patch.set_facecolor("#F3F7F2")
ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,8.27);ax.set_ylim(0,11.69);ax.axis("off")
for x in np.arange(0.4,8.27,0.4):ax.plot([x,x],[0,11.69],c="#E2EBE1",lw=0.3,zorder=0)
for y in np.arange(0.4,11.69,0.4):ax.plot([0,8.27],[y,y],c="#E6EEE5",lw=0.3,zorder=0)
rng=np.random.default_rng(25233092)
def treeband(y0,y1):
    # small tree-node glyphs (AST motif): square nodes joined by thin edges
    for x in np.arange(0.45,7.9,0.34):
        for y in np.arange(y0,y1,0.3):
            if rng.random()<0.45:
                ax.add_patch(Rectangle((x,y),0.11,0.11,fc="none",ec=rng.choice(["#B9D3C2","#C9D5E8","#E3D6B8"]),lw=0.8))
                if rng.random()<0.5: ax.plot([x+0.11,x+0.34],[y+0.055,y+0.055],c="#D3E2D6",lw=0.6)
treeband(10.95,11.4);treeband(0.28,0.72)
ax.add_patch(Rectangle((0.3,0.3),7.67,11.09,fc="none",ec="#7FA58C",lw=0.8))
ax.add_patch(Rectangle((0.34,0.34),7.59,11.01,fc="none",ec="#C3B58A",lw=0.4))
fig.savefig("bg.png",dpi=110)
