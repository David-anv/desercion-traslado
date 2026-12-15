"""01 · Análisis principal de «¿Deserción o traslado?».
Genera: Tablas 2–5, Figuras 1–2 y outputs/resultados.json, outputs/mnlogit.csv (Tabla 3).
Muestra: cohortes 2021-2024, gratuidad al ingreso (nómina nacional), excluidos anulación/retracto/fallecido.
Resultado 1er año: 0 = continúa en UBO (incluye cambio interno), 1 = traslado a otra IES (TIPO_CAMBIO=1 en año cohorte+1),
2 = salida sin traslado registrado.
"""
import pandas as pd, numpy as np, json, warnings
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
warnings.filterwarnings('ignore')
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, N_BOOT, SEED, DEMRE_MATRICULA, INST_CODE
OUT = str(OUTPUT_DIR) + '/'
R = {}
d0 = load_base()
d0 = d0[d0.excluido_analisis == 0].copy()

def outcome(df, window=(1,)):
    dc = df.grat_anio_cambio_ies - df.cohorte
    tras = (df.grat_tipo_cambio == 1) & dc.isin(window)
    y = np.where(df.abandono_1er_anio == 1, np.where(tras, 1, 2), 0)
    return y

# ---------- sample flow ----------
coh = d0[d0.cohorte <= 2024]
R['flow'] = dict(total_6cohortes=len(d0), cohortes_2021_2024=len(coh),
                 gratuidad_ingreso=int((coh.grat_ingreso_nac == 1).sum()),
                 sin_gratuidad=int((coh.grat_ingreso_nac == 0).sum()))
R['exit_sin_gratuidad'] = float(coh[coh.grat_ingreso_nac == 0].abandono_1er_anio.mean())
R['exit_con_gratuidad'] = float(coh[coh.grat_ingreso_nac == 1].abandono_1er_anio.mean())
d = coh[coh.grat_ingreso_nac == 1].copy()
d['y'] = outcome(d)
d['y_incl0'] = outcome(d, (0, 1))
d['y_any'] = outcome(d, (0, 1, 2, 3, 4))
d['y_def'] = np.where((d.y > 0) & (d.abandono_definitivo_1er_anio == 0), 0, d.y)  # excluye retiro temporal/suspensión

# ---------- descriptives by cohort ----------
tab = d.groupby('cohorte').apply(lambda g: pd.Series(dict(
    n=len(g), salida=(g.y > 0).mean(), traslado=(g.y == 1).mean(), sin_traslado=(g.y == 2).mean(),
    pct_traslado_entre_salidas=(g.y == 1).sum() / max((g.y > 0).sum(), 1))))
tot = pd.Series(dict(n=len(d), salida=(d.y > 0).mean(), traslado=(d.y == 1).mean(), sin_traslado=(d.y == 2).mean(),
                     pct_traslado_entre_salidas=(d.y == 1).sum() / (d.y > 0).sum()), name='Total')
tab = pd.concat([tab, tot.to_frame().T]); tab.index = tab.index.astype(str)
R['tab_cohorte'] = tab.to_dict(orient='index')
# sensitivity definitions
for k in ['y_incl0', 'y_any', 'y_def']:
    R['sens_' + k] = dict(salida=float((d[k] > 0).mean()), traslado=float((d[k] == 1).mean()),
                          pct_traslado=float((d[k] == 1).sum() / (d[k] > 0).sum()))

# ---------- covariates ----------
d['reprob'] = d.asignaturas_reprobadas_1er_anio / d.asignaturas_inscritas_1er_anio.replace(0, np.nan)
d['gpa_miss'] = d.promedio_1er_semestre.isna().astype(int)
g = d.promedio_1er_semestre
d['gpa_z'] = ((g - g.mean()) / g.std()).fillna(0)
d['gpa_z2'] = d.gpa_z ** 2
d['reprob_miss'] = d.reprob.isna().astype(int); d['reprob_f'] = d.reprob.fillna(d.reprob.median())
d['nem_z'] = ((d.NEM - d.NEM.mean()) / d.NEM.std()); d['nem_miss'] = d.nem_z.isna().astype(int); d['nem_z'] = d.nem_z.fillna(0)
d['mujer'] = (d.genero == 'Femenino').astype(int)
d['pg'] = d.primera_generacion.fillna(-1)
d['pg1'] = (d.pg == 1).astype(int); d['pg_miss'] = (d.pg == -1).astype(int)
for c in ['trabaja', 'tiene_hijos', 'ingreso_diferido_2mas', 'ingreso_40pct_inferior_cohorte']:
    d[c] = d[c].fillna(0)
d['q_gpa'] = pd.qcut(d.promedio_1er_semestre, 5, labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5'])
R['gpa_q_limits'] = [float(x) for x in pd.qcut(d.promedio_1er_semestre, 5, retbins=True)[1]]

# U-shape table
u = d.dropna(subset=['q_gpa']).groupby('q_gpa').apply(lambda g: pd.Series(dict(
    n=len(g), salida=(g.y > 0).mean(), traslado=(g.y == 1).mean(), sin_traslado=(g.y == 2).mean(),
    pct_traslado=(g.y == 1).sum() / max((g.y > 0).sum(), 1))))
um = d[d.gpa_miss == 1]
u.loc['Sin nota'] = [len(um), (um.y > 0).mean(), (um.y == 1).mean(), (um.y == 2).mean(), (um.y == 1).sum() / max((um.y > 0).sum(), 1)]
R['tab_u'] = u.to_dict(orient='index')

# ---------- multinomial logit (casos completos) ----------
R['excl_sin_notas'] = int(((d.gpa_miss == 1) | (d.reprob_miss == 1) | (d.nem_miss == 1)).sum())
d_all = d
d = d[(d.gpa_miss == 0) & (d.reprob_miss == 0) & (d.nem_miss == 0)].copy()
for q in ['Q1', 'Q2', 'Q4', 'Q5']: d['gpa_' + q] = (d.q_gpa == q).astype(int)
d['reprob10'] = d.reprob * 10
from patsy import dmatrix
SPL = dmatrix('cr(x, df=4) - 1', {'x': d.promedio_1er_semestre.clip(3, 6.9)}, return_type='dataframe')
SPL.columns = [f'spl{i}' for i in range(SPL.shape[1])]; SPL.index = d.index
entry = ['mujer', 'ingreso_diferido_2mas', 'jornada_vespertina', 'em_tecnico_profesional', 'extranjero', 'pg1',
         'ingreso_40pct_inferior_cohorte', 'trabaja', 'tiene_hijos', 'nem_z']
early = ['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5', 'reprob10']
fe = pd.get_dummies(d[['cohorte', 'facultad']].astype(str), drop_first=True).astype(float)
X = sm.add_constant(pd.concat([d[entry + early].astype(float), fe], axis=1))
m = sm.MNLogit(d.y, X).fit(disp=0, maxiter=200, cov_type='cluster', cov_kwds={'groups': pd.factorize(d.carrera)[0]})
rows = []
for j, lab in [(0, 'Traslado'), (1, 'Sin traslado')]:
    for v in entry + early:
        b = m.params.iloc[:, j][v]; se = m.bse.iloc[:, j][v]; p = m.pvalues.iloc[:, j][v]
        rows.append(dict(resultado=lab, variable=v, RRR=np.exp(b), lo=np.exp(b - 1.96 * se), hi=np.exp(b + 1.96 * se), p=p))
mn = pd.DataFrame(rows); mn.to_csv(OUT + 'mnlogit.csv', index=False)
R['mnlogit_n'] = int(m.nobs); R['mnlogit_pseudoR2'] = float(m.prsquared)
# Wald test equality of GPA effects traslado vs sin traslado
def eqtest(vs):
    import scipy.stats as st
    idx = [list(X.columns).index(v) for v in vs]; k = X.shape[1]
    Rm = np.zeros((len(vs), 2 * k))
    for i, ix in enumerate(idx): Rm[i, ix] = 1; Rm[i, k + ix] = -1
    b = m.params.values.T.flatten(); V = m.cov_params().values
    diff = Rm @ b; W = diff @ np.linalg.inv(Rm @ V @ Rm.T) @ diff
    return float(W), float(st.chi2.sf(W, len(vs)))
R['wald_gpa_equal'] = eqtest(['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5'])
R['wald_Q5_equal'] = eqtest(['gpa_Q5'])
R['wald_Q1_equal'] = eqtest(['gpa_Q1'])
R['wald_reprob_equal'] = eqtest(['reprob10'])
R['wald_nem_equal'] = eqtest(['nem_z'])

# predicted probabilities across GPA: same model with natural cubic spline for GPA
# la base cr() sin intercepto suma 1 en cada fila: se omite su primera columna para evitar colinealidad con la constante
Xs_ = sm.add_constant(pd.concat([d[entry + ['reprob10']].astype(float), fe.loc[d.index], SPL.iloc[:, 1:]], axis=1))
ms = sm.MNLogit(d.y, Xs_).fit(disp=0, maxiter=300)
grid = np.linspace(3.5, 6.8, 34)
def curve(model, Xmat, cols):
    out = []
    for v in grid:
        # build basis at v using same knots
        b = np.asarray(build_basis([v]))[0]
        Xg = Xmat.copy(); Xg[:, -3:] = b[1:]
        out.append(model.predict(Xg).mean(0))
    return np.array(out)
from patsy import build_design_matrices
di = dmatrix('cr(x, df=4) - 1', {'x': d.promedio_1er_semestre.clip(3, 6.9)})
build_basis = lambda vals: build_design_matrices([di.design_info], {'x': np.array(vals)})[0]
pr = curve(ms, Xs_.values, None); gpa_vals = grid
rng = np.random.default_rng(SEED); progs = d.carrera.unique(); boot = []
for b in range(N_BOOT):
    s_ = rng.choice(progs, len(progs), replace=True)
    idx = np.concatenate([np.where(d.carrera.values == p)[0] for p in s_])
    Xb = Xs_.values[idx]
    # v1.2.0: se eliminan las indicadoras de cohorte/facultad ausentes en la réplica (columnas constantes),
    # que antes volvían singular la matriz de diseño e impedían la convergencia de cerca de la mitad de las réplicas
    keep = [0] + [j for j in range(1, Xb.shape[1]) if Xb[:, j].std() > 0]
    try:
        mb = sm.MNLogit(d.y.values[idx], Xb[:, keep]).fit(disp=0, maxiter=500)
        if not mb.mle_retvals.get('converged', True):
            mb = sm.MNLogit(d.y.values[idx], Xb[:, keep]).fit(disp=0, method='bfgs', maxiter=2000)
            if not mb.mle_retvals.get('converged', True): continue
        boot.append(curve(mb, Xs_.values[:, keep], None))
    except Exception:
        pass
boot = np.array(boot)
if len(boot) == 0:  # ninguna réplica convergió (p. ej., muy pocos eventos): se omiten las bandas
    print('Aviso: ninguna réplica bootstrap convergió; la Figura 2 se dibuja sin bandas de confianza.')
    lo = hi = np.full_like(pr, np.nan)
else:
    lo = np.percentile(boot, 2.5, 0); hi = np.percentile(boot, 97.5, 0)
R['boot_ok'] = int(len(boot))
plt.figure(figsize=(6.5, 4.2))
for j, lab, col in [(1, 'Traslado a otra institución', '#E69F00'), (2, 'Salida sin traslado registrado', '#262626')]:
    plt.plot(gpa_vals, pr[:, j] * 100, color=col, lw=2, label=lab)
    plt.fill_between(gpa_vals, lo[:, j] * 100, hi[:, j] * 100, color=col, alpha=.15)
plt.xlabel('Promedio de notas del primer semestre (escala 1–7)'); plt.ylabel('Probabilidad predicha de salida en el 1.er año (%)')
plt.legend(frameon=False); plt.xlim(3.5, 6.8); plt.ylim(0, None); plt.grid(alpha=.25); plt.tight_layout()
plt.savefig(OUT + 'Fig2_prob_predichas.png', dpi=300); plt.close()
R['pred_at'] = {f'{v:.1f}': [round(float(x), 4) for x in pr[np.argmin(abs(gpa_vals - v))]] for v in [3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 6.8]}
R['pred_ci_at'] = {f'{v:.1f}': [[round(float(lo[i, j]), 4), round(float(hi[i, j]), 4)] for j in (1, 2)] for v in [4.0, 5.5, 6.5] for i in [int(np.argmin(abs(gpa_vals - v)))]}

# Figure 1: stacked bars by quintile
uu = u.drop('Sin nota')
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar(uu.index.astype(str), uu.sin_traslado * 100, color='#262626', label='Salida sin traslado registrado')
ax.bar(uu.index.astype(str), uu.traslado * 100, bottom=uu.sin_traslado * 100, color='#E69F00', label='Traslado a otra institución')
for i, (a, b) in enumerate(zip(uu.sin_traslado, uu.traslado)):
    ax.text(i, (a + b) * 100 + .3, f'{(a+b)*100:.1f}%', ha='center', fontsize=9)
ax.set_xlabel('Quintil del promedio del primer semestre (Q1 = más bajo)'); ax.set_ylabel('% de la cohorte que sale en el 1.er año')
ax.legend(frameon=False); ax.grid(axis='y', alpha=.25); plt.tight_layout(); plt.savefig(OUT + 'Fig1_quintiles.png', dpi=300); plt.close()

# ---------- temporal validation ----------
tr = d.cohorte <= 2023; te = d.cohorte == 2024
sets = {'Ingreso (sociodemográficas + NEM)': entry,
        'Ingreso + promedio 1.er semestre': entry + ['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5'],
        'Ingreso + promedio + % reprobación 1.er año': entry + early}
fac = pd.get_dummies(d.facultad, drop_first=True).astype(float)
val = {}
for name, vs in sets.items():
    Xv = pd.concat([d[vs].astype(float), fac], axis=1).values
    out = {}
    for k, lab in [(1, 'traslado'), (2, 'sin_traslado'), (None, 'cualquier_salida')]:
        yy = (d.y > 0).astype(int) if k is None else (d.y == k).astype(int)
        clf = LogisticRegression(max_iter=2000, C=1.0).fit(Xv[tr], yy[tr])
        p = clf.predict_proba(Xv[te])[:, 1]; yt = yy[te].values
        auc = roc_auc_score(yt, p)
        bs = []
        for b in range(1000):
            i = rng.integers(0, len(yt), len(yt))
            if yt[i].sum() > 0 and yt[i].sum() < len(i): bs.append(roc_auc_score(yt[i], p[i]))
        out[lab] = [round(auc, 3), round(np.percentile(bs, 2.5), 3), round(np.percentile(bs, 97.5), 3)]
    val[name] = out
R['validacion'] = val; R['n_train'] = int(tr.sum()); R['n_test'] = int(te.sum())
R['events_test'] = {'traslado': int((d.y[te] == 1).sum()), 'sin_traslado': int((d.y[te] == 2).sum())}

# ---------- institutional vs system retention by faculty ----------
d = d_all
fr = d.groupby('facultad').apply(lambda g: pd.Series(dict(n=len(g), ret_inst=1 - (g.y > 0).mean(),
                                                         ret_sist=1 - (g.y == 2).mean(),
                                                         pct_tras=(g.y == 1).sum() / max((g.y > 0).sum(), 1))))
R['tab_facultad'] = fr.round(4).to_dict(orient='index')
pr_ = d.groupby('carrera').apply(lambda g: pd.Series(dict(n=len(g), ret_inst=1 - (g.y > 0).mean(), ret_sist=1 - (g.y == 2).mean())))
pr_ = pr_[pr_.n >= 50]
from scipy.stats import spearmanr
R['carreras_n'] = int(len(pr_)); R['rank_rho'] = float(spearmanr(pr_.ret_inst, pr_.ret_sist)[0])
r1 = pr_.ret_inst.rank(ascending=False); r2 = pr_.ret_sist.rank(ascending=False)
R['rank_max_shift'] = float((r1 - r2).abs().max()); R['rank_shift_ge3'] = int(((r1 - r2).abs() >= 3).sum())
R['prog_range_inst'] = [float(pr_.ret_inst.min()), float(pr_.ret_inst.max())]
pt = d.groupby('carrera').apply(lambda g: (g.y == 1).sum() / max((g.y > 0).sum(), 1))[pr_.index]
R['prog_pct_tras_range'] = [float(pt.min()), float(pt.max())]

# ---------- later exits (all years), cohorts 2021-2023 ----------
a = d0[(d0.cohorte <= 2023) & (d0.grat_ingreso_nac == 1)].copy()
ex = (a.interrupcion == 1) & (a.anio_ultima_matricula_valido.between(2021, 2024))
a = a[ex | (a.interrupcion == 0)]
a['exit'] = ex.loc[a.index]
a['tras'] = a.exit & (a.grat_tipo_cambio == 1) & ((a.grat_anio_cambio_ies - a.anio_ultima_matricula_valido) == 1)
a['anio_salida'] = np.where(a.exit, a.anio_ultima_matricula_valido - a.cohorte + 1, np.nan)
la = a[a.exit]
R['todas_salidas'] = dict(n=len(a), salidas=int(la.shape[0]), traslados=int(la.tras.sum()),
                         pct=float(la.tras.mean()),
                         por_anio={int(k): [int(len(v)), float(v.tras.mean())] for k, v in la.groupby('anio_salida')})

# ---------- guardar ----------
json.dump(R, open(OUT + 'resultados.json', 'w'), indent=1, ensure_ascii=False, default=float)
print(json.dumps(R, indent=1, ensure_ascii=False, default=float))
print(mn.round(3).to_string())
