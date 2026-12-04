"""06 · Análisis complementarios: cotas de identificación parcial (sección 4.1), riesgos competitivos
(Figura 4), calibración (Figura S2) e imputación múltiple (Tabla S1). Exporta además la base para
el modelo multinivel, que se estima con 07_multinivel.R. Genera outputs/extra.json."""
import pandas as pd, numpy as np, json, warnings, subprocess
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
warnings.filterwarnings('ignore')
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, SEED
N_IMP = int(os.environ.get('DT_N_IMP', 20))
OUT = str(OUTPUT_DIR) + '/'; R = {}
TR, NT = '#E69F00', '#262626'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
rng = np.random.default_rng(SEED)

d0 = load_base(); d0 = d0[d0.excluido_analisis == 0].copy()
coh = d0[d0.cohorte <= 2024].copy()
dc = coh.grat_anio_cambio_ies - coh.cohorte
coh['y'] = np.where(coh.abandono_1er_anio == 1, np.where((coh.grat_tipo_cambio == 1) & (dc == 1), 1, 2), 0)

# ================= 1. COTAS (identificación parcial) =================
g = coh[coh.grat_ingreso_nac == 1]; ng = coh[coh.grat_ingreso_nac == 0]
N = len(coh); Tg = int((g.y == 1).sum()); Sg = int((g.y == 2).sum()); Eng = int((ng.abandono_1er_anio == 1).sum())
E = Tg + Sg + Eng
p_tras_g = Tg / (Tg + Sg)
R['cotas'] = dict(N=N, n_grat=len(g), n_sin_grat=len(ng), traslados_grat=Tg, sin_traslado_grat=Sg, salidas_sin_grat=Eng, salidas_total=E,
    # proporción de traslados entre todas las salidas de la cohorte completa
    prop_tras_inf=Tg / E,                         # ningún estudiante sin gratuidad se trasladó
    prop_tras_sup=(Tg + Eng) / E,                 # todos los estudiantes sin gratuidad que salieron se trasladaron
    prop_tras_mar=(Tg + p_tras_g * Eng) / E,      # misma tasa de traslado que con gratuidad
    # tasa de salida del sistema (sobre toda la cohorte)
    sal_sist_inf=Sg / N, sal_sist_sup=(Sg + Eng) / N, sal_sist_mar=(Sg + (1 - p_tras_g) * Eng) / N,
    sal_inst=E / N)
c = R['cotas']
# supuesto monótono: quienes no tienen gratuidad (mayores ingresos) se trasladan al menos tanto como quienes la tienen
c['prop_tras_mono'] = [c['prop_tras_mar'], c['prop_tras_sup']]
c['sal_sist_mono'] = [c['sal_sist_inf'], c['sal_sist_mar']]
# sensibilidad: si una fracción f de las "salidas sin traslado" con gratuidad fueran traslados no registrados
c['sens_f'] = {f: (Tg + f * Sg + p_tras_g * Eng) / E for f in (0.1, 0.2, 0.3)}

# ================= 2. RIESGOS COMPETITIVOS (Aalen–Johansen, tiempo discreto) =================
a = d0[(d0.cohorte <= 2023) & (d0.grat_ingreso_nac == 1)].copy()
a['last'] = a.anio_ultima_matricula_valido
a['tmax'] = 2024 - a.cohorte + 1            # años de seguimiento en que la salida y su destino son observables
a['t_exit'] = np.where(a.interrupcion == 1, a['last'] - a.cohorte + 1, np.nan)
a['tras'] = (a.interrupcion == 1) & (a.grat_tipo_cambio == 1) & ((a.grat_anio_cambio_ies - a['last']) == 1)
# fin de observación: año de salida, último año matriculado (titulados/egresados) o fin del seguimiento
a['t_obs'] = np.where(a.interrupcion == 1, a.t_exit, np.minimum(a['last'].fillna(2024).clip(upper=2024) - a.cohorte + 1, a.tmax))
a['ev'] = np.where((a.interrupcion == 1) & (a.t_exit <= a.tmax), np.where(a.tras, 1, 2), 0)
a.loc[(a.interrupcion == 1) & (a.t_exit > a.tmax), 't_obs'] = a.tmax
a = a[a.t_obs >= 1]

def aj(df, T=4):
    S = 1.0; F1 = []; F2 = []; f1 = f2 = 0; risk = []
    for t in range(1, T + 1):
        at = (df.t_obs >= t).sum()
        if at == 0: F1.append(f1); F2.append(f2); risk.append(0); continue
        e1 = ((df.t_obs == t) & (df.ev == 1)).sum(); e2 = ((df.t_obs == t) & (df.ev == 2)).sum()
        f1 += S * e1 / at; f2 += S * e2 / at; S *= 1 - (e1 + e2) / at
        F1.append(f1); F2.append(f2); risk.append(int(at))
    return np.array(F1), np.array(F2), risk
F1, F2, risk = aj(a)
B = []
for b in range(1000):
    s = a.sample(len(a), replace=True, random_state=int(rng.integers(1e9)))
    B.append(np.r_[aj(s)[0], aj(s)[1]])
B = np.array(B); lo = np.percentile(B, 2.5, 0); hi = np.percentile(B, 97.5, 0)
R['cif'] = dict(n=len(a), en_riesgo=risk, traslado=F1.round(4).tolist(), sin_traslado=F2.round(4).tolist(),
                tras_lo=lo[:4].round(4).tolist(), tras_hi=hi[:4].round(4).tolist(), sin_lo=lo[4:].round(4).tolist(), sin_hi=hi[4:].round(4).tolist(),
                prop_tras=(F1 / (F1 + F2)).round(4).tolist())
fig, ax = plt.subplots(figsize=(6.5, 4.2)); t = np.arange(0, 5)
for F, l, h, lab, col, mk in [(F1, lo[:4], hi[:4], 'Traslado a otra institución', TR, 'o'), (F2, lo[4:], hi[4:], 'Salida sin traslado registrado', NT, 's')]:
    ax.plot(t, np.r_[0, F] * 100, color=col, lw=2.2, marker=mk, ms=5, label=lab)
    ax.fill_between(t, np.r_[0, l] * 100, np.r_[0, h] * 100, color=col, alpha=.15, lw=0)
    dy = -0.55 if mk == 'o' else 0.55
    for x_, v_ in zip(t[1:], F): ax.text(x_, v_ * 100 + (dy if x_ > 1 else -dy), f'{v_*100:.1f}%', color=col, fontsize=8, ha='center', va='center', fontweight='bold', bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=.7))
ax.set_xticks(range(0, 5)); ax.set_xticklabels(['Ingreso', 'Fin 1.er año', 'Fin 2.º año', 'Fin 3.er año', 'Fin 4.º año'])
ax.set_ylabel('Incidencia acumulada (% de la cohorte)'); ax.set_xlim(0, 4.45); ax.set_ylim(0, None); ax.grid(alpha=.25); ax.legend(frameon=False, loc='upper left')
for i, n_ in enumerate(risk): ax.text(i + 1, -0.13, f'en riesgo: {n_:,}'.replace(',', '.'), transform=ax.get_xaxis_transform(), ha='center', fontsize=7, color='#666')
for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
plt.tight_layout(); plt.savefig(OUT + 'Fig4_incidencia_acumulada.png', dpi=300, bbox_inches='tight'); plt.close()

# ================= base de modelos =================
d = coh[coh.grat_ingreso_nac == 1].copy()
d['reprob'] = d.asignaturas_reprobadas_1er_anio / d.asignaturas_inscritas_1er_anio.replace(0, np.nan)
d['mujer'] = (d.genero == 'Femenino').astype(int)
d['pg1'] = (d.primera_generacion == 1).astype(int)
for c_ in ['trabaja', 'tiene_hijos', 'ingreso_diferido_2mas', 'ingreso_40pct_inferior_cohorte']: d[c_] = d[c_].fillna(0)
qcut = d.promedio_1er_semestre.quantile([.2, .4, .6, .8]).values
def quint(x): return pd.cut(x, [-np.inf, *qcut, np.inf], labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5'])
entry = ['mujer', 'ingreso_diferido_2mas', 'jornada_vespertina', 'em_tecnico_profesional', 'extranjero', 'pg1',
         'ingreso_40pct_inferior_cohorte', 'trabaja', 'tiene_hijos', 'nem_z']
nem_m, nem_s = d.NEM.mean(), d.NEM.std()
def design(df):
    X = df[entry[:-1]].astype(float).copy(); X['nem_z'] = (df.NEM - nem_m) / nem_s
    q = quint(df.promedio_1er_semestre)
    for k in ['Q1', 'Q2', 'Q4', 'Q5']: X['gpa_' + k] = (q == k).astype(float)
    X['reprob10'] = df.reprob * 10
    fe = pd.get_dummies(df[['cohorte', 'facultad']].astype(str), drop_first=True).astype(float)
    return sm.add_constant(pd.concat([X, fe], axis=1))
cc = d.dropna(subset=['promedio_1er_semestre', 'reprob', 'NEM']).copy()
# exportar para el modelo multinivel en R
Xc = design(cc); Xc['y'] = cc.y.values; Xc['carrera'] = pd.factorize(cc.carrera)[0]
Xc.to_csv(OUT + 'multinivel_input.csv', index=False)

# ================= 4. CALIBRACIÓN Y UTILIDAD =================
fac = pd.get_dummies(cc.facultad, drop_first=True).astype(float)
X4 = pd.concat([design(cc)[entry + ['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5', 'reprob10']], fac], axis=1)
sets = {'sem1': entry + ['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5'], 'anio1': entry + ['gpa_Q1', 'gpa_Q2', 'gpa_Q4', 'gpa_Q5', 'reprob10']}
tr = (cc.cohorte <= 2023).values; te = (cc.cohorte == 2024).values
yy = (cc.y > 0).astype(int).values
cal = {}
fig, axs = plt.subplots(1, 2, figsize=(9, 4))
for (k, vs), ax, lab in zip(sets.items(), axs, ['Al cierre del 1.er semestre', 'Al cierre del 1.er año']):
    Xv = pd.concat([X4[vs], fac], axis=1).values
    clf = LogisticRegression(max_iter=3000).fit(Xv[tr], yy[tr]); p = clf.predict_proba(Xv[te])[:, 1]; y_ = yy[te]
    lp = np.log(p / (1 - p))
    slope_m = sm.Logit(y_, sm.add_constant(lp)).fit(disp=0)
    citl = sm.GLM(y_, np.ones((len(y_), 1)), family=sm.families.Binomial(), offset=lp).fit()
    order = np.argsort(-p); cap = {}
    for frac in (0.10, 0.20):
        top = order[:int(round(frac * len(p)))]
        cap[f'{int(frac*100)}'] = dict(detectadas=float(y_[top].sum() / y_.sum()), precision=float(y_[top].mean()), n=len(top))
    # por destino: qué parte de traslados y de salidas sin traslado se detecta en el 20% superior
    ydest = cc.y.values[te]; top20 = order[:int(round(.2 * len(p)))]
    cap['20_por_destino'] = dict(traslado=float((ydest[top20] == 1).sum() / (ydest == 1).sum()), sin_traslado=float((ydest[top20] == 2).sum() / (ydest == 2).sum()))
    cal[k] = dict(auc=float(roc_auc_score(y_, p)), brier=float(brier_score_loss(y_, p)), brier_ref=float(y_.mean() * (1 - y_.mean())),
                  pendiente=float(slope_m.params[1]), pendiente_ci=[float(x) for x in slope_m.conf_int()[1]],
                  citl=float(citl.params[0]), citl_ci=[float(x) for x in citl.conf_int()[0]], esperado=float(p.sum()), observado=int(y_.sum()),
                  captura=cap, n=int(len(y_)))
    bins = pd.qcut(p, 10, labels=False, duplicates='drop')
    pm = pd.Series(p).groupby(bins).mean(); om = pd.Series(y_).groupby(bins).mean(); nb = pd.Series(y_).groupby(bins).size()
    se = np.sqrt(om * (1 - om) / nb)
    ax.errorbar(pm * 100, om * 100, yerr=1.96 * se * 100, fmt='o', color='#1f2937', ms=5, capsize=2, lw=1)
    m_ = max(pm.max() * 100, ((om + 1.96 * se) * 100).max()) * 1.08
    ax.plot([0, m_], [0, m_], color='#999', lw=1, ls='--', zorder=0)
    ax.set_xlim(0, m_); ax.set_ylim(0, m_); ax.set_aspect('equal')
    ax.set_title(lab, fontsize=9.5); ax.set_xlabel('Probabilidad predicha de salida (%)'); ax.set_ylabel('Salida observada (%)')
    ax.text(.04, .96, f"AUC = {cal[k]['auc']:.2f}\nPendiente = {cal[k]['pendiente']:.2f}\nBrier = {cal[k]['brier']:.3f}", transform=ax.transAxes, va='top', fontsize=8)
    for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
plt.tight_layout(); plt.savefig(OUT + 'FigS2_calibracion.png', dpi=300, bbox_inches='tight'); plt.close()
R['calibracion'] = cal

# ================= 5. IMPUTACIÓN MÚLTIPLE =================
dm = d.copy()
imp_vars = ['promedio_1er_semestre', 'reprob', 'NEM', 'mujer', 'ingreso_diferido_2mas', 'jornada_vespertina', 'em_tecnico_profesional',
            'extranjero', 'pg1', 'ingreso_40pct_inferior_cohorte', 'trabaja', 'tiene_hijos', 'cohorte']
Z = dm[imp_vars].astype(float).copy()
Z['ys1'] = (dm.y == 1).astype(float); Z['ys2'] = (dm.y == 2).astype(float)  # el resultado entra al modelo de imputación
for k, v in pd.get_dummies(dm.facultad, drop_first=True).astype(float).items(): Z['f_' + k[:6]] = v.values
M = N_IMP; keyv = ['gpa_Q1', 'gpa_Q5', 'reprob10', 'pg1', 'ingreso_diferido_2mas', 'nem_z']; est = {j: {v: [] for v in keyv} for j in (0, 1)}
R['mi_n'] = int(len(dm)); R['mi_miss'] = int(dm[['promedio_1er_semestre', 'reprob', 'NEM']].isna().any(axis=1).sum())
for mth in range(M):
    imp = IterativeImputer(sample_posterior=True, random_state=100 + mth, max_iter=15)
    Zi = pd.DataFrame(imp.fit_transform(Z), columns=Z.columns, index=dm.index)
    di = dm.copy()
    di['promedio_1er_semestre'] = Zi.promedio_1er_semestre.clip(1, 7); di['reprob'] = Zi.reprob.clip(0, 1); di['NEM'] = Zi.NEM
    Xi = design(di)
    mm = sm.MNLogit(di.y.values, Xi).fit(disp=0, maxiter=300, cov_type='cluster', cov_kwds={'groups': pd.factorize(di.carrera)[0]})
    for j in (0, 1):
        for v in keyv: est[j][v].append((mm.params.iloc[:, j][v], mm.bse.iloc[:, j][v] ** 2))
mi = {}
for j, lab in [(0, 'Traslado'), (1, 'Sin traslado')]:
    for v in keyv:
        q = np.array([e[0] for e in est[j][v]]); u = np.array([e[1] for e in est[j][v]])
        qb = q.mean(); W = u.mean(); Bv = q.var(ddof=1); T = W + (1 + 1 / M) * Bv
        mi[f'{lab}|{v}'] = [float(np.exp(qb)), float(np.exp(qb - 1.96 * np.sqrt(T))), float(np.exp(qb + 1.96 * np.sqrt(T)))]
R['mi'] = mi

json.dump(R, open(OUT + 'extra.json', 'w'), indent=1, ensure_ascii=False, default=float)
print(json.dumps({k: R[k] for k in ['cotas', 'cif', 'calibracion', 'mi']}, indent=1, ensure_ascii=False, default=float))
