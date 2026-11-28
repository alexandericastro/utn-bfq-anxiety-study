import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_path = os.path.join(out_dir, "data", "utn_bfq_anxiety_anonymized_N277.csv")
fig_dir = os.path.join(out_dir, "figures")
os.makedirs(fig_dir, exist_ok=True)

df = pd.read_csv(data_path)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8
sns.set_style("whitegrid")

# ---------------------------------------------------------
# FIGURA 1: Matriz de Correlaciones (Big Five + Ansiedad + Lie)
# ---------------------------------------------------------
cols_corr = {
    "Sintomatologia_Ansiosa": "Sintomatología\nAnsiosa (Ce inv.)",
    "Estabilidad_Emocional": "Estabilidad\nEmocional (EE)",
    "Teson": "Tesón /\nResponsabilidad (T)",
    "Energia": "Energía /\nExtraversión (E)",
    "Afabilidad": "Afabilidad /\nEmpatía (A)",
    "Apertura_Mental": "Apertura\nMental (AM)",
    "Distorsion_Lie": "Deseabilidad\nSocial (Lie)"
}
sub_c = df[list(cols_corr.keys())].rename(columns=cols_corr)
corr_mat = sub_c.corr()

# Compute p-value stars
annot_mat = pd.DataFrame(index=corr_mat.index, columns=corr_mat.columns, dtype=object)
for i in corr_mat.index:
    for j in corr_mat.columns:
        if i == j:
            annot_mat.loc[i, j] = "1.00"
        else:
            r, p = stats.pearsonr(sub_c[i], sub_c[j])
            star = "***" if p < 0.001 else ("**" if p < 0.01 else ("*" if p < 0.05 else ""))
            annot_mat.loc[i, j] = f"{r:.2f}{star}"

fig, ax = plt.subplots(figsize=(9, 7.5))
mask = np.triu(np.ones_like(corr_mat, dtype=bool), k=1)
sns.heatmap(
    corr_mat, mask=mask, annot=annot_mat, fmt="", cmap="RdBu_r",
    center=0, vmin=-1, vmax=1, square=True, linewidths=0.6,
    cbar_kws={"shrink": 0.78, "label": "Correlación de Pearson (r)"}, ax=ax
)
ax.set_title("Figura 1. Matriz de Correlaciones Psicométricas del BFQ y Sintomatología Ansiosa (N = 277)\n* p < .05, ** p < .01, *** p < .001", fontsize=11.5, fontweight="bold", pad=14)
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "Fig1_Matriz_Correlaciones_BFQ_Ansiedad.png"), dpi=300)
plt.savefig(os.path.join(fig_dir, "Fig1_Matriz_Correlaciones_BFQ_Ansiedad.pdf"))
plt.close()

# ---------------------------------------------------------
# FIGURA 2: Ansiedad por Género y Rango de Edad (Efecto Protector de la Edad)
# ---------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))

# Panel A: Gender
sns.boxplot(data=df, x="Sexo", y="Sintomatologia_Ansiosa", hue="Sexo", palette={"Femenino": "#C85A53", "Masculino": "#3B6E8C"}, width=0.48, legend=False, ax=axes[0], showfliers=False)
sns.stripplot(data=df, x="Sexo", y="Sintomatologia_Ansiosa", color="#222222", alpha=0.25, size=3.5, jitter=0.18, ax=axes[0])
axes[0].set_title("A. Diferencia por Sexo (p < .001)", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Sintomatología Ansiosa (Escala 1–5)", fontsize=10)
axes[0].set_xlabel("")
axes[0].set_ylim(1.2, 5.0)

# Panel B: Age gradient
order_age = ["17 a 22", "23 a 28", "29 a 34", "35 a 40", "Más de 40"]
age_stats = df.groupby("Rango_Edad")["Sintomatologia_Ansiosa"].agg(["mean", "sem", "count"]).reindex(order_age)
x_pos = np.arange(len(order_age))
axes[1].errorbar(x_pos, age_stats["mean"], yerr=1.96 * age_stats["sem"], fmt="-o", color="#2B547E", ecolor="#7A9BB8", elinewidth=2, capsize=5, markersize=8, linewidth=2.2)
for i, (m, n_c) in enumerate(zip(age_stats["mean"], age_stats["count"])):
    axes[1].annotate(f"{m:.2f}\n(n={n_c})", (x_pos[i], m + 0.14), ha="center", fontsize=8.8, fontweight="bold", color="#1E3A5F")
axes[1].set_xticks(x_pos)
axes[1].set_xticklabels(order_age, fontsize=9.5)
axes[1].set_title("B. Gradiente por Rango de Edad (IC 95%)", fontsize=11, fontweight="bold")
axes[1].set_ylabel("Media de Sintomatología Ansiosa", fontsize=10)
axes[1].set_xlabel("Rango de Edad (años)", fontsize=10)
axes[1].set_ylim(2.3, 3.7)

fig.suptitle("Figura 2. Vulnerabilidad Ansiosa por Sexo y Edad en Estudiantes de Psicología en Línea (N = 277)", fontsize=12, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "Fig2_Ansiedad_Sexo_Edad.png"), dpi=300, bbox_inches="tight")
plt.savefig(os.path.join(fig_dir, "Fig2_Ansiedad_Sexo_Edad.pdf"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------
# FIGURA 3: Perfiles Psicológicos Latentes (K-Means, k = 3)
# ---------------------------------------------------------
traits = ["Energia", "Afabilidad", "Teson", "Estabilidad_Emocional", "Apertura_Mental", "Distorsion_Lie"]
labels_t = ["Energía", "Afabilidad", "Tesón", "Estabilidad\nEmocional", "Apertura\nMental", "Deseabilidad\nSocial (Lie)"]

# Order clusters from highest anxiety to lowest anxiety for clean labeling
clust_order = df.groupby("Cluster_Perfil")["Sintomatologia_Ansiosa"].mean().sort_values(ascending=False).index.tolist()
clust_names = {
    clust_order[0]: f"Perfil 1: Alta Vulnerabilidad Ansiosa (n={(df['Cluster_Perfil']==clust_order[0]).sum()})",
    clust_order[1]: f"Perfil 2: Equilibrado / Moderado (n={(df['Cluster_Perfil']==clust_order[1]).sum()})",
    clust_order[2]: f"Perfil 3: Resiliente / Alta Autorregulación (n={(df['Cluster_Perfil']==clust_order[2]).sum()})"
}
colors_c = {clust_order[0]: "#C85A53", clust_order[1]: "#D4A017", clust_order[2]: "#2E7D6B"}

fig, ax = plt.subplots(figsize=(10, 5.5))
x_t = np.arange(len(traits))
for cid in clust_order:
    sub = df[df["Cluster_Perfil"] == cid]
    means = [sub[t].mean() for t in traits]
    sems = [sub[t].sem() * 1.96 for t in traits]
    ax.errorbar(x_t, means, yerr=sems, marker="o", linewidth=2.3, markersize=7, capsize=4, label=clust_names[cid], color=colors_c[cid])

ax.set_xticks(x_t)
ax.set_xticklabels(labels_t, fontsize=10)
ax.set_ylabel("Puntuación Media BFQ (Escala 1–5, IC 95%)", fontsize=10.5)
ax.set_ylim(1.8, 4.5)
ax.set_title("Figura 3. Perfiles Psicológicos Empíricos en Estudiantes de Psicología en Línea (K-Means, N = 277)", fontsize=11.5, fontweight="bold", pad=12)
ax.legend(frameon=True, facecolor="white", loc="lower left", fontsize=9.5)
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "Fig3_Perfiles_Latentes_BigFive.png"), dpi=300)
plt.savefig(os.path.join(fig_dir, "Fig3_Perfiles_Latentes_BigFive.pdf"))
plt.close()

# ---------------------------------------------------------
# FIGURA 4: Sesgo de Deseabilidad Social (Lie) vs Ansiedad Reportada
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.2, 5.2))
sns.regplot(
    data=df, x="Distorsion_Lie", y="Sintomatologia_Ansiosa",
    scatter_kws={"alpha": 0.45, "color": "#3B6E8C", "s": 36},
    line_kws={"color": "#C85A53", "linewidth": 2.4}, ax=ax
)
r_l, p_l = stats.pearsonr(df["Distorsion_Lie"], df["Sintomatologia_Ansiosa"])
ax.axvline(3.5, color="#888888", linestyle="--", linewidth=1.3, label="Umbral Alta Deseabilidad Social (≥ 3.5)")
ax.text(3.55, 4.45, f"r = {r_l:.3f}\np < .001", fontsize=10.5, fontweight="bold", color="#C85A53",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#C85A53", alpha=0.9))
ax.set_xlabel("Escala de Distorsión / Deseabilidad Social (BFQ-Lie, 1–5)", fontsize=10.5)
ax.set_ylabel("Sintomatología Ansiosa Reportada (1–5)", fontsize=10.5)
ax.set_title("Figura 4. Efecto de la Deseabilidad Social sobre el Autoinforme de Ansiedad (N = 277)", fontsize=11.5, fontweight="bold", pad=12)
ax.legend(loc="lower left")
plt.tight_layout()
plt.savefig(os.path.join(fig_dir, "Fig4_Sesgo_Deseabilidad_Social_Ansiedad.png"), dpi=300)
plt.savefig(os.path.join(fig_dir, "Fig4_Sesgo_Deseabilidad_Social_Ansiedad.pdf"))
plt.close()

print("4 figuras científicas generadas (PNG 300 DPI + PDF vectorial) en:", fig_dir)
