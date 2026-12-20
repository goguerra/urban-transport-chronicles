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
    annual=[]; classes={}; weights={}; group_records=[]; loc_records=[]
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
            for field,cat in [('poblacion_grupo','total'),('cubierta_estructurante','cubierta_estructurante'),('poblacion_brecha','sin_estructurante_modelada')]:
                check(abs(getattr(group,field)-expected[str(y)][cat][group.variable][group.grupo])<.00001,'Perfil V8')
            group_records.append(dict(anio=int(y),variable=group.variable,grupo=group.grupo,
                poblacion_grupo=round(float(group.poblacion_grupo),4),cubierta_estructurante=round(float(group.cubierta_estructurante),4),
                poblacion_brecha=round(float(group.poblacion_brecha),4),cobertura_pct=round(float(group.cobertura_pct),6),
                participacion_brecha_pct=round(float(group.participacion_brecha_pct),6)))
        for typ in ('sexo','edad','estrato'):
            q=groups[(groups.anio==y)&(groups.variable==typ)]
            check(abs(q.poblacion_grupo.sum()-total)<.001 and abs(q.cubierta_estructurante.sum()-v[0])<.001 and abs(q.poblacion_brecha.sum()-gap)<.001,'Balance grupo '+typ)
        for sex in ('Hombres','Mujeres'):
            pp=pop*pr['Total_'+sex].to_numpy()[ii]/den[ii]
            g=groups[(groups.anio==y)&(groups.variable=='sexo')&(groups.grupo==sex)].iloc[0]
            check(max(abs(pp.sum()-g.poblacion_grupo),abs(pp[c==0].sum()-g.cubierta_estructurante),abs(pp[np.isin(c,[1,2])].sum()-g.poblacion_brecha))<.00001,'Sexo '+sex)
        st=grid[[f'fraccion_estrato_{i}' for i in range(7)]].to_numpy()
        check(np.allclose(st.sum(1),1,rtol=0,atol=.00004),'Estratos')
        for i,lab in enumerate(['Sin clasificar','1','2','3','4','5','6']):
            g=groups[(groups.anio==y)&(groups.variable=='estrato')&(groups.grupo==lab)].iloc[0]
            m=w*st[:,i]
            # Fracciones redondeadas a 5 decimales en el archivo original.
            check(max(abs(m.sum()-g.poblacion_grupo),abs(m[c==0].sum()-g.cubierta_estructurante),abs(m[np.isin(c,[1,2])].sum()-g.poblacion_brecha))<8,'Estrato '+lab)
    check(np.all((classes[2026]!=0)|(classes[2035]==0)),'Cobertura por celda')
    gap2035f=float(weights[2026][np.isin(classes[2035],[1,2])].sum())
    loc_ref=pd.read_csv(D/'brechas_localidad_v8.csv')
    for name in sorted(grid.localidad.unique()):
        sel=grid.localidad.eq(name).to_numpy()
        rec={'localidad':name}
        for y in (2026,2035):
            w=weights[y];c=classes[y];n=w[sel].sum()
            covered=w[sel&(c==0)].sum();gap=w[sel&np.isin(c,[1,2])].sum()
            row=loc_ref[(loc_ref.anio_poblacion==y)&(loc_ref.nombre==name)].iloc[0]
            check(max(abs(n-row.poblacion),abs(covered-row.cubierta_estructurante),abs(gap-row.sin_estructurante_modelada))<.00011,'Localidad '+name)
            rec.update({f'poblacion_{y}':round(float(n),4),f'cobertura_pct_{y}':round(float(covered/n*100),6),f'brecha_hab_{y}':round(float(gap),4)})
        cf=weights[2026][sel&(classes[2035]==0)].sum()/weights[2026][sel].sum()*100
        rec['cobertura_pct_2035_poblacion_2026']=round(float(cf),6)
        rec['cambio_infraestructura_pp']=round(float(cf-rec['cobertura_pct_2026']),6)
        rec['cambio_reponderacion_pp']=round(float(rec['cobertura_pct_2035']-cf),6)
        check(rec['cambio_infraestructura_pp']>=-.000001,'Monotonía local '+name)
        loc_records.append(rec)
    check(len(loc_records)==19 and len(group_records)==26,'Perfiles completos')
    return dict(celdas=len(xy),upz=len(u),cobertura_actual=present,poblacion_fija=fixed,brechas=annual,brecha_2035_poblacion_2026=round(gap2035f,4),perfiles=group_records,localidades=loc_records),xy,classes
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

def title_profile(fig,t,sub):
    fig.text(.055,.96,'UTC  /  BOGOTÁ A PIE',size=10,weight='bold',color=OCHRE)
    fig.text(.055,.895,t,size=19,weight='bold')
    fig.text(.055,.850,sub,size=10,color=GRAY)
    fig.text(.775,.96,'● 2026',size=10,color=BLUE,weight='bold')
    fig.text(.89,.96,'● 2035',size=10,color=OCHRE,weight='bold')

def gap_units(n):
    return (f'{n/1e6:.2f}'.replace('.',',')+' M') if n>=1e6 else f'{n/1000:.0f} mil'

def panel_profiles(result,variables,title,name,out):
    df=pd.DataFrame(result['perfiles'])
    keys=[(v,g) for v,g in variables]
    fig=plt.figure(figsize=(10.4,6.35 if len(keys)==7 else 5.75));title_profile(fig,title,'Estimación a 15 minutos a pie · 2026 frente al escenario 2035')
    # Three metric areas, aligned by group and both years. Bars use 0–100% scale.
    left=.055; cov=.25; covw=.255; sh=.56; right=.95; bot=.18; top=.72
    n=len(keys); h=(top-bot)/n
    fig.text(left,.785,'GRUPO',size=10,color=GRAY,weight='bold')
    fig.text(cov,.785,'COBERTURA',size=10,color=GRAY,weight='bold')
    fig.text(cov,.754,'% del grupo',size=9,color=GRAY)
    fig.text(sh,.785,'PARTICIPACIÓN EN BRECHA',size=10,color=GRAY,weight='bold')
    fig.text(sh,.754,'% y habitantes en brecha',size=9,color=GRAY)
    from matplotlib.patches import Rectangle
    from matplotlib.lines import Line2D
    for i,(v,g) in enumerate(keys):
        q=df[(df.variable==v)&(df.grupo==g)].set_index('anio')
        a,b=q.loc[2026],q.loc[2035]
        y=top-(i+.50)*h
        label=('Estrato '+g if v=='estrato' and g!='Sin clasificar' else ('60 o más' if g=='60+' else g+' años' if v=='edad' else g))
        fig.text(left,y,label,size=11,weight='bold',va='center')
        for j,(rec,col) in enumerate([(a,BLUE),(b,OCHRE)]):
            yy=y+(0.02 if j==0 else -0.24)*h
            fig.add_artist(Rectangle((cov,yy-h*.063),covw,h*.126,transform=fig.transFigure,color=LIGHT,lw=0))
            fig.add_artist(Rectangle((cov,yy-h*.063),covw*rec.cobertura_pct/100,h*.126,transform=fig.transFigure,color=col,lw=0))
        fig.text(cov,y+h*.22,fmt(a.cobertura_pct)+'%',size=10,color=BLUE,weight='bold',va='center')
        fig.text(cov+covw,y+h*.22,fmt(b.cobertura_pct)+'%',size=10,color=OCHRE,weight='bold',ha='right',va='center')
        fig.text(sh,y+h*.18,fmt(a.participacion_brecha_pct)+'%',size=11,color=BLUE,weight='bold',va='center')
        fig.text(right,y+h*.18,fmt(b.participacion_brecha_pct)+'%',size=11,color=OCHRE,weight='bold',ha='right',va='center')
        fig.text(sh,y-h*.25,gap_units(a.poblacion_brecha),size=10,va='center')
        fig.text(right,y-h*.25,gap_units(b.poblacion_brecha),size=10,ha='right',va='center')
        fig.text((sh+right)/2,y,'→',size=12,ha='center',color=GRAY,va='center')
        line_y=top-(i+1.0)*h
        fig.add_artist(Line2D([left,right],[line_y,line_y],transform=fig.transFigure,color=LIGHT,lw=.7))
    foot(fig,'Fuente: V7–V8, SDP–DANE (proyecciones UPZ, marzo 2025), estratificación por manzana.\nCobertura: total del grupo; participación: brecha total con enlace válido. Perfil territorial estimado, no individual.\nUTC 2027-001 · 2035 es un escenario, no una predicción.')
    save(fig,out,name)

def territorial_chart(result,out):
    df=pd.DataFrame(result['localidades']).sort_values('brecha_hab_2035',ascending=True).reset_index(drop=True)
    fig,ax=plt.subplots(1,2,figsize=(10.6,9.0),gridspec_kw={'width_ratios':[1.03,1]})
    fig.subplots_adjust(left=.25,right=.965,bottom=.13,top=.76,wspace=.24)
    title_profile(fig,'La brecha se concentra en el sur y occidente','Cobertura estructurante y habitantes en brecha · 19 localidades')
    for t in fig.texts:
        if t.get_text()=='● 2026':t.set_text('○ 2026')
    pos=np.arange(len(df))
    for axis,keys,lim,label in [(ax[0],('cobertura_pct_2026','cobertura_pct_2035'),(0,100),'Cobertura estructurante (%)'),(ax[1],('brecha_hab_2026','brecha_hab_2035'),(0,900000),'Habitantes en brecha')]:
        x=df[keys[0]].to_numpy();y=df[keys[1]].to_numpy()
        axis.hlines(pos,np.minimum(x,y),np.maximum(x,y),color=LIGHT,lw=2)
        axis.scatter(x,pos,facecolors=BG,edgecolors=BLUE,linewidths=1.6,s=45,zorder=3,clip_on=False);axis.scatter(y,pos,color=OCHRE,s=22,zorder=4,clip_on=False)
        axis.set_xlim(*lim);axis.set_ylim(-.7,len(df)-.3);axis.set_yticks(pos);axis.grid(axis='x',color=LIGHT,alpha=.55);axis.set_axisbelow(True);axis.tick_params(length=0)
        axis.set_title(label,loc='left',size=11,weight='bold',pad=10)
    ax[0].set_xticks([0,25,50,75,100]);ax[0].xaxis.set_major_formatter(PercentFormatter(100))
    ax[1].set_xticks([0,250000,500000,750000],['0','250 mil','500 mil','750 mil'])
    ax[0].set_yticklabels(df.localidad.str.replace('Bolivar','Bolívar',regex=False),size=10);ax[1].set_yticklabels([])
    ax[1].axvline(0,color=LIGHT,lw=.8)
    foot(fig,'Fuentes: V7–V8, SDP–DANE, GTFS y © OpenStreetMap contributors. Proyecciones de cada año.\nBrecha: fuera de la red estructurante con enlace válido. El color distingue años, no causas.\nUTC 2027-001 · universo de 112 UPZ históricas; no equivale a todo el distrito.')
    save(fig,out,'04_localidades')

def extended_figures(result,out):
    territorial_chart(result,out)
    panel_profiles(result,[('estrato',g) for g in ['1','2','3','4','5','6','Sin clasificar']],
        'La brecha se concentra más en estratos 1 y 2','05_estratos',out)
    panel_profiles(result,[('sexo','Mujeres'),('sexo','Hombres')]+[('edad',g) for g in ['0–17','18–29','30–59','60+']],
        'La cobertura mejora en todos los grupos de edad','06_sexo_edad',out)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=Path,required=True);out=parser.parse_args().output_dir;out.mkdir(parents=True,exist_ok=True)
    result,xy,cats=calculate();loc=pd.DataFrame(result['localidades']);check(np.allclose(loc.select_dtypes('number'),pd.read_csv(D/'comparacion_localidades.csv').select_dtypes('number'),rtol=0,atol=1e-8),'Comparación territorial publicada');(out/'resultados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');figures(result,xy,cats,out);extended_figures(result,out)
    print('OK: V4/V5 y categorías V8; 36.857 celdas; 112 UPZ; figuras regeneradas.')
if __name__=='__main__':main()
