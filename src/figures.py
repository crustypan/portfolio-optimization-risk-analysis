"""生成七张研究图，统一各 ETF 和策略的配色。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MultipleLocator, PercentFormatter
import numpy as np
import pandas as pd

from .data import ASSETS
from .portfolio import STRATEGIES

FUND=dict(zip(ASSETS,["#23548a","#d18a29","#438e8b","#b5525b","#71569b"]))
STYLE=dict(zip(STRATEGIES,["#677483","#b46c20","#187e72","#394d9a"]))
SHORT={"Equal weight":"Equal weight","60/40":"60/40","Minimum variance":"Min. variance","Maximum Sharpe":"Max. Sharpe"}
FILES=["01-asset-growth","02-correlations","03-efficient-frontier","04-net-growth","05-drawdowns","06-weights-turnover","07-stress-attribution"]


def layout():
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.titlesize":12,
                         "axes.titleweight":"bold","axes.spines.right":False,"axes.spines.top":False,
                         "axes.labelcolor":"#243647","text.color":"#243647","axes.edgecolor":"#a9b3bc",
                         "xtick.color":"#415365","ytick.color":"#415365","axes.axisbelow":True,
                         "grid.color":"#dee4e9","grid.linewidth":.7,"legend.frameon":False,
                         "savefig.facecolor":"white","figure.facecolor":"white"})


def date_axis(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(axis="y")


def lines(ax,df,palette):
    for name in df:
        ax.plot(df.index,df[name],label=SHORT.get(name,name),color=palette[name],lw=1.5)
    date_axis(ax)


STRESS_PERIODS = [
    ("2020-01-01", "2020-03-31", "2020 Q1\nCOVID-19\nsell-off"),
    ("2022-01-01", "2022-12-31", "2022\nRising rates"),
]


def shade(ax, *, label_periods=False):
    for start, end, label in STRESS_PERIODS:
        lo, hi = pd.Timestamp(start), pd.Timestamp(end)
        ax.axvspan(lo, hi, color="#c7cdd4", alpha=.40, zorder=0)
        if label_periods:
            midpoint = mdates.date2num(lo + (hi - lo) / 2)
            ax.text(midpoint, .835, label, transform=ax.get_xaxis_transform(),
                    ha="center", va="top", fontsize=11, fontweight="semibold")


def add_2020_inset(ax, growth):
    start, end, *_ = STRESS_PERIODS[0]
    lo, hi = pd.Timestamp(start), pd.Timestamp(end)
    inset = ax.inset_axes([.062, .39, .21, .27])
    inset.set_facecolor("white")
    for spine in inset.spines.values():
        spine.set_visible(True)
        spine.set_color("#a9b3bc")

    lines(inset, growth.loc[lo:hi], STYLE)
    inset.set_xlim(lo, hi)
    inset.set_title("2020 Q1 detail", fontsize=9, pad=5)
    inset.xaxis.set_major_locator(mdates.MonthLocator())
    inset.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    inset.yaxis.set_major_locator(MultipleLocator(10000))
    inset.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"${v / 1000:.0f}k"))
    inset.tick_params(labelsize=8, length=2)

    # 主图中的框和 inset 使用相同的日期及净值范围。
    left, right = inset.get_xlim()
    bottom, top = inset.get_ylim()
    outline = "#657787"
    ax.add_patch(Rectangle((left, bottom), right - left, top - bottom,
                           fill=False, edgecolor=outline, linewidth=.9, zorder=3))
    ax.annotate(
        "", xy=(1, 0), xycoords=inset.transAxes,
        xytext=((left + right) / 2, top), textcoords="data",
        arrowprops={"arrowstyle": "-", "color": outline, "linewidth": .9,
                    "shrinkA": 0, "shrinkB": 0},
    )


def render(folder,t,p):
    folder.mkdir(exist_ok=True,parents=True)
    layout()
    def save(fig,n):
        fig.savefig(folder/(FILES[n-1]+".png"),dpi=150,metadata={"Software":"Matplotlib"})
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,4.6),layout="constrained")
    lines(ax,p["asset_growth"],FUND)
    ax.set(title="A $100 investment in each fund",ylabel="Total-return value (USD)")
    ax.legend(ncol=5,loc="upper left")
    save(fig,1)

    fig,(a,b)=plt.subplots(1,2,figsize=(10,4.3),gridspec_kw={"width_ratios":[.85,1.4]},layout="constrained")
    corr=t["correlations"].set_index("asset").loc[ASSETS,ASSETS]
    a.imshow(corr,cmap="RdBu_r",vmin=-1,vmax=1)
    a.set_xticks(range(5),ASSETS)
    a.set_yticks(range(5),ASSETS)
    for i in range(5):
        for j in range(5):
            z=corr.iloc[i,j]
            a.text(j,i,f"{z:.2f}",ha="center",va="center",color="white" if abs(z)>.58 else "#243647",fontsize=8)
    a.set_title("Full-period daily correlations")
    for s in ["AGG","TLT"]:
        b.plot(p["rolling"].index,p["rolling"][s],label=f"SPY with {s}",color=FUND[s],lw=1.15)
    shade(b)
    date_axis(b)
    b.axhline(0,color="gray",lw=.7)
    b.set(title="Rolling 63-session correlations",ylim=(-1,1))
    b.legend(ncol=2,loc="lower left")
    save(fig,2)

    fig,ax=plt.subplots(figsize=(8.2,4.4),layout="constrained")
    f=t["initial_frontier"]
    ax.plot(f.annual_vol,f.annual_mean,color="#4b5661",label="Efficient branch",lw=2)
    sig=t["quarterly_weights"]
    for row in sig.loc[sig.date.eq(sig.date.min())].itertuples():
        ax.scatter(row.fitted_vol,row.fitted_mean,s=62,c=STYLE[row.strategy],edgecolors="white",linewidth=1,zorder=3,label=SHORT[row.strategy])
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set(xlabel="Estimated annual volatility",ylabel="Estimated annual mean return",title="The fitted frontier before the first trade · 2015–2017")
    ax.grid()
    ax.legend(loc="lower right",ncol=1)
    save(fig,3)

    for n,key,title in [(4,"growth","Net portfolio value from $100,000"),(5,"drawdown","Loss from the previous portfolio high")]:
        fig,ax=plt.subplots(figsize=(9,4.5),layout="constrained")
        shade(ax, label_periods=(n == 4))
        lines(ax,p[key],STYLE)
        ax.set_title(title+" · 2018–2025")
        if n==4:
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f"\u0024{v/1000:.0f}k"))
            ax.set_ylabel("After trading costs (USD)")
            ax.legend(ncol=2,loc="upper left")
            add_2020_inset(ax, p[key])
        else:
            ax.yaxis.set_major_formatter(PercentFormatter(1))
            ax.set_ylabel("Net drawdown")
            ax.legend(ncol=2,loc="lower left")
        save(fig,n)

    fig,axes=plt.subplots(3,1,figsize=(9.5,7.3),sharex=True,layout="constrained")
    for a,name in zip(axes,STRATEGIES[2:]):
        g=sig.loc[sig.strategy.eq(name)].set_index("date")[ASSETS]
        a.bar(g.index,g[ASSETS[0]],width=64,color=FUND[ASSETS[0]],label=ASSETS[0])
        bottom=g[ASSETS[0]].copy()
        for s in ASSETS[1:]:
            a.bar(g.index,g[s],bottom=bottom,width=64,color=FUND[s],label=s)
            bottom+=g[s]
        a.set_ylim(0,1.03)
        a.yaxis.set_major_formatter(PercentFormatter(1))
        a.set_ylabel(SHORT[name])
    axes[0].legend(ncol=5,loc="lower center",bbox_to_anchor=(.5,1.02))
    trades=t["quarterly_trades"]
    for name in STRATEGIES[2:]:
        v=trades.loc[trades.strategy.eq(name)]
        axes[2].plot(v.date,v.turnover,color=STYLE[name],marker="o",ms=2.7,label=SHORT[name])
    axes[2].legend(ncol=2,loc="upper right")
    axes[2].set_ylabel("One-way turnover")
    axes[2].yaxis.set_major_formatter(PercentFormatter(1))
    date_axis(axes[2])
    save(fig,6)

    fig,axes=plt.subplots(1,2,figsize=(11,4.5),sharey=True,layout="constrained")
    y=np.arange(4)
    for a,period in zip(axes,["2020 Q1","2022"]):
        g=t["stress"].query("period==@period").set_index("strategy").loc[STRATEGIES]
        pos,neg=np.zeros(4),np.zeros(4)
        for name in [*ASSETS,"fee_contribution"]:
            vals=g[name].to_numpy()
            left=np.where(vals>=0,pos,neg)
            a.barh(y,vals,left=left,color=FUND.get(name,"#777777"),label="Fees" if name=="fee_contribution" else name)
            pos+=np.maximum(vals,0)
            neg+=np.minimum(vals,0)
        a.scatter(g.net_return,y,marker="D",s=43,c="#17232a",edgecolors="white",linewidth=.7,zorder=4,label="Net return")
        a.axvline(0,color="#39424a",lw=.9)
        a.set_title(period)
        a.set_yticks(y,[SHORT[n] for n in STRATEGIES])
        a.xaxis.set_major_formatter(PercentFormatter(1,0))
        a.set_xlabel("Contribution / opening NAV")
        a.grid(axis="x")
    lim=[a.get_xlim() for a in axes]
    for a in axes:
        a.set_xlim(min(x[0] for x in lim),max(x[1] for x in lim))
    axes[0].invert_yaxis()
    # 两个压力期共用一个图例，在图下方列出 ETF、交易费用和净收益。
    handles, labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncol=7)
    save(fig,7)

