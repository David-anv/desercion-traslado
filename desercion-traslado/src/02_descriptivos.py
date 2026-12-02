"""02 · Tabla 1: características por destino al inicio del 2.º año. Genera outputs/tabla1.json."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, N_BOOT, SEED, DEMRE_MATRICULA, INST_CODE
import pandas as pd, numpy as np, json
d=load_base(); d=d[(d.excluido_analisis==0)&(d.cohorte<=2024)&(d.grat_ingreso_nac==1)].copy()
dc=d.grat_anio_cambio_ies-d.cohorte
d['y']=np.where(d.abandono_1er_anio==1,np.where((d.grat_tipo_cambio==1)&(dc==1),1,2),0)
d['reprob']=d.asignaturas_reprobadas_1er_anio/d.asignaturas_inscritas_1er_anio.replace(0,np.nan)
f={'Mujer (%)':lambda g:(g.genero=='Femenino').mean()*100,
 'Ingreso diferido ≥2 años (%)':lambda g:g.ingreso_diferido_2mas.mean()*100,
 'Primera generación (%)':lambda g:g.primera_generacion.mean()*100,
 '40% inferior de ingreso de la cohorte (%)':lambda g:g.ingreso_40pct_inferior_cohorte.mean()*100,
 'Trabaja (%)':lambda g:g.trabaja.mean()*100,
 'Enseñanza media técnico-profesional (%)':lambda g:g.em_tecnico_profesional.mean()*100,
 'Jornada vespertina (%)':lambda g:g.jornada_vespertina.mean()*100,
 'NEM, media (DE)':lambda g:f"{g.NEM.mean():.0f} ({g.NEM.std():.0f})",
 'Promedio 1.er semestre, media (DE)':lambda g:f"{g.promedio_1er_semestre.mean():.2f} ({g.promedio_1er_semestre.std():.2f})",
 '% asignaturas reprobadas 1.er año, media':lambda g:g.reprob.mean()*100}
out={}
for lab,g in [('Continúa',d[d.y==0]),('Traslado',d[d.y==1]),('Sin traslado',d[d.y==2]),('Total',d)]:
    out[lab]={'n':len(g),**{k:(v(g) if isinstance(v(g),str) else round(float(v(g)),1)) for k,v in f.items()}}
print(json.dumps(out,indent=1,ensure_ascii=False)); json.dump(out,open(OUTPUT_DIR / 'tabla1.json','w'),ensure_ascii=False,indent=1)
