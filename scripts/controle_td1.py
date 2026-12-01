"""OUTIL DE CONTRÔLE (pas l'analyse) : recalcule avec pandas les chiffres lus dans les widgets Orange
pour vérifier qu'il n'y a pas d'erreur de recopie dans le compte-rendu.
Lancement : <Python d'Orange> controle_td1.py ../smartcity_residents_90.csv"""
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1], sep=";")
num = ["Age", "Revenu", "Distance_travail_km", "Conso_energie", "Usage_app_ville", "Satisfaction", "Eco_score"]

print("Dimensions :", df.shape)
print("\nValeurs manquantes :\n", df.isna().sum()[lambda s: s > 0].to_string())
print("\nStatistiques (à comparer avec Column Statistics) :")
st = pd.DataFrame({"moyenne": df[num].mean(), "mediane": df[num].median(), "min": df[num].min(),
                   "max": df[num].max(), "CV": df[num].std() / df[num].mean(), "manquants": df[num].isna().sum()})
print(st.round(2).to_string())
print("\nSatisfaction (ordinale) : quartiles", df.Satisfaction.quantile([.25, .5, .75]).tolist())

print("\nPearson / Spearman (lignes incomplètes ignorées) :")
for a, b in [("Conso_energie", "Eco_score"), ("Usage_app_ville", "Eco_score"), ("Usage_app_ville", "Satisfaction")]:
    print(f"  {a} / {b} : Pearson {df[a].corr(df[b]):+.3f} | Spearman {df[a].corr(df[b], method='spearman'):+.3f}")

print("\nCorrélation Usage_app_ville / Eco_score par transport :")
for t, sub in df.groupby("Transport"):
    print(f"  {t:12s} n={len(sub):2d}  r={sub.Usage_app_ville.corr(sub.Eco_score):+.3f}")

print("\nGroupes Quartier x Transport des valeurs manquantes (médiane du groupe, n connus) :")
for _, r in df[df.isna().any(axis=1)].iterrows():
    var = r[r.isna()].index[0]
    g = df[(df.Quartier == r.Quartier) & (df.Transport == r.Transport)][var]
    print(f"  ID {r.ID}: {var} -> {r.Quartier}/{r.Transport} n={g.count()} médiane={g.median()}")

print("\nDésabonnement par quartier :\n", pd.crosstab(df.Quartier, df.Desabonnement_service).to_string())
