"""03 · Contexto nacional DEMRE (sección 4.7). Genera outputs/demre.json.
Contexto nacional DEMRE: rematrícula vía admisión centralizada al año siguiente (2021-2024 -> t+1)."""
import pandas as pd, numpy as np, json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, N_BOOT, SEED, DEMRE_MATRICULA, INST_CODE
x = pd.read_csv(DEMRE_MATRICULA, dtype=str)
x['ANIO_PROCESO'] = x.ANIO_PROCESO.astype(int)
x['PTJE'] = pd.to_numeric(x.PTJE_POND, errors='coerce').replace(0, np.nan)
x['PREF'] = pd.to_numeric(x.PREFERENCIA, errors='coerce')
x = x[x.TIPO_MATRICULA == '1']  # matrícula regular de primer año (primera opción de lista)
x = x.sort_values('PREF').drop_duplicates(['ANIO_PROCESO', 'ID_aux'])
R = {}
nxt = x[['ANIO_PROCESO', 'ID_aux', 'CODIGO_UNIV', 'PTJE']].rename(columns={'CODIGO_UNIV': 'U2', 'PTJE': 'PTJE2'})
nxt['ANIO_PROCESO'] -= 1
m = x[x.ANIO_PROCESO <= 2024].merge(nxt, on=['ANIO_PROCESO', 'ID_aux'], how='left')
m['re_otra'] = (m.U2.notna() & (m.U2 != m.CODIGO_UNIV)).astype(int)
m['re_misma'] = (m.U2 == m.CODIGO_UNIV).astype(int)
inst = m.groupby('CODIGO_UNIV').agg(n=('ID_aux', 'size'), re_otra=('re_otra', 'mean'), ptje_med=('PTJE', 'median'))
inst = inst[inst.n >= 500].sort_values('re_otra', ascending=False)
inst['rank'] = np.arange(1, len(inst) + 1)
R['n_univ'] = int(len(inst)); R['nacional_re_otra'] = float(m.re_otra.mean())
R['ubo'] = inst.loc[INST_CODE].to_dict(); R['ubo_por_anio'] = m[m.CODIGO_UNIV == INST_CODE].groupby('ANIO_PROCESO').re_otra.mean().round(4).to_dict()
R['mediana_inst_re_otra'] = float(inst.re_otra.median())
u = m[m.CODIGO_UNIV == INST_CODE].copy()
R['ubo_n'] = int(len(u))
R['ubo_re_por_pref'] = u.assign(p=np.where(u.PREF >= 3, '3+', u.PREF.astype('Int64').astype(str))).groupby('p').re_otra.agg(['size', 'mean']).round(4).to_dict(orient='index')
u['q'] = pd.qcut(u.PTJE, 5, labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5'])
R['ubo_re_por_ptje'] = u.groupby('q').re_otra.agg(['size', 'mean']).round(4).to_dict(orient='index')
# destino: selectividad de la universidad de destino vs UBO
dest = u[u.re_otra == 1].merge(inst[['ptje_med']], left_on='U2', right_index=True, how='left')
R['dest_mas_selectiva'] = float((dest.ptje_med > inst.loc[INST_CODE, 'ptje_med']).mean())
R['dest_delta_ptje_med'] = float((dest.PTJE2 - dest.PTJE).median())
R['dest_n'] = int(len(dest))
json.dump(R, open(OUTPUT_DIR / 'demre.json', 'w'), indent=1, default=float)
print(json.dumps(R, indent=1, default=float))
