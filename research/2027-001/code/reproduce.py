"""UTC-2027-001: reproduce los indicadores agregados desde matrices por celda."""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.ticker import PercentFormatter
P=Path(__file__).resolve().parents[1]; D=P/'data'
BG='#FAF9F5'; INK='#141414'; GRAY='#646464'; OCHRE='#986815'; BLUE='#416B91'; GREEN='#174C49'; RED='#A34E49'; LIGHT='#D1D0C9'
def check(x,msg):
    if not x: raise ValueError(msg)
def calculate():
    z=np.load(D/'matrices_celdas.npz'); pop=z['pop_vals']; upz=z['pop_upz']; xy=z['pop']; linked=z['linked']
    d=z['dist_pop']; mode=z['mode_names'].tolist(); dp=z['dist_project_pop']; py=z['project_years']; years=z['scenarios']
    rapid=d[[mode.index('Troncal'),mode.index('Cable')]].min(0); integ=d.min(0)
    r=[];a=[]
    for y in years:
        i=py<=y;r.append(np.minimum(rapid,dp[i].min(0)) if i.any() else rapid);a.append(np.minimum(integ,dp[i].min(0)) if i.any() else integ)
    r=np.array(r);a=np.array(a)
    # Comparaciones directas (evita inf-inf).
    check(len(pop)==36857 and len(np.unique(upz))==112,'Universo')
    check(np.all(a<=r) and np.all(r[1:]<=r[:-1]) and np.all(a[1:]<=a[:-1]),'Inclusión y monotonía')
    check(np.all(a[:,~linked]>1250),'Enlace incierto')
    present=[]
    for label,dist in list(zip(mode,d))+[('Sistema integrado',integ)]:
        for t in (5,10,15):
            n=float(pop[dist<=t*5000/60].sum());present.append(dict(componente=label,minutos=t,poblacion_cubierta=int(round(n)),porcentaje=round(n*100/pop.sum(),4)))
    pp=pd.DataFrame(present); ref4=pd.read_csv(D/'cobertura_2026_v4.csv')
    check(np.allclose(pp[['poblacion_cubierta','porcentaje']],ref4[['poblacion_cubierta','porcentaje']],rtol=0,atol=.00011),'V4')
    fixed=[]
    for j,y in enumerate(years):
        for t in (5,10,15):
            q=t*5000/60; x=float(pop[r[j]<=q].sum());b=float(pop[a[j]<=q].sum())
            fixed.append(dict(horizonte=int(y),minutos=t,poblacion=round(float(pop.sum()),4),cubierta_estructurante=round(x,4),pct_estructurante=round(100*x/pop.sum(),4),cubierta_integrada=round(b,4),pct_integrada=round(100*b/pop.sum(),4)))
    ff=pd.DataFrame(fixed);ref5=pd.read_csv(D/'escenarios_poblacion_fija_v5.csv')
    check(np.allclose(ff[ff.columns],ref5[ff.columns],rtol=0,atol=.00011),'V5')
    grid=pd.read_csv(D/'celdas_brechas_v8.csv.gz')
    check(np.array_equal(grid.codigo_upz,upz) and np.allclose(grid[['easting_m','northing_m']],xy,rtol=0,atol=.000006),'Coordenadas')
    refs=pd.read_csv(D/'proyecciones_UPZ.csv'); u=np.unique(upz);ii=np.searchsorted(u,upz);den=np.bincount(ii,weights=pop)
    cats=['cubierta_estructurante','solo_otros_servicios','fuera_todo','sin_enlace']
    expected=json.loads((D/'resumen_brechas_v8.json').read_text());groups=pd.read_csv(D/'perfil_grupos_v8.csv',dtype={'grupo':str})
    annual=[]; classes={}; weights={}
    for y,j in [(2026,0),(2035,3)]:
        pr=refs[refs['AÑO']==y].set_index('Código UPZ').loc[u]
        w=pop*pr.Total.to_numpy()[ii]/den[ii];weights[y]=w
        c=np.where(~linked,3,np.where(r[j]<=1250,0,np.where(a[j]<=1250,1,2)));classes[y]=c
        check(np.array_equal(np.array(cats)[c],grid[f'cobertura_{y}']),'Clases')
        check(np.allclose(w,grid[f'poblacion_{y}'],rtol=0,atol=.000006),'Pesos')
        v=np.bincount(c,weights=w,minlength=4);gap=v[1]+v[2];total=w.sum()
        for k,n in zip(['cubierta_estructurante','solo_otros_servicios','sin_nada_modelada','sin_enlace'],v):
            check(abs(expected[str(y)][k]['poblacion']-n)<.01,'V8 '+k)
        annual.append(dict(anio=y,poblacion=round(float(total),4),**{k:round(float(n),4) for k,n in zip(cats,v)},brecha_estructurante=round(float(gap),4),pct_brecha=round(float(gap*100/total),4),pct_cubierta_estructurante=round(float(v[0]*100/total),4),pct_integrada=round(float((v[0]+v[1])*100/total),4)))
        # Verifica coherencia de tasas y totales del archivo de perfiles reproducido en V7.
        for group in groups[groups.anio==y].itertuples():
            check(abs(group.cubierta_estructurante/group.poblacion_grupo*100-group.cobertura_pct)<1e-5,'Tasa grupo')
            check(abs(group.poblacion_brecha/gap*100-group.participacion_brecha_pct)<1e-5,'Composición brecha')
        st=grid[[f'fraccion_estrato_{i}' for i in range(7)]].to_numpy()
        check(np.allclose(st.sum(1),1,rtol=0,atol=.00004),'Estratos')
        for i,lab in enumerate(['Sin clasificar','1','2','3','4','5','6']):
            g=groups[(groups.anio==y)&(groups.variable=='estrato')&(groups.grupo==lab)].iloc[0]
            m=w*st[:,i]
            # Fracciones redondeadas a 5 decimales en el archivo original.
            check(max(abs(m.sum()-g.poblacion_grupo),abs(m[c==0].sum()-g.cubierta_estructurante),abs(m[np.isin(c,[1,2])].sum()-g.poblacion_brecha))<8,'Estrato '+lab)
    check(np.all((classes[2026]!=0)|(classes[2035]==0)),'Cobertura por celda')
    gap2035f=float(weights[2026][np.isin(classes[2035],[1,2])].sum())
    return dict(celdas=len(xy),upz=len(u),cobertura_actual=present,poblacion_fija=fixed,brechas=annual,brecha_2035_poblacion_2026=round(gap2035f,4)),xy,classes
def fmt(x):return f'{x:.1f}'.replace('.',',')
def setup():
    for f in ('Inter_400Regular.ttf','Inter_700Bold.ttf'):font_manager.fontManager.addfont(str(P/'code'/f))
    plt.rcParams.update({'font.family':'Inter','font.size':11,'figure.facecolor':BG,'axes.facecolor':BG,'text.color':INK,'xtick.color':GRAY,'ytick.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
def header(fig,title,subtitle):
    fig.text(.06,.945,'UTC  /  BOGOTÁ A PIE',size=10,weight='bold',color=OCHRE)
    fig.text(.06,.875,title,size=19,weight='bold')
    fig.text(.06,.827,subtitle,size=10,color=GRAY)
def foot(fig,note):fig.text(.06,.044,note,fontsize=8.2,color=GRAY,linespacing=1.4)
def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=300,facecolor=BG);fig.savefig(out/(name+'.svg'),facecolor=BG);plt.close(fig)
def figures(result,xy,cats,out):
    setup()
    a=pd.DataFrame(result['cobertura_actual']).query('minutos==15').sort_values('porcentaje')
    fig,ax=plt.subplots(figsize=(8.8,5.2));fig.subplots_adjust(left=.27,right=.9,bottom=.2,top=.78);header(fig,'La red zonal sostiene el alcance del sistema','Población a 15 minutos a pie de una parada · 2026 (%)')
    ax.barh(a.componente,a.porcentaje,color=[OCHRE if x=='Sistema integrado' else BLUE for x in a.componente],height=.62)
    for i,v in enumerate(a.porcentaje):ax.text(v+1,i,fmt(v)+'%',va='center',size=11,weight='bold')
    ax.set_xlim(0,106);ax.set_xticks([0,25,50,75,100]);ax.xaxis.set_major_formatter(PercentFormatter(100));ax.grid(axis='x',color=LIGHT,alpha=.7);ax.set_axisbelow(True);ax.tick_params(axis='both',length=0)
    foot(fig,'Fuentes: GTFS TransMilenio (29 sep 2026), © OpenStreetMap contributors, SDP–DANE,\nGHSL GHS-POP y MDT/DEM. Día de servicio: 17 dic 2026. Subsistemas se solapan.\nEstimaciones de cobertura potencial · población base: 7,915 millones · UTC 2027-001')
    save(fig,out,'01_cobertura_2026')
    fig,ax=plt.subplots(figsize=(8.8,5.2));fig.subplots_adjust(left=.11,right=.90,bottom=.19,top=.77);header(fig,'La cobertura estructurante crecería 22,5 pp','Población a 15 minutos a pie · población fija de referencia 2026 (%)')
    v=pd.DataFrame(result['poblacion_fija']).query('minutos==15');xx=v.horizonte.to_numpy()
    ax.plot(xx,v.pct_integrada,'o-',color=BLUE,lw=2,ms=5);ax.plot(xx,v.pct_estructurante,'o-',color=OCHRE,lw=2,ms=6)
    for x,y in zip(xx,v.pct_estructurante):ax.text(x,y+4,fmt(y)+'%',ha='center',weight='bold',color=OCHRE)
    ax.text(2026,101,'Integrada: 95,9%',color=BLUE,fontsize=10,weight='bold');ax.text(2026,18,'Estructurante',color=OCHRE,size=10,weight='bold')
    ax.set_xticks(xx);ax.set_ylim(0,108);ax.set_yticks([0,25,50,75,100]);ax.yaxis.set_major_formatter(PercentFormatter(100));ax.grid(axis='y',color=LIGHT,alpha=.7);ax.tick_params(length=0);ax.set_xlim(2025.5,2035.7)
    foot(fig,'Fuentes: modelo V5, GTFS, © OpenStreetMap contributors, SDP–DANE e inventarios de proyectos.\nEscenarios acumulativos, no fechas de apertura garantizadas · UTC 2027-001')
    save(fig,out,'02_evolucion_2026_2035')
    fig,axes=plt.subplots(1,2,figsize=(8.8,7));fig.subplots_adjust(left=.06,right=.94,bottom=.24,top=.78,wspace=.07);header(fig,'La brecha persiste, incluso con nuevas líneas','Clasificación por celda · 15 min a pie · población proyectada de cada año')
    col=[GREEN,OCHRE,RED,'#A9A8A0']; labels=['Red estructurante','Solo otros servicios','Fuera de toda la red','Enlace no comprobado']
    for ax,y,rec in zip(axes,[2026,2035],result['brechas']):
        c=cats[y]
        for i,color in enumerate(col):
            sel=c==i;ax.scatter(xy[sel,0],xy[sel,1],s=1.35,color=color,marker='s',linewidths=0,rasterized=True)
        ax.set_xlim(xy[:,0].min()-400,xy[:,0].max()+400);ax.set_ylim(xy[:,1].min()-400,xy[:,1].max()+400);ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
        ax.set_title(f'{y}  ·  '+fmt(rec['pct_brecha'])+'% en brecha',weight='bold',size=12)
    ax=axes[0];x0=xy[:,0].min()+800;y0=xy[:,1].min()+500;ax.plot([x0,x0+5000],[y0,y0],color=INK,lw=1.5);ax.text(x0+2500,y0+450,'5 km',size=8,ha='center')
    fig.legend([plt.Line2D([],[],marker='s',color=c,lw=0,markersize=7) for c in col],labels,loc='lower center',bbox_to_anchor=(.5,.137),ncol=2,frameon=False,fontsize=9)
    foot(fig,'Fuente: V7–V8, SDP–DANE (proyecciones UPZ), GTFS, © OpenStreetMap contributors.\nCeldas de 100 m representadas por puntos; EPSG:32618; norte arriba, misma escala.\nBrecha = solo otros servicios + fuera de toda la red; enlace incierto separado · UTC 2027-001')
    save(fig,out,'03_brechas')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=Path,required=True);out=parser.parse_args().output_dir;out.mkdir(parents=True,exist_ok=True)
    result,xy,cats=calculate();(out/'resultados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');figures(result,xy,cats,out)
    print('OK: V4/V5 y categorías V8; 36.857 celdas; 112 UPZ; figuras regeneradas.')
if __name__=='__main__':main()
