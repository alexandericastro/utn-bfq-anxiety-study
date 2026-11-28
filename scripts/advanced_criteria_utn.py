import os
import numpy as np
import pandas as pd
from scipy import stats

out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_path = os.path.join(out_dir, "data", "utn_bfq_anxiety_anonymized_N277.csv")
df = pd.read_csv(data_path)

# Encode demographics
df["Sexo_Mujer"] = (df["Sexo"] == "Femenino").astype(int)
age_map = {"17 a 22": 1, "23 a 28": 2, "29 a 34": 3, "35 a 40": 4, "Más de 40": 5}
df["Edad_Ord"] = df["Rango_Edad"].map(age_map)
sem_map = {"Primer semestre": 1, "Segundo semestre": 2, "Tercer semestre": 3}
df["Semestre_Ord"] = df["Semestre"].map(sem_map)

print("==========================================================")
print("1. ANÁLISIS A NIVEL DE FACETAS (LAS 8 SUBDIMENSIONES NO-EE)")
print("==========================================================")
facets = ["Di_mean", "Do_mean", "Cp_mean", "Co_mean", "Es_mean", "Pe_mean", "Ac_mean", "Ae_mean"]
facet_labels = {
    "Di_mean": "Dinamismo (E)",
    "Do_mean": "Dominancia (E)",
    "Cp_mean": "Cooperación/Empatía (A)",
    "Co_mean": "Cordialidad (A)",
    "Es_mean": "Escrupulosidad/Orden (T)",
    "Pe_mean": "Perseverancia (T)",
    "Ac_mean": "Apertura a la Cultura (AM)",
    "Ae_mean": "Apertura a la Experiencia (AM)"
}

y = df["Sintomatologia_Ansiosa"].values
for f in facets:
    r, p = stats.pearsonr(df[f], y)
    print(f"  {facet_labels[f]:32s}: r = {r:+.3f}, p = {p:.4f}")

# Multiple regression with all 8 facets + Sexo + Edad + Lie
pred_facets = ["Sexo_Mujer", "Edad_Ord", "Distorsion_Lie"] + facets
X_f = df[pred_facets].values
n, k = X_f.shape
Xd = np.column_stack([np.ones(n), X_f])
beta = np.linalg.lstsq(Xd, y, rcond=None)[0]
resid = y - Xd @ beta
r2_f = 1 - np.sum(resid**2) / np.sum((y - y.mean())**2)
adj_r2_f = 1 - (1 - r2_f) * (n - 1) / (n - k - 1)
mse = np.sum(resid**2) / (n - k - 1)
se = np.sqrt(np.diag(mse * np.linalg.inv(Xd.T @ Xd)))
t_vals = beta / se
p_vals = 2 * (1 - stats.t.cdf(np.abs(t_vals), df=n - k - 1))
std_b = beta[1:] * (X_f.std(axis=0, ddof=1) / y.std(ddof=1))

print(f"\n  Regresión Múltiple por Facetas (R2 = {r2_f:.3f}, Adj R2 = {adj_r2_f:.3f}):")
for name, sb, tv, pv in zip(pred_facets, std_b, t_vals[1:], p_vals[1:]):
    lbl = facet_labels.get(name, name)
    sig = "***" if pv < 0.001 else ("**" if pv < 0.01 else ("*" if pv < 0.05 else "ns"))
    print(f"    {lbl:32s}: beta = {sb:+.3f}, t = {tv:+.2f}, p = {pv:.4f} ({sig})")

print("\n==========================================================")
print("2. DIAGNÓSTICOS DE SUPUESTOS OLS (VIF, SHAPIRO-WILK, KMO)")
print("==========================================================")
m3_cols = ["Sexo_Mujer", "Edad_Ord", "Semestre_Ord", "Energia", "Afabilidad", "Teson", "Apertura_Mental", "Distorsion_Lie"]
X3 = df[m3_cols].values
X3_d = np.column_stack([np.ones(n), X3])
b3 = np.linalg.lstsq(X3_d, y, rcond=None)[0]
res3 = y - X3_d @ b3

# Shapiro-Wilk on residuals
sw_stat, sw_p = stats.shapiro(res3)
print(f"  Normalidad de residuos (Shapiro-Wilk): W = {sw_stat:.4f}, p = {sw_p:.4f} ({'CUMPLE normalidad' if sw_p > 0.05 else 'Desviación leve'})")

# VIF for each predictor
print("  Factor de Inflación de Varianza (VIF, umbral < 5.0):")
for j, col in enumerate(m3_cols):
    yj = X3[:, j]
    Xj = np.delete(X3, j, axis=1)
    Xj_d = np.column_stack([np.ones(n), Xj])
    bj = np.linalg.lstsq(Xj_d, yj, rcond=None)[0]
    r2j = 1 - np.sum((yj - Xj_d @ bj)**2) / np.sum((yj - yj.mean())**2)
    vif = 1.0 / (1.0 - r2j)
    print(f"    {col:20s}: VIF = {vif:.2f}")

# KMO and Bartlett's test on the 10 subscales
sub10 = df[["Di_mean", "Do_mean", "Cp_mean", "Co_mean", "Es_mean", "Pe_mean", "Ce_mean", "Ci_mean", "Ac_mean", "Ae_mean"]].values
R = np.corrcoef(sub10, rowvar=False)
R_inv = np.linalg.inv(R)
D_inv = np.diag(1.0 / np.sqrt(np.diag(R_inv)))
P_mat = -D_inv @ R_inv @ D_inv
np.fill_diagonal(P_mat, 0)
R_off = R.copy()
np.fill_diagonal(R_off, 0)
kmo = np.sum(R_off**2) / (np.sum(R_off**2) + np.sum(P_mat**2))
p_dim = sub10.shape[1]
bartlett_chi2 = -(n - 1 - (2*p_dim + 5)/6.0) * np.log(np.linalg.det(R))
bartlett_df = p_dim * (p_dim - 1) / 2
bartlett_p = 1 - stats.chi2.cdf(bartlett_chi2, bartlett_df)
print(f"  Adecuación Muestral KMO (10 subescalas BFQ): KMO = {kmo:.3f}")
print(f"  Prueba de Esfericidad de Bartlett: chi2({int(bartlett_df)}) = {bartlett_chi2:.2f}, p = {bartlett_p:.2e}")

print("\n==========================================================")
print("3. ANÁLISIS DE MEDIACIÓN FORMAL (BOOTSTRAP 5,000 ITERACIONES - HAYES)")
print("   Ruta: Edad -> [Tesón, Energía] -> Sintomatología Ansiosa (controlando Sexo)")
print("==========================================================")
rng = np.random.default_rng(42)
B = 5000
x_age = df["Edad_Ord"].values
c_sex = df["Sexo_Mujer"].values
m_tes = df["Teson"].values
m_ene = df["Energia"].values
y_anx = df["Sintomatologia_Ansiosa"].values

def get_indirect(idx):
    xa, cs, mt, me, ya = x_age[idx], c_sex[idx], m_tes[idx], m_ene[idx], y_anx[idx]
    # a1: xa -> mt (controlling sex)
    X_a = np.column_stack([np.ones(len(idx)), xa, cs])
    a1 = np.linalg.lstsq(X_a, mt, rcond=None)[0][1]
    a2 = np.linalg.lstsq(X_a, me, rcond=None)[0][1]
    # b1, b2, c_prime: xa + mt + me + cs -> ya
    X_b = np.column_stack([np.ones(len(idx)), xa, mt, me, cs])
    bb = np.linalg.lstsq(X_b, ya, rcond=None)[0]
    c_prime, b1, b2 = bb[1], bb[2], bb[3]
    # c total: xa + cs -> ya
    c_tot = np.linalg.lstsq(X_a, ya, rcond=None)[0][1]
    return a1*b1, a2*b2, a1*b1 + a2*b2, c_prime, c_tot

full_idx = np.arange(n)
ind_tes, ind_ene, ind_tot, c_pr, c_tot = get_indirect(full_idx)

boot_tes, boot_ene, boot_tot, boot_cpr = [], [], [], []
for _ in range(B):
    b_idx = rng.integers(0, n, size=n)
    it, ie, itot, cp, _ = get_indirect(b_idx)
    boot_tes.append(it)
    boot_ene.append(ie)
    boot_tot.append(itot)
    boot_cpr.append(cp)

def ci95(arr):
    return np.percentile(arr, 2.5), np.percentile(arr, 97.5)

ci_t = ci95(boot_tes)
ci_e = ci95(boot_ene)
ci_tot = ci95(boot_tot)
ci_cp = ci95(boot_cpr)
pct_med = (ind_tot / c_tot) * 100

print(f"  Efecto Total (c) Edad -> Ansiedad         : {c_tot:+.4f}")
print(f"  Efecto Directo (c') tras mediadores       : {c_pr:+.4f} | IC 95% [{ci_cp[0]:+.4f}, {ci_cp[1]:+.4f}] ({'NO sig -> Mediación TOTAL' if ci_cp[0] <= 0 <= ci_cp[1] else 'Parcial'})")
print(f"  Efecto Indirecto vía Tesón (a1*b1)        : {ind_tes:+.4f} | IC 95% [{ci_t[0]:+.4f}, {ci_t[1]:+.4f}] ({'SIGNIFICATIVO' if ci_t[1] < 0 or ci_t[0] > 0 else 'ns'})")
print(f"  Efecto Indirecto vía Energía (a2*b2)      : {ind_ene:+.4f} | IC 95% [{ci_e[0]:+.4f}, {ci_e[1]:+.4f}] ({'SIGNIFICATIVO' if ci_e[1] < 0 or ci_e[0] > 0 else 'ns'})")
print(f"  Efecto Indirecto Total (a1*b1 + a2*b2)    : {ind_tot:+.4f} | IC 95% [{ci_tot[0]:+.4f}, {ci_tot[1]:+.4f}] ({pct_med:.1f}% del efecto total mediado)")

print("\n==========================================================")
print("4. OMEGA DE MCDONALD (omega_t) PARA LAS 6 ESCALAS DEL BFQ")
print("==========================================================")
BFQ_KEY = {
    "Energia": ([1, 25, 53, 68, 94, 114, 13, 39, 59, 73, 108, 117], [7, 37, 65, 78, 99, 121, 19, 31, 61, 71, 95, 109]),
    "Afabilidad": ([3, 10, 34, 44, 48, 86, 111, 22, 52, 88, 93, 126], [4, 28, 64, 70, 100, 130, 16, 40, 74, 128]),
    "Teson": ([8, 26, 57, 79, 106, 129, 20, 46, 49, 75, 96, 115], [2, 32, 66, 82, 110, 132, 14, 38, 54, 85, 107, 125]),
    "Estabilidad_Emocional": ([9, 27, 50, 81, 89, 102, 21, 43, 58, 76, 91, 119, 122], [15, 33, 62, 69, 98, 120, 45, 63, 83, 104, 116]),
    "Sintomatologia_Ansiosa_Ce": ([15, 33, 62, 69, 98, 120], [9, 27, 50, 81, 89, 102]),
    "Apertura_Mental": ([5, 29, 60, 87, 105, 112, 23, 41, 56, 72, 97, 118], [11, 47, 55, 77, 90, 124, 17, 35, 42, 51, 67, 103, 123, 131]),
    "Distorsion_Lie": ([6, 12, 18, 24, 30, 36, 80, 84, 92, 101, 113, 127], [])
}

def mcdonald_omega(mat):
    # 1-factor principal axis / eigendecomposition on covariance matrix
    cov = np.cov(mat, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    idx_max = np.argmax(eigvals)
    loadings = eigvecs[:, idx_max] * np.sqrt(max(eigvals[idx_max], 0))
    if np.sum(loadings) < 0:
        loadings = -loadings
    common = (np.sum(loadings))**2
    uniqueness = np.sum(np.maximum(np.diag(cov) - loadings**2, 0))
    return common / (common + uniqueness)

for name, (pos, neg) in BFQ_KEY.items():
    parts = [df[[f"BFQ_{i:03d}" for i in pos]].values]
    if neg:
        parts.append(6 - df[[f"BFQ_{i:03d}" for i in neg]].values)
    mat = np.hstack(parts)
    om = mcdonald_omega(mat)
    print(f"  {name:28s}: omega = {om:.3f}")
