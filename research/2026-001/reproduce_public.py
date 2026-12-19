"""Reproduce UTC-2026-001 from the published factual compilation.

Usage: python reproduce_public.py --output-dir PATH
Requires Python 3.10+ and matplotlib. No network access needed.
"""
from argparse import ArgumentParser
from decimal import Decimal
import csv
import json
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def number(value):
    return Decimal(value) if value not in (None, "") else None

def must(condition, message):
    if not condition:
        raise ValueError(message)

def pct(a, b):
    return (b / a - 1) * 100

def fmt(v, digits=1):
    return f"{v:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")

def run(args):
    # Locate the shared UTC style in the cloned project or on the supplied path.
    sys.path.insert(0, str(args.style_dir))
    try:
        import utc_style as style
    except ModuleNotFoundError:
        from types import SimpleNamespace
        style = SimpleNamespace(PAPER="#FAF9F5")
        style.apply = lambda: plt.rcParams.update({
            "figure.facecolor": style.PAPER, "axes.facecolor": style.PAPER,
            "text.color": "#141414", "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Helvetica", "Arial", "DejaVu Sans"],
            "axes.spines.top": False, "axes.spines.right": False,
            "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
            "axes.axisbelow": True, "grid.color": "#DADDD5", "grid.linewidth": .7,
            "lines.linewidth": 2.4, "savefig.facecolor": style.PAPER
        })
    style.apply()
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 10,
                         "axes.titlelocation": "left", "axes.titlesize": 13})
    src = args.input
    hist = read_csv(src)
    years = [int(r["anio"]) for r in hist]
    must(len(years) == len(set(years)), "Duplicate years")
    must(years == sorted(years), "Years out of order")
    byyear = {int(r["anio"]): dict(r, total_t=r["total_analitico_t"], cobertura=r["fuente_grupo"]) for r in hist}
    result = {}
    for y, row in byyear.items():
        t,c,n,p,m,other = (number(row[k]) for k in ("total_t","carbon_t","no_carbon_t","total_publicado_t","mineral_ani_t","resto_ani_t"))
        must(all(x is None or x >= 0 for x in (t,c,n,p,m,other)), f"Negative value: {y}")
        must(bool(row["fuente_url"] and row["localizador"]), f"Missing provenance: {y}")
        if n is None:
            must(t is None, f"Do not impute missing noncoal: {y}")
        else:
            must(t == c+n, f"Components do not reconcile: {y}")
            must(abs(p-t) <= Decimal("500"), f"Published rounding discrepancy: {y}")
        if row["fuente_grupo"] == "ani_tablero_captura_2026":
            must(t > 0 and n > 0 and n == m+other, f"ANI components: {y}")
            result[y] = dict(total=t, coal=c, noncoal=n, mineral=m, other=other,
                             coal_share=c/t*100, mineral_share=m/n*100)
        else:
            must(m is None and other is None, f"ANI categories not comparable: {y}")
    must(set(result) == {2024, 2025}, "ANI years differ")
    delta = {k:pct(result[2024][k],result[2025][k]) for k in ("total","coal","noncoal","mineral","other")}
    # Do not infer the content of missing cells or equate a mixed corridor with noncoal products.
    d25 = result[2025]
    historic = [(y,number(byyear[y]["total_t"]),number(byyear[y]["carbon_t"]),number(byyear[y]["no_carbon_t"]))
                for y in sorted(years) if y <= 2018]
    selected = [1951,1974,1986,1994,2005,2012,2018,2024,2025]
    shares = []
    for y in selected:
        if y in result:
            shares.append(float(result[y]["coal_share"]))
        else:
            row = byyear[y]
            shares.append(float(number(row["carbon_t"])/number(row["total_t"])*100))
    ocre, negro, gris = "#986815", "#141414", "#646464"
    fig = plt.figure(figsize=(9,11.6), facecolor=style.PAPER)
    fig.subplots_adjust(left=.12, right=.94)
    def header(y, title, sub):
        fig.text(.075, y, title, fontsize=15, weight="bold", va="top")
        fig.text(.075, y-.027, sub, fontsize=10, color=gris, va="top")
    fig.add_artist(plt.Line2D([.075,.925],[.964,.964], transform=fig.transFigure, color="#C99328", linewidth=3))
    fig.text(.075,.949,"UTC",fontsize=19,weight="bold",va="top")
    fig.text(.165,.945,"THE URBAN TRANSPORT CHRONICLES",fontsize=9,weight="bold",va="top")
    fig.text(.075,.904,"Más toneladas, menos diversidad",fontsize=23,weight="bold",va="top")
    fig.text(.075,.865,f"Carga ferroviaria en Colombia, 1951–2025 · Total ANI 2025: {fmt(delta['total'],1)}%",fontsize=11,color=gris,va="top")
    header(.817,"El carbón domina la carga reportada","Participación porcentual por tipo de mercancía · cortes observados")
    ax = fig.add_axes([.12,.602,.81,.158])
    pos = list(range(len(selected)))
    ax.bar(pos,shares,color=negro,width=.64,label="Carbón")
    ax.bar(pos,[100-x for x in shares],bottom=shares,color=ocre,width=.64,label="Otras mercancías")
    ax.set_xticks(pos,selected)
    ax.set_ylim(0,100)
    ax.yaxis.set_major_locator(MultipleLocator(25))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f"{x:.0f}%"))
    ax.axvline(6.5,color="#777777",linestyle="--",linewidth=1)
    ax.tick_params(axis="both",length=0,labelsize=9)
    ax.legend(loc="upper left", bbox_to_anchor=(0,-.17), ncol=2,frameon=False, fontsize=9)
    for i in (0,3,6,7,8):
        s = shares[i]
        ax.text(i,max(s/2,6),fmt(s,2)+"%",color="white",fontsize=8,weight="bold",ha="center",va="center")
    fig.text(.075,.544,f"Total registrado: {fmt(number(byyear[1951]['total_t'])/1000000,2)} Mt (1951); {fmt(d25['total']/1000000,2)} Mt (2025).",fontsize=9,color=gris)
    fig.text(.075,.528,"Coberturas distintas; tablero ANI 2024–2025 no representa un total nacional.",fontsize=9,color=gris)
    header(.505,"La carga no carbonera vuelve a crecer","Millones de toneladas · fuentes y coberturas diferentes")
    ax = fig.add_axes([.12,.317,.81,.13])
    # Plot only contiguous years with matching coverage. No interpolation across gaps or 2013/14 break.
    valid = [(y,float(n/Decimal(1000000)),byyear[y]["cobertura"]) for y,t,c,n in historic if n is not None]
    segments=[]
    for y,n,coverage in valid:
        if not segments or y!=segments[-1][-1][0]+1 or coverage!=segments[-1][-1][2]:
            segments.append([])
        segments[-1].append((y,n,coverage))
    for seg in segments:
        ax.plot([a[0] for a in seg],[a[1] for a in seg],marker="o",markersize=3.6,color=negro)
    ax.plot([2024,2025],[float(result[y]["noncoal"]/Decimal(1000000)) for y in (2024,2025)],
            marker="o",markersize=5,color=ocre,linewidth=2.4)
    ax.axvline(2013.5,color="#A9A9A9",linestyle=":",linewidth=1)
    ax.set_xlim(1948,2028)
    ax.set_ylim(0,4.25)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.tick_params(length=0,labelsize=9)
    ax.annotate("1951: "+fmt(valid[0][1],2)+" Mt",(1951,valid[0][1]),xytext=(1955,3.8),fontsize=9)
    ax.annotate("2025: "+fmt(d25["noncoal"]/Decimal(1000000),2)+" Mt",
                (2025,float(d25["noncoal"]/Decimal(1000000))),xytext=(2007,1.5),
                color=ocre,fontsize=10,weight="bold",arrowprops={"arrowstyle":"-","color":ocre})
    fig.text(.075,.283,"Los vacíos y cambios de cobertura no se interpolan.",fontsize=9,color=gris)
    header(.25,"El crecimiento se concentra en «Mineral»","Miles de toneladas sin carbón · tablero ANI")
    ax = fig.add_axes([.12,.113,.81,.084])
    for i,y in enumerate((2025,2024)):
        m,other = (float(result[y][k]/1000) for k in ("mineral","other"))
        ax.barh(i,m,color=ocre,height=.54)
        ax.barh(i,other,left=m,color="#82958E",height=.54)
        ax.text(m/2,i,fmt(m,0)+" mineral",ha="center",va="center",color="white",weight="bold",fontsize=9)
        ax.text(m+other+8,i,fmt(other,0)+" resto",va="center",fontsize=9,color=gris)
    ax.set_yticks([0,1],["2025","2024"])
    ax.set_xlim(0,1000)
    ax.xaxis.set_major_locator(MultipleLocator(250))
    ax.grid(axis="y",visible=False)
    ax.grid(axis="x",visible=True)
    ax.tick_params(length=0,labelsize=9)
    ax.spines["bottom"].set_visible(False)
    fig.text(.075,.079,f"+{fmt(delta['noncoal'],0)}% sin carbón  ·  {fmt(d25['mineral_share'],1)}% clasificado «Mineral»  ·  {fmt(delta['other'],0)}% resto",
             fontsize=10,weight="bold")
    fig.text(.075,.051,"Fuentes: DANE, Ferrocarriles Nacionales/CINEP, MinTransporte y tablero ANI (captura 2026).",fontsize=7.2,color=gris)
    fig.text(.075,.036,"1951: carbón mineral y coque. Quiebre de cobertura desde 2014. «Mineral» es una categoría ANI,",fontsize=7.2,color=gris)
    fig.text(.075,.022,"no una composición mineralógica. 1994–2018: concesiones sin carbón. UTC · Versión 1.0",fontsize=7.2,color=gris)
    out = args.output_dir
    out.mkdir(parents=True,exist_ok=True)
    for ext in ("png","svg"):
        fig.savefig(out/f"utc_2026_001.{ext}",dpi=300)
    plt.close(fig)
    report={"n_observations":len(hist),"n_historical_records":sum(y<=2018 for y in years),"first_year":min(years),"last_year":max(years),
            "missing_years":[y for y in range(min(years),max(years)+1) if y not in years],
            "historical_noncoal_missing_years":[y for y in sorted(years) if y<=2018 and number(byyear[y]["no_carbon_t"]) is None],
            "ani_comparison":result,"percent_change":delta,
            "checks":"unique sorted years; provenance; nonnegative values; components and published rounding; ANI category reconciliation"}
    (out/"qaqc_results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False,default=str))

if __name__ == "__main__":
    p=ArgumentParser()
    p.add_argument("--input",type=Path,default=Path(__file__).resolve().parent/"data"/"observaciones.csv")
    p.add_argument("--output-dir",type=Path,default=Path(__file__).resolve().parent/"figures")
    p.add_argument("--style-dir",type=Path,default=Path(__file__).resolve().parents[2]/"scripts")
    run(p.parse_args())
