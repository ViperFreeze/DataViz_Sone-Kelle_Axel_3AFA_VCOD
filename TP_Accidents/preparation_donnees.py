"""
TP Cartographie des accidents corporels - préparation des données
Télécharge les fichiers BAAC 2025 (caractéristiques + usagers) sur data.gouv.fr,
les nettoie, filtre Paris (département 75) et produit les fichiers agrégés de data/.

Usage : python preparation_donnees.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = ("https://static.data.gouv.fr/resources/bases-de-donnees-annuelles-des-accidents-"
        "corporels-de-la-circulation-routiere-annees-de-2005-a-2025/")
URL_CARACT = BASE + "20261030-141517/caract-2025.csv"
URL_USAGERS = BASE + "20261030-141441/usagers-2025.csv"

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)

# Grille de binning (~400 m x ~400 m à la latitude de Paris)
LAT0, LON0, DLAT, DLON, NR, NC = 48.810, 2.220, 0.0036, 0.0054, 27, 48

# ---------------------------------------------------------------------------
# 1. Chargement : séparateur ';', tout en texte pour garder les zéros ("75", "08")
# ---------------------------------------------------------------------------
caract = pd.read_csv(URL_CARACT, sep=";", dtype=str)
usagers = pd.read_csv(URL_USAGERS, sep=";", dtype=str, usecols=["Num_Acc", "grav"])
print("Caractéristiques :", caract.shape, "| Usagers :", usagers.shape)

# ---------------------------------------------------------------------------
# 2. Nettoyage
# ---------------------------------------------------------------------------
caract = caract.apply(lambda c: c.str.strip())
# coordonnées au format français "48,87054" -> float
for col in ["lat", "long"]:
    caract[col] = pd.to_numeric(caract[col].str.replace(",", "."), errors="coerce")
caract["heure"] = caract["hrmn"].str[:2].astype(int)
caract["date"] = pd.to_datetime(dict(year=caract.an.astype(int), month=caract.mois.astype(int),
                                     day=caract.jour.astype(int)))
caract["jour_semaine"] = caract.date.dt.dayofweek  # 0 = lundi
for col in ["lum", "atm", "int", "col", "agg"]:
    caract[col] = pd.to_numeric(caract[col], errors="coerce")

# Gravité maximale par accident (codes BAAC : 1 indemne, 2 tué, 3 hospitalisé, 4 blessé léger)
rang = {"1": 1, "4": 2, "3": 3, "2": 4}
usagers["rang"] = usagers.grav.str.strip().map(rang)
grav = usagers.groupby("Num_Acc").rang.max()
caract["grav_max"] = caract.Num_Acc.map(grav)

# Filtre géographique : Paris
paris = caract[caract.dep == "75"].copy()
print("Accidents à Paris :", len(paris))
print("Coordonnées manquantes :", paris[["lat", "long"]].isna().any(axis=1).sum())
hors = ~paris.lat.between(48.80, 48.91) | ~paris.long.between(2.22, 2.48)
print("Coordonnées hors de Paris :", hors.sum())
paris = paris[~hors & paris.lat.notna()]

# ---------------------------------------------------------------------------
# 3. Agrégats utilisés par visualisations.py
# ---------------------------------------------------------------------------
paris["ligne"] = ((paris.lat - LAT0) // DLAT).astype(int)
paris["colonne"] = ((paris.long - LON0) // DLON).astype(int)
g = paris.groupby(["ligne", "colonne"]).size().rename("nb_accidents").reset_index()
g["lat_centre"] = (LAT0 + (g.ligne + .5) * DLAT).round(5)
g["lon_centre"] = (LON0 + (g.colonne + .5) * DLON).round(5)
g[["ligne", "colonne", "lat_centre", "lon_centre", "nb_accidents"]].to_csv(
    DATA / "grille_paris_2025.csv", index=False)

paris["arrondissement"] = paris.com.astype(int) - 75100
arr = paris.groupby("arrondissement").agg(
    nb_accidents=("Num_Acc", "size"),
    nb_graves=("grav_max", lambda s: (s >= 3).sum()),
    nb_mortels=("grav_max", lambda s: (s == 4).sum()),
    lat_moy=("lat", "mean"), lon_moy=("long", "mean")).round(4)
arr.to_csv(DATA / "arrondissements_2025.csv")

paris.loc[paris.grav_max == 4, ["lat", "long"]].round(4).rename(columns={"long": "lon"}).to_csv(
    DATA / "accidents_mortels_2025.csv", index=False)

noms_lum = {1: "plein_jour", 2: "crepuscule_aube", 3: "nuit_sans_eclairage",
            4: "nuit_eclairage_eteint", 5: "nuit_eclairage_allume"}
hl = pd.crosstab(paris.heure, paris.lum).reindex(index=range(24), columns=range(1, 6), fill_value=0)
hl.columns = [noms_lum[c] for c in hl.columns]
hl.to_csv(DATA / "heure_luminosite_2025.csv")

noms_j = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
jh = pd.crosstab(paris.jour_semaine, paris.heure).reindex(columns=range(24), fill_value=0)
jh.index = [noms_j[i] for i in jh.index]
jh.columns = [f"h{h}" for h in jh.columns]
jh.rename_axis("jour_semaine").to_csv(DATA / "jour_heure_2025.csv")

noms_g = {2: "blesse_leger", 3: "hospitalise", 4: "tue"}
lg = paris[paris.grav_max >= 2].groupby(["lum", "grav_max"]).size().rename("nb_accidents").reset_index()
lg["gravite_max"] = lg.grav_max.map(noms_g)
lg[["lum", "gravite_max", "nb_accidents"]].to_csv(DATA / "luminosite_gravite_2025.csv", index=False)

paris.mois.astype(int).value_counts().sort_index().rename_axis("mois").rename("nb_accidents").to_csv(
    DATA / "mois_2025.csv")
print("Fichiers agrégés écrits dans", DATA)
