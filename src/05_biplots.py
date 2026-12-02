"""05 · HJ-Biplot de carreras (Figura 3, Tabla 6) y biplot canónico por destino (Figura S1).
Genera outputs/biplots.json y las figuras."""
import pandas as pd, numpy as np, json, matplotlib
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUTPUT_DIR, load_base, N_BOOT, SEED, DEMRE_MATRICULA, INST_CODE
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from adjustText import adjust_text
from scipy import stats
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#555', 'axes.linewidth': .8})
OUT = str(OUTPUT_DIR) + '/'; R = {}
TR, NT, GR = '#E69F00', '#262626', '#7a7a7a'
FAC = {'MED': ('#7B2D8E', 'Ciencias Médicas'), 'SAL': ('#C62828', 'Ciencias de la Salud'),
       'HUM': ('#1565C0', 'Ciencias Humanas'), 'ING': ('#2E7D32', 'Ingeniería, Ciencia y Tecnología')}
SHORT = {'Tecnología Médica': 'Tec. Médica', 'Psicología': 'Psicología', 'Medicina Veterinaria': 'Med. Veterinaria',
         'Enfermería': 'Enfermería', 'Obstetricia y Puericultura': 'Obstetricia', 'Kinesiología': 'Kinesiología',
         'Derecho': 'Derecho', 'Química y Farmacia': 'Química y Farm.', 'Ing. Informática': 'Ing. Informática',
         'Nutrición y Dietética': 'Nutrición', 'Medicina': 'Medicina', 'Terapia Ocupacional': 'Terapia Ocup.',
         'Ing. Realidad Virtual': 'Ing. Realidad Virtual', 'Fonoaudiología': 'Fonoaudiología', 'Trabajo Social': 'Trabajo Social',
         'Ing. Comercial': 'Ing. Comercial', 'Ing. Civil Industrial': 'Ing. Civil Ind.', 'Ped. Inglés': 'Ped. Inglés',
         'Entrenador Actividad Física y Deporte': 'Entrenador Dep.', 'Periodismo': 'Periodismo',
         'Ped. Ed. Diferencial': 'Ped. Diferencial', 'Ped. Ed. Parvularia': 'Ped. Parvularia', 'Ped. Ed. Física': 'Ped. Ed. Física'}
LAB = {'Traslado': 'Traslado', 'SinTraslado': 'Salida sin\ntraslado', 'PropTraslado': '% traslados/salidas', 'Mujer': 'Mujeres',
       'PrimeraGen': '1.ª generación', 'IngDiferido': 'Ingreso diferido', 'Ingreso40': '40% menor ingreso', 'Trabaja': 'Trabaja',
       'EM_TP': 'EM técnico-prof.', 'Vespertina': 'Vespertina', 'NEM': 'NEM', 'Prom1Sem': 'Promedio 1.er sem.',
       'Reprob': '% reprobación', 'BajoRend': 'Bajo rendimiento', 'CobGratuidad': 'Cobertura gratuidad'}

# ================= HJ-BIPLOT =================
C = pd.read_csv(OUT + 'carreras.csv', index_col='carrera')
V = list(LAB)
X = C[V].values; Z = (X - X.mean(0)) / X.std(0, ddof=1)
U, s, Vt = np.linalg.svd(Z, full_matrices=False)
iner = s ** 2 / (s ** 2).sum()
J = U * s          # filas (carreras)
H = Vt.T * s       # columnas (variables)
# orientación: que Traslado quede abajo-derecha no importa; fijamos signo para que NEM tenga eje1 negativo (lectura estable)
if H[V.index('Reprob'), 0] < 0: J[:, 0] *= -1; H[:, 0] *= -1
if H[V.index('Traslado'), 1] > 0: J[:, 1] *= -1; H[:, 1] *= -1
qv = (H[:, :2] ** 2).sum(1) / (H ** 2).sum(1)
qr = (J[:, :2] ** 2).sum(1) / (J ** 2).sum(1)
ctr = (H[:, :2] ** 2) / (H[:, :2] ** 2).sum(0)
R['hj_inercia'] = (iner[:4] * 100).round(2).tolist()
R['hj_calidad_var'] = dict(zip(V, qv.round(3).tolist()))
R['hj_calidad_carrera'] = dict(zip(C.index, qr.round(3).tolist()))
R['hj_contrib_eje1'] = dict(zip(V, (ctr[:, 0] * 100).round(1).tolist())); R['hj_contrib_eje2'] = dict(zip(V, (ctr[:, 1] * 100).round(1).tolist()))
R['hj_coord_var'] = {v: H[i, :2].round(3).tolist() for i, v in enumerate(V)}
# correlations between program-level variables that sustain the reading (Spearman, n=23)
for a, b in [('PropTraslado', 'NEM'), ('PropTraslado', 'Prom1Sem'), ('PropTraslado', 'Reprob'), ('SinTraslado', 'Reprob'),
             ('SinTraslado', 'BajoRend'), ('SinTraslado', 'NEM'), ('Traslado', 'Reprob'), ('CobGratuidad', 'NEM'),
             ('Traslado', 'SinTraslado'), ('SinTraslado', 'EM_TP'), ('Traslado', 'CobGratuidad'), ('Traslado', 'IngDiferido')]:
    r, p = stats.spearmanr(C[a], C[b]); R[f'rho_{a}_{b}'] = [round(r, 3), round(p, 4)]
k = np.abs(J[:, :2]).max() / np.abs(H[:, :2]).max() * 0.95
fig, ax = plt.subplots(figsize=(8.6, 7.4))
ax.axhline(0, color='#bbb', lw=.6, zorder=0); ax.axvline(0, color='#bbb', lw=.6, zorder=0)
NUDGE = {'Mujer': (-0.55, 0.25), 'Ingreso40': (0.0, 0.25), 'CobGratuidad': (0.75, 0.25), 'PrimeraGen': (0.2, 0.2),
         'IngDiferido': (-0.3, 0.2), 'Traslado': (0.0, -0.3), 'SinTraslado': (0.35, -0.55), 'PropTraslado': (-0.4, -0.3),
         'Reprob': (0.1, 0.38), 'BajoRend': (0.25, 0.25), 'EM_TP': (0.3, 0.2), 'NEM': (-0.4, -0.1), 'Prom1Sem': (-0.55, 0.2),
         'Trabaja': (0.55, 0.0), 'Vespertina': (-0.55, 0.15)}
vtexts = []
for j, v in enumerate(V):
    col = TR if v in ('Traslado', 'PropTraslado') else NT if v == 'SinTraslado' else GR
    lw = 2.4 if col != GR else 1.1; alpha = 1 if qv[j] >= .35 else .4
    x, y = H[j, 0] * k, H[j, 1] * k
    ax.annotate('', xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color=col, lw=lw, alpha=alpha, mutation_scale=12), zorder=2)
    dx, dy = NUDGE.get(v, (0, 0))
    vtexts.append(ax.text(x + dx, y + dy, LAB[v], color=col, alpha=max(alpha, .65), fontsize=8.4 if col == GR else 9.6,
                          fontweight='bold' if col != GR else 'normal', ha='center', va='center', zorder=5,
                          bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=.75)))
ptexts = []
for i, (name, row) in enumerate(C.iterrows()):
    c = FAC[row.Facultad][0]
    ax.scatter(J[i, 0], J[i, 1], s=18 + row.n / 6, color=c, edgecolor='white', lw=.8, zorder=3, alpha=.95)
    ptexts.append(ax.text(J[i, 0], J[i, 1], SHORT.get(name, name), fontsize=7.6, color=c, zorder=4))
allx = np.r_[J[:, 0], H[:, 0] * k]; ally = np.r_[J[:, 1], H[:, 1] * k]
ax.set_xlim(allx.min() - 1.0, allx.max() + 1.4); ax.set_ylim(ally.min() - 0.8, ally.max() + 0.7)
adjust_text(ptexts, ax=ax, objects=vtexts, expand=(1.2, 1.4), force_text=(0.3, 0.5), arrowprops=dict(arrowstyle='-', color='#aaa', lw=.4))
for f, (c, lab) in FAC.items(): ax.scatter([], [], color=c, s=40, label=lab)
ax.legend(frameon=False, loc='upper left', fontsize=8, title='Facultad', title_fontsize=8)
ax.set_xlabel(f'Eje 1 ({iner[0]*100:.1f}% de inercia)'); ax.set_ylabel(f'Eje 2 ({iner[1]*100:.1f}% de inercia)')
for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
ax.text(.99, .01, 'Tamaño del punto proporcional al n de la carrera. Vectores atenuados: calidad de representación en el plano < 0.35.',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=7, color='#777')
plt.tight_layout(); plt.savefig(OUT + 'Fig3_HJBiplot_carreras.png', dpi=300, bbox_inches='tight'); plt.close()

# ================= BIPLOT CANÓNICO =================
I = pd.read_csv(OUT + 'estudiantes_biplot.csv')
W = ['NEM', 'Prom1Sem', 'Reprob', 'PrimeraGen', 'IngDiferido', 'Ingreso40', 'Trabaja', 'EM_TP', 'Mujer']
Xi = I[W].values.astype(float); Xi = (Xi - Xi.mean(0)) / Xi.std(0, ddof=1); g = I.Grupo.values; G = [1, 2, 3]
n, p = Xi.shape; nk = np.array([(g == k).sum() for k in G]); m = np.array([Xi[g == k].mean(0) for k in G])
Bm = sum(nk[i] * np.outer(m[i], m[i]) for i in range(3))
Wm = sum((Xi[g == k] - m[i]).T @ (Xi[g == k] - m[i]) for i, k in enumerate(G))
ev, A = np.linalg.eig(np.linalg.solve(Wm, Bm)); o = np.argsort(-ev.real); ev = ev.real[o][:2]; A = A.real[:, o][:, :2]
Sw = Wm / (n - 3); A = A / np.sqrt(np.diag(A.T @ Sw @ A))
wilks = np.prod(1 / (1 + ev)); R['can_eig'] = ev.round(5).tolist(); R['can_pct'] = (ev / ev.sum() * 100).round(1).tolist()
R['can_corr'] = np.sqrt(ev / (1 + ev)).round(3).tolist(); R['wilks'] = round(float(wilks), 4)
for j in range(2):  # Bartlett sequential tests
    L = np.prod(1 / (1 + ev[j:])); chi = -(n - 1 - (p + 3) / 2) * np.log(L); df = (p - j) * (3 - 1 - j)
    R[f'bartlett_{j+1}'] = [round(float(chi), 2), int(df), float(stats.chi2.sf(chi, df))]
# exits only: Hotelling T2 between Traslado and SinTraslado
a, b = Xi[g == 2], Xi[g == 3]; d_ = a.mean(0) - b.mean(0)
Sp = ((len(a) - 1) * np.cov(a.T) + (len(b) - 1) * np.cov(b.T)) / (len(a) + len(b) - 2)
T2 = len(a) * len(b) / (len(a) + len(b)) * d_ @ np.linalg.solve(Sp, d_)
F = (len(a) + len(b) - p - 1) / (p * (len(a) + len(b) - 2)) * T2
R['hotelling_salidas'] = [round(float(T2), 2), round(float(F), 3), p, len(a) + len(b) - p - 1, float(stats.f.sf(F, p, len(a) + len(b) - p - 1))]
# univariate differences between exits (for the text)
R['dif_salidas'] = {w: [round(float(I[I.Grupo == 2][w].mean()), 3), round(float(I[I.Grupo == 3][w].mean()), 3),
                         float(stats.mannwhitneyu(I[I.Grupo == 2][w], I[I.Grupo == 3][w]).pvalue)] for w in W}
M = m @ A                       # group markers
Sc = (Wm / (n - 3)) @ A         # variable markers (structure in canonical space)
corr = np.array([[np.corrcoef(Xi[:, j], Xi @ A[:, c])[0, 1] for c in range(2)] for j in range(p)])
R['can_struct'] = {w: corr[j].round(3).tolist() for j, w in enumerate(W)}
fig, ax = plt.subplots(figsize=(8.2, 5.6))
ax.axhline(0, color='#bbb', lw=.6, zorder=0); ax.axvline(0, color='#bbb', lw=.6, zorder=0)
sc = 1.25
CN = {'NEM': (0, .12), 'Prom1Sem': (.18, .08), 'Reprob': (-.05, .12), 'PrimeraGen': (.28, -.06), 'IngDiferido': (.0, -.12),
      'Ingreso40': (.26, .04), 'Trabaja': (-.08, -.1), 'EM_TP': (-.32, -.02), 'Mujer': (.2, .05)}
for j, w in enumerate(W):
    x, y = corr[j, 0] * sc, corr[j, 1] * sc
    ax.annotate('', xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color=GR, lw=1.1, alpha=.85, mutation_scale=10))
    dx, dy = CN[w]; ax.text(x + dx, y + dy, LAB[w], fontsize=8.4, color=GR, ha='center', va='center')
for i, (lab, c) in enumerate([('Continúa', '#9ca3af'), ('Traslado', TR), ('Salida sin traslado', NT)]):
    r = np.sqrt(stats.chi2.ppf(.95, 2) / nk[i])
    ax.add_patch(Circle(M[i], r, facecolor=c, alpha=.14, edgecolor=c, lw=1.6, zorder=2))
    ax.scatter(*M[i], color=c, s=55, zorder=3, edgecolor='white')
    pos = {0: (M[i, 0] + .3, -.17, 'left'), 1: (M[i, 0], M[i, 1] + r + .14, 'center'), 2: (M[i, 0] + r + .06, M[i, 1] - .05, 'left')}[i]
    ax.text(pos[0], pos[1], f'{lab}\n(n = {nk[i]:,})'.replace(',', '.'), color=c, ha=pos[2], va='center', fontweight='bold', fontsize=9.3)
ax.set_aspect('equal'); ax.set_xlim(-2.75, 1.75); ax.set_ylim(-1.25, 1.0)
ax.set_xlabel(f'Eje canónico 1 ({R["can_pct"][0]:.1f}%; correlación canónica = {R["can_corr"][0]:.2f})')
ax.set_ylabel(f'Eje canónico 2 ({R["can_pct"][1]:.1f}%; r = {R["can_corr"][1]:.2f})')
for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
ax.text(.99, .01, 'Círculos: regiones de confianza al 95% de las medias. Vectores: correlación de cada variable con los ejes (×1.25).',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=7, color='#777')
plt.tight_layout(); plt.savefig(OUT + 'FigS1_Biplot_canonico.png', dpi=300, bbox_inches='tight'); plt.close()
json.dump(R, open(OUT + 'biplots.json', 'w'), indent=1, ensure_ascii=False, default=float)

