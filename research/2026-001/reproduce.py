"""Reproduce UTC-2026-001; source files supplied by the researcher.

Usage: python reproduce.py --data-dir PATH --output-dir PATH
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
    import utc_style as style
    style.apply()
    plt.rcParams.update({"svg.fonttype": "path", "font.size": 10,
                         "axes.titlelocation": "left", "axes.titlesize": 13})
    src = args.data_dir
    hist = read_csv(src / "carga_ferrea_colombia_actualizada_2025.csv")
    qa = read_csv(src / "base_ferrea_QAQC_2025.csv")
    rows = read_csv(src / "ANI_composicion_2024_2025_verificada.csv")
    years = [int(r["anio"]) for r in hist]
    must(len(years) == len(set(years)), "Duplicate historical years")
    must(len(qa) == len(hist), "Audit table and series differ in row count")
    must({int(r["anio"]) for r in qa} == set(years), "Year sets do not match")
    audit = {int(r["anio"]): r for r in qa}
    byyear = {int(r["anio"]): r for r in hist}
    for y, row in byyear.items():
        for col in ("total_t", "carbon_t", "no_carbon_t", "corredores_mixtos_t", "corredores_carboneros_t"):
            value = number(row[col])
            must(value == number(audit[y][col]), f"Historical/audit mismatch: {y} {col}")
            must(value is None or value >= 0, f"Negative tonnage: {y} {col}")
        t, c, n = (number(row[k]) for k in ("total_t","carbon_t","no_carbon_t"))
        if all(x is not None for x in (t,c,n)):
            must(abs(t-c-n) <= Decimal("0.1"), f"Component mismatch: {y}")
    labels = [r["clasificacion_producto_ANI"] for r in rows]
    must(len(labels) == len(set(labels)), "Duplicate ANI product labels")
    indexed = {r["clasificacion_producto_ANI"]: r for r in rows}
    categories = [k for k in labels if k not in (
        "Saldo de filas no visibles", "TOTAL publicado", "No carbón (total menos carbón)")]
    result = {}
    for y in (2024, 2025):
        column = f"ton_{y}"
        total = number(indexed["TOTAL publicado"][column])
        coal = number(indexed["Carbón"][column])
        mineral = number(indexed["Mineral"][column])
        noncoal = total-coal
        residual = noncoal-mineral
        visible = [number(indexed[k][column]) for k in categories]
        shown_sum = sum(x for x in visible if x is not None)
        gap = number(indexed["Saldo de filas no visibles"][column])
        must(all(x is None or x >= 0 for x in visible), "Negative ANI product")
        must(abs(total-shown_sum-gap) <= Decimal("0.1"), f"ANI visible rows do not reconcile: {y}")
        must(abs(noncoal-number(indexed["No carbón (total menos carbón)"][column])) <= Decimal("0.1"),
             f"ANI noncoal mismatch: {y}")
        must(residual >= 0 and total > 0 and noncoal > 0, f"Invalid totals: {y}")
        result[y] = dict(total=total, coal=coal, noncoal=noncoal, mineral=mineral, other=residual,
                         coal_share=coal/total*100, mineral_share=mineral/noncoal*100,
                         unshown_balance=gap, blank_product_cells=sum(x is None for x in visible))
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
    fig.text(.075,.036,"1951 incluye coque. Desde 2014, serie ministerial sin Cerrejón. «Mineral» es una categoría ANI,",fontsize=7.2,color=gris)
    fig.text(.075,.022,"no una composición mineralógica. No sumar corredores ni imputar celdas vacías. UTC · Borrador de revisión.",fontsize=7.2,color=gris)
    out = args.output_dir
    out.mkdir(parents=True,exist_ok=True)
    for ext in ("png","svg"):
        fig.savefig(out/f"utc_2026_001.{ext}",dpi=300)
    plt.close(fig)
    report={"n_historical_records":len(hist),"first_year":min(years),"last_year":max(years),
            "missing_years":[y for y in range(min(years),max(years)+1) if y not in years],
            "historical_noncoal_missing_years":[y for y in sorted(years) if y<=2018 and number(byyear[y]["no_carbon_t"]) is None],
            "ani_comparison":result,"percent_change":delta,
            "checks":"unique years; series vs QA values; nonnegative numbers; complete historical components; ANI residuals"}
    (out/"qaqc_results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False,default=str))

if __name__ == "__main__":
    p=ArgumentParser()
    p.add_argument("--data-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--style-dir",type=Path,default=Path(__file__).resolve().parents[2]/"scripts")
    run(p.parse_args())
