"""04 · Matrices para los biplots: carreras (HJ-Biplot) y estudiantes (biplot canónico).
Genera outputs/carreras.csv e outputs/estudiantes_biplot.csv (formato apto para MultBiplot)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, N_BOOT, SEED, DEMRE_MATRICULA, INST_CODE
import pandas as pd, numpy as np
d0=load_base(); d0=d0[(d0.excluido_analisis==0)&(d0.cohorte<=2024)].copy()
cov=d0.groupby('carrera').grat_ingreso_nac.mean()
d=d0[d0.grat_ingreso_nac==1].copy()
dc=d.grat_anio_cambio_ies-d.cohorte
d['y']=np.where(d.abandono_1er_anio==1,np.where((d.grat_tipo_cambio==1)&(dc==1),2,3),1)
d['reprob']=d.asignaturas_reprobadas_1er_anio/d.asignaturas_inscritas_1er_anio.replace(0,np.nan)*100
q=d.promedio_1er_semestre.quantile(.2)
g=d.groupby('carrera')
C=pd.DataFrame({'n':g.size(),
 'Traslado':g.y.apply(lambda s:(s==2).mean()*100),'SinTraslado':g.y.apply(lambda s:(s==3).mean()*100),
 'PropTraslado':g.y.apply(lambda s:(s==2).sum()/max((s>1).sum(),1)*100),
 'Mujer':g.genero.apply(lambda s:(s=='Femenino').mean()*100),'PrimeraGen':g.primera_generacion.mean()*100,
 'IngDiferido':g.ingreso_diferido_2mas.mean()*100,'Ingreso40':g.ingreso_40pct_inferior_cohorte.mean()*100,
 'Trabaja':g.trabaja.mean()*100,'EM_TP':g.em_tecnico_profesional.mean()*100,'Vespertina':g.jornada_vespertina.mean()*100,
 'NEM':g.NEM.mean(),'Prom1Sem':g.promedio_1er_semestre.mean(),'Reprob':g.reprob.mean(),
 'BajoRend':g.promedio_1er_semestre.apply(lambda s:(s<=q).mean()*100),'CobGratuidad':cov*100})
C=C[C.n>=50]
fac=d.groupby('carrera').facultad.first()
C=C.sort_values('n',ascending=False)
C.insert(0,'Codigo',[f'C{i+1:02d}' for i in range(len(C))])
C.insert(1,'Facultad',fac[C.index].map({'Ciencias Médicas':'MED','Ciencias Humanas (ex Sociales y Educación)':'HUM','Ciencias de la Salud':'SAL','Ingeniería, Ciencia y Tecnología':'ING'}).values)
C=C.round(2); C.index.name='carrera'; C.to_csv(OUTPUT_DIR / 'carreras.csv')
# individual
I=d.dropna(subset=['promedio_1er_semestre','reprob','NEM']).copy()
out=pd.DataFrame({'Caso':[f'E{i+1:04d}' for i in range(len(I))],
 'Grupo':I.y.values,'Resultado':I.y.map({1:'Continua',2:'Traslado',3:'SinTraslado'}).values,
 'Facultad':I.facultad.map({'Ciencias Médicas':'MED','Ciencias Humanas (ex Sociales y Educación)':'HUM','Ciencias de la Salud':'SAL','Ingeniería, Ciencia y Tecnología':'ING'}).values,
 'Cohorte':I.cohorte.values,
 'NEM':I.NEM.values,'Prom1Sem':I.promedio_1er_semestre.round(2).values,'Reprob':I.reprob.round(1).values,
 'PrimeraGen':I.primera_generacion.fillna(0).astype(int).values,'IngDiferido':I.ingreso_diferido_2mas.fillna(0).astype(int).values,
 'Ingreso40':I.ingreso_40pct_inferior_cohorte.fillna(0).astype(int).values,'Trabaja':I.trabaja.fillna(0).astype(int).values,
 'EM_TP':I.em_tecnico_profesional.astype(int).values,'Vespertina':I.jornada_vespertina.astype(int).values,
 'Mujer':(I.genero=='Femenino').astype(int).values,'Hijos':I.tiene_hijos.fillna(0).astype(int).values,
 'Extranjero':I.extranjero.astype(int).values})
out=out.sample(frac=1,random_state=7).reset_index(drop=True); out['Caso']=[f'E{i+1:04d}' for i in range(len(out))]
out.to_csv(OUTPUT_DIR / 'estudiantes_biplot.csv', index=False)
print(C.to_string()); print(out.Resultado.value_counts())
