"""Sensibilidad de la estimación (v1.2.0, diciembre de 2026). Genera Tabla S3 y la Figura 2 del artículo.

Salidas en outputs/: sensibilidad.json y fig2_curves.npy (grilla, probabilidades y bandas al 95%).
Parámetros: DT_N_BOOT (réplicas de la Figura 2; 300 en el artículo) y DT_N_BOOT_CL (réplicas del bootstrap
por conglomerados de los coeficientes; 1000 en el artículo).

1. Bootstrap por conglomerados del modelo con spline (Figura 2) corrigiendo la causa de no convergencia:
   en réplicas donde falta una facultad o cohorte, su variable indicadora queda constante en cero y la
   matriz de diseño es singular. Aquí se eliminan esas columnas en cada réplica.
2. Bootstrap por conglomerados (pares, por carrera) de los coeficientes clave del logit multinomial,
   incluida la diferencia traslado − salida sin traslado en Q5 (alternativa a la inferencia asintótica con 31 conglomerados).
3. Regresión logística con penalización de Firth para cada contraste frente a continuar (pocos eventos por parámetro).
4. Prueba de Hausman–McFadden del supuesto de independencia de alternativas irrelevantes (IIA).
"""
import json, os, numpy as np, pandas as pd, statsmodels.api as sm, scipy.stats as st, warnings
from pathlib import Path
warnings.filterwarnings('ignore')
src = (Path(__file__).parent / '01_analisis_principal.py').read_text(encoding='utf-8')
cut = src.index('pr = curve(ms, Xs_.values, None)')
exec(compile(src[:cut], '01_head', 'exec'))   # reconstruye d, X, m, Xs_, ms, curve, build_basis, grid ...

S = {}
keyv = ['gpa_Q1', 'gpa_Q5', 'reprob10', 'ingreso_diferido_2mas', 'pg1', 'nem_z', 'ingreso_40pct_inferior_cohorte']

# ---------- 1. bootstrap spline (corregido) ----------
def curve_sub(model, Xmat):
    out = []
    for v in grid:
        b = np.asarray(build_basis([v]))[0]
        Xg = Xmat.copy(); Xg[:, -3:] = b[1:]
        out.append(model.predict(Xg).mean(0))
    return np.array(out)

pr = curve_sub(ms, Xs_.values)
rng = np.random.default_rng(SEED); progs = d.carrera.unique()
boot, fail = [], {'singular': 0, 'no_conv': 0}
Xv = Xs_.values; yv = d.y.values; carr = d.carrera.values
for b in range(N_BOOT):
    s_ = rng.choice(progs, len(progs), replace=True)
    idx = np.concatenate([np.where(carr == p)[0] for p in s_])
    Xb = Xv[idx]; yb = yv[idx]
    keep = [0] + [j for j in range(1, Xb.shape[1]) if Xb[:, j].std() > 0]
    try:
        mb = sm.MNLogit(yb, Xb[:, keep]).fit(disp=0, maxiter=500)
        if not mb.mle_retvals.get('converged', True):
            mb = sm.MNLogit(yb, Xb[:, keep]).fit(disp=0, method='bfgs', maxiter=2000)
            if not mb.mle_retvals.get('converged', True):
                fail['no_conv'] += 1; continue
        boot.append(curve_sub(mb, Xv[:, keep]))
    except Exception:
        fail['singular'] += 1
boot = np.array(boot)
lo = np.percentile(boot, 2.5, 0); hi = np.percentile(boot, 97.5, 0)
S['boot_ok'] = int(len(boot)); S['boot_fail'] = fail
at = lambda v: int(np.argmin(abs(grid - v)))
S['pred_at'] = {f'{v:.1f}': [float(x) for x in pr[at(v)]] for v in [4.0, 5.5, 6.5]}
S['pred_ci_at'] = {f'{v:.1f}': [[float(lo[at(v), j]), float(hi[at(v), j])] for j in (1, 2)] for v in [4.0, 5.5, 6.5]}
S['min_transfer'] = [float(grid[np.argmin(pr[:, 1])]), float(pr[:, 1].min())]
np.save(Path(OUT) / 'fig2_curves.npy', np.stack([np.tile(grid, (3, 1)).T, pr, lo, hi]))

# ---------- 2. bootstrap por conglomerados del multinomial ----------
cols = list(X.columns); Xm = X.values
bb = []; clfail = {'no_conv': 0, 'error': 0}
rng = np.random.default_rng(SEED + 1)
N_BOOT_CL = int(os.environ.get('DT_N_BOOT_CL', 1000))  # 1000 en el artículo
for b in range(N_BOOT_CL):
    s_ = rng.choice(progs, len(progs), replace=True)
    idx = np.concatenate([np.where(carr == p)[0] for p in s_])
    Xb = Xm[idx]; yb = yv[idx]
    keep = [0] + [j for j in range(1, Xb.shape[1]) if Xb[:, j].std() > 0]
    try:
        mb = sm.MNLogit(yb, Xb[:, keep]).fit(disp=0, maxiter=500)
        if not mb.mle_retvals.get('converged', True):
            mb = sm.MNLogit(yb, Xb[:, keep]).fit(disp=0, method='bfgs', maxiter=5000, gtol=1e-6)
            if not mb.mle_retvals.get('converged', True): clfail['no_conv'] += 1; continue
        kc = [cols[j] for j in keep]; P = mb.params
        rec = {}
        for v in keyv:
            i = kc.index(v); rec['T|' + v] = P[i, 0]; rec['S|' + v] = P[i, 1]
        rec['diffQ5'] = rec['T|gpa_Q5'] - rec['S|gpa_Q5']; rec['diffQ1'] = rec['T|gpa_Q1'] - rec['S|gpa_Q1']
        bb.append(rec)
    except Exception:
        clfail['error'] += 1
bb = pd.DataFrame(bb)
S['clboot_ok'] = int(len(bb)); S['clboot_fail'] = clfail
S['clboot'] = {c: [float(np.exp(m.params.iloc[:, 0 if c.startswith('T') else 1][c[2:]])) if '|' in c else None,
                   float(np.exp(np.percentile(bb[c], 2.5))), float(np.exp(np.percentile(bb[c], 97.5)))] for c in bb.columns}
for c in ['diffQ5', 'diffQ1']:
    point = (m.params.iloc[:, 0]['gpa_' + c[-2:]] - m.params.iloc[:, 1]['gpa_' + c[-2:]])
    p_two = 2 * min((bb[c] <= 0).mean(), (bb[c] >= 0).mean())
    S['clboot'][c] = [float(np.exp(point)), float(np.exp(np.percentile(bb[c], 2.5))), float(np.exp(np.percentile(bb[c], 97.5))), float(p_two)]

# ---------- 3. Firth ----------
def firth(Xf, yf, maxiter=100, tol=1e-8):
    beta = np.zeros(Xf.shape[1])
    for _ in range(maxiter):
        p = 1 / (1 + np.exp(-Xf @ beta)); W = p * (1 - p)
        XtWX = Xf.T @ (Xf * W[:, None]); inv = np.linalg.inv(XtWX)
        h = np.einsum('ij,jk,ik->i', Xf * np.sqrt(W)[:, None], inv, Xf * np.sqrt(W)[:, None])
        U = Xf.T @ (yf - p + h * (0.5 - p))
        step = inv @ U
        while np.abs(step).max() > 5: step /= 2
        beta = beta + step
        if np.abs(step).max() < tol: break
    p = 1 / (1 + np.exp(-Xf @ beta)); W = p * (1 - p)
    se = np.sqrt(np.diag(np.linalg.inv(Xf.T @ (Xf * W[:, None]))))
    return beta, se
S['firth'] = {}
for k, lab in [(1, 'T'), (2, 'S')]:
    sub = np.isin(yv, [0, k]); Xf = Xm[sub]; yf = (yv[sub] == k).astype(float)
    keep = [0] + [j for j in range(1, Xf.shape[1]) if Xf[:, j].std() > 0]
    bta, se = firth(Xf[:, keep], yf); kc = [cols[j] for j in keep]
    S['firth']['n_' + lab] = [int(sub.sum()), int(yf.sum())]
    for v in keyv:
        i = kc.index(v); S['firth'][lab + '|' + v] = [float(np.exp(bta[i])), float(np.exp(bta[i] - 1.96 * se[i])), float(np.exp(bta[i] + 1.96 * se[i]))]
S['epv'] = {'transfers': int((yv == 1).sum()), 'exits_without': int((yv == 2).sum()), 'params_per_equation': int(X.shape[1])}

# ---------- 4. Hausman–McFadden (IIA) ----------
mf = sm.MNLogit(yv, Xm).fit(disp=0, maxiter=500)
S['iia'] = {}
for omit, keepk, j in [(2, 1, 0), (1, 2, 1)]:
    sub = yv != omit; Xr = Xm[sub]; yr = (yv[sub] == keepk).astype(float)
    keep = [0] + [c for c in range(1, Xr.shape[1]) if Xr[:, c].std() > 0]
    mr = sm.Logit(yr, Xr[:, keep]).fit(disp=0, maxiter=500)
    sl = keep[1:]  # sin constante
    br = mr.params[1:]; bf = mf.params[sl, j]
    Vr = mr.cov_params()[1:, 1:]; k = Xm.shape[1]
    Vf_full = mf.cov_params(); idx = [j * k + c for c in sl]; Vf = Vf_full[np.ix_(idx, idx)]
    dlt = br - bf; Dv = Vr - Vf
    H = float(dlt @ np.linalg.pinv(Dv) @ dlt); dfh = int(np.linalg.matrix_rank(Dv))
    S['iia']['omit_' + ('sin_traslado' if omit == 2 else 'traslado')] = [H, dfh, float(st.chi2.sf(max(H, 0), dfh))]

json.dump(S, open(Path(OUT) / 'sensibilidad.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(S, indent=1, ensure_ascii=False))
