# Big Five Personality Traits, Social Desirability Bias, and Anxiety Symptomatology in Native Online Higher Education Students (UTN Ecuador, $N = 277$)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24615509.svg)](https://doi.org/10.5281/zenodo.24615509)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Open Science](https://img.shields.io/badge/Open_Science-Reproducible_Suite-2E7D6B.svg)]()
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg)]()

**Author:** Jaime Alexander Imbaquingo Castro (**Alexander Imbaquingo**)  
**Affiliation:** Universidad Técnica del Norte (UTN) / FLACSO Ecuador  
**Portfolio:** [alexandericastro.github.io](https://alexandericastro.github.io/)

---

## Overview

This repository contains the complete **Open Science replication suite, fully anonymized psychometric dataset ($N = 277$), statistical scripts, high-resolution figures (300 DPI), and APA 7th preprint manuscript** investigating how Big Five personality traits and facets (*Big Five Questionnaire*, 132 items), social desirability bias (*Lie* scale), and sociodemographic factors predict anxiety symptomatology among **native online psychology undergraduates** in Ecuador (collected January 2022).

---

## Key Empirical Findings ($N = 277$)

1. **Psychometric Rigor:** All 6 BFQ scales exceeded international reliability thresholds ($\alpha = 0.700$–$0.913$; McDonald's $\omega = 0.773$–$0.925$; Anxiety/Emotional Control $\alpha = 0.867, \omega = 0.893$; $\text{KMO} = 0.797$, Bartlett $p < .0001$).
2. **Full Bootstrap Mediation of Age (5,000 resamples):** Older online students report significantly lower anxiety, but **59.9% of this protective effect is fully mediated** through **Conscientiousness** ($ab = -0.0398$, 95% CI $[-0.0739, -0.0129]$) and **Energy** ($ab = -0.0307$, 95% CI $[-0.0562, -0.0106]$); the direct effect of age becomes non-significant ($p = .148$).
3. **Perseverance vs. Scrupulousness ($R^2 = 44.7\%, \text{Adj. } R^2 = 42.4\%$):** Facet-level modeling reveals that **Perseverance** ($\beta = -0.416, p < .0001$) and **Dynamism** ($\beta = -0.158, p = .015$) are the sole independent protective traits, while **Scrupulousness/Order** ($p = .160$), Dominance, Agreeableness, and Openness do not independently buffer anxiety.
4. **Persistent Gender Disparity ($d = 0.504$):** Female students ($70.8\%$) exhibit significantly higher anxiety ($p = .0001$) even after controlling for all personality traits and social desirability ($\beta = +0.198, p < .0001$).
5. **Social Desirability Bias (*Lie*):** Controlling for *Lie* increases explained variance to $R^2 = 39.7\%$ ($\beta = -0.296, p < .0001$), proving substantial self-report attenuation among psychology undergraduates.
6. **OLS Diagnostics:** Residuals satisfy strict normality (Shapiro-Wilk $W = 0.9960, p = .701$) with zero multicollinearity ($\text{VIF} = 1.02$–$1.93$).

---

## Repository Structure

```text
utn-bfq-anxiety-study/
├── PREPRINT_UTN_BFQ_ANSIEDAD_2026.md    # Full APA 7th scientific manuscript (Markdown)
├── PREPRINT_UTN_BFQ_ANSIEDAD_2026.pdf   # Publication-ready PDF for PsyArXiv / Zenodo
├── CITATION.cff                         # One-click APA 7th & BibTeX citation metadata
├── LICENSE                              # CC-BY 4.0 Open Data & Code License
├── requirements.txt                     # Python dependencies
├── data/
│   └── utn_bfq_anxiety_anonymized_N277.csv  # 100% anonymized matrix (IDs EST_001..EST_277, 0 PII)
├── figures/                             # 300 DPI PNG + Vector PDF figures
│   ├── Fig1_Matriz_Correlaciones_BFQ_Ansiedad.png / .pdf
│   ├── Fig2_Ansiedad_Sexo_Edad.png / .pdf
│   ├── Fig3_Perfiles_Latentes_BigFive.png / .pdf
│   └── Fig4_Sesgo_Deseabilidad_Social_Ansiedad.png / .pdf
└── scripts/
    ├── deep_bfq_analysis.py             # BFQ 132-item scoring, OLS, K-Means, anonymization
    ├── advanced_criteria_utn.py         # Bootstrap mediation (5,000), Omega, VIF, KMO, facets
    └── generate_figures_utn.py          # 300 DPI publication figure generator
```

---

## Ethical Governance & Privacy

All institutional emails, names, and raw timestamps were permanently stripped prior to publication. Records are indexed exclusively via non-reversible anonymous identifiers (`EST_001` to `EST_277`). One author test submission was removed prior to analysis.

---

## How to Cite

Use GitHub's **"Cite this repository"** button on the right sidebar, or cite in APA 7th format:

> Imbaquingo Castro, J. A. (2026). *Rasgos de Personalidad (Big Five), Mediación de la Edad, Sesgo de Deseabilidad Social y Sintomatología Ansiosa en Estudiantes Nativos de Educación Superior en Línea: Un Estudio Empírico Mixto (N = 277)*. Open Science Replication Suite. https://github.com/alexandericastro/utn-bfq-anxiety-study
