"""OUTIL DE CONTRÔLE (pas l'analyse) : recalcule avec pandas les chiffres lus dans les widgets Orange
pour vérifier qu'il n'y a pas d'erreur de recopie dans le compte-rendu.
Lancement depuis le dossier scripts/ :
  <Python d'Orange> controle_td1.py ../smartcity_residents_90.csv ../fil_rouge/vehicules_analyse_conso_co2.csv"""
import sys
import pandas as pd


def bornes_iqr(s):
    q1, q3 = s.quantile([.25, .75])
    return q1, q3, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


# ======================= SmartCity =======================
df = pd.read_csv(sys.argv[1], sep=";")
num = ["Age", "Revenu", "Distance_travail_km", "Conso_energie", "Usage_app_ville", "Satisfaction", "Eco_score"]

print("=== SmartCity ===")
print("Dimensions :", df.shape)
print("\nValeurs manquantes :\n", df.isna().sum()[lambda s: s > 0].to_string())
print("\nStatistiques (à comparer avec Column Statistics) :")
st = pd.DataFrame({"moyenne": df[num].mean(), "mediane": df[num].median(), "min": df[num].min(),
                   "max": df[num].max(), "CV (écart-type de population, comme Orange)": df[num].std(ddof=0) / df[num].mean(),
                   "manquants": df[num].isna().sum()})
print(st.round(2).to_string())
print("\nSatisfaction (ordinale) : quartiles", df.Satisfaction.quantile([.25, .5, .75]).tolist())

print("\nRevenu : effectifs connus par transport (Box Plot ignore les revenus manquants) :")
print(df.groupby("Transport").Revenu.agg(["size", "count"]).to_string())

print("\nDistances atypiques (règle 1,5 x IQR) :")
q1, q3, lo, hi = bornes_iqr(df.Distance_travail_km)
print(f"  ensemble : Q1={q1} Q3={q3} borne haute={hi} -> IDs", df[df.Distance_travail_km > hi].ID.tolist())
nord = df[df.Quartier == "Nord"]
q1, q3, lo, hi = bornes_iqr(nord.Distance_travail_km)
print(f"  Nord     : Q1={q1} Q3={q3} borne haute={hi} -> IDs", nord[nord.Distance_travail_km > hi].ID.tolist())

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

# ======================= Projet CO2 =======================
if len(sys.argv) > 2:
    co = pd.read_csv(sys.argv[2], sep=";", encoding="utf-8-sig", dtype={"cnit": str})
    c = co.co2_mixte
    print("\n=== Projet CO2 ===")
    print("Dimensions :", co.shape, "| valeurs manquantes :", int(co.isna().sum().sum()))
    print("Doublons exacts (12 colonnes) :", int(co.duplicated().sum()))
    print(co[co.duplicated(keep=False)][["cnit", "lib_mrq_doss", "lib_mod_doss"]].to_string())
    print(f"cnit : {co.cnit.nunique()} codes distincts pour {len(co)} lignes ; "
          f"{int(co.cnit.duplicated(keep=False).sum())} lignes partagent leur code avec une autre")
    print("Codes de boîte :", co.typ_boite_nb_rapp.value_counts().sort_index().to_dict())
    print("Effectifs par énergie :", co.energ.value_counts().to_dict())
    print(f"CO2 : moyenne {c.mean():.2f} | médiane {c.median()} | min {c.min()} | max {c.max()}")
    q1, q3, lo, hi = bornes_iqr(c)
    atyp = co[(c < lo) | (c > hi)]
    print(f"Atypiques hors [{lo}, {hi}] : {len(atyp)} (bas {int((c < lo).sum())}, haut {int((c > hi).sum())})")
    print("  par énergie :", atyp.energ.value_counts().to_dict())
    print("  bas :", co[c < lo][["lib_mrq_doss", "lib_mod_doss", "energ", "co2_mixte"]].drop_duplicates("lib_mod_doss").values.tolist())
    haut = co[c > hi]
    print("  haut, marques principales :", haut.lib_mrq_doss.value_counts().head(4).to_dict(),
          "| puissance médiane :", haut.puiss_max.median(), "kW")
    for a in ["puiss_max", "masse_ordma_min", "conso_mixte", "puiss_admin"]:
        print(f"Pearson co2_mixte / {a} : {c.corr(co[a]):+.3f}")
    print(f"Pearson puiss_max / masse_ordma_min : {co.puiss_max.corr(co.masse_ordma_min):+.3f}")
