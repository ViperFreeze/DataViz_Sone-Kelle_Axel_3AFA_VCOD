"""Chargement et nettoyage des données de fréquentation des Musées de France.

Source : Ministère de la Culture, « Fréquentation des Musées de France »
https://www.data.gouv.fr/datasets/frequentation-des-musees-de-france-1
"""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "frequentation-musees-de-france.csv"
URL_SOURCE = (
    "https://ministere-culture.s3.sbg.io.cloud.ovh.net/"
    "FREQ_MUSEES/ENTREES_ET_CATEGORIES_DE_PUBLIC.csv"
)

NUM_COLS = [
    "total", "payant", "gratuit", "individuel", "scolaires",
    "groupes_hors_scolaires", "moins_18_ans_hors_scolaires", "_18_25_ans",
]

ANNEE_REF = 2019  # dernière année « normale » avant la crise sanitaire


def charger(path: Path = DATA_PATH) -> pd.DataFrame:
    """Lit le CSV brut (séparateur « ; ») et renvoie un DataFrame propre."""
    df = pd.read_csv(path, sep=";", dtype=str)
    for c in NUM_COLS + ["annee"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["annee"] = df["annee"].astype(int)

    # 2 doublons (même musée, même année) dans le fichier source
    df = df.drop_duplicates(["IDPatrimostat", "annee"])

    df["nom_du_musee"] = df["nom_du_musee"].fillna("(nom inconnu)")
    df["ville"] = df["ville"].str.title()
    # Un libellé unique par musée (nom le plus récent + ville) ; si deux musées
    # partagent ce libellé, on ajoute l'identifiant Patrimostat.
    recent = df.sort_values("annee").groupby("IDPatrimostat").last()
    lib = recent["nom_du_musee"] + " — " + recent["ville"]
    doublon = lib.duplicated(keep=False)
    lib[doublon] = lib[doublon] + " (" + lib[doublon].index + ")"
    df["libelle"] = df["IDPatrimostat"].map(lib)

    # Fréquentation nulle = musée fermé ou fréquentation déclarée avec un autre
    # musée (colonne lien_avec). On la garde pour les sommes (elle vaut 0) mais on
    # l'exclut des distributions et des médianes, où elle fausserait la lecture.
    df["declare"] = df["total"].fillna(0) > 0
    return df


def panel_constant(df: pd.DataFrame) -> pd.Index:
    """Musées présents les 11 années, avec une fréquentation > 0 en 2019 et 2024.

    Le nombre de musées déclarants varie de 1 040 à 1 170 selon les années : comparer
    des totaux bruts mélangerait l'évolution réelle et l'évolution de l'échantillon.
    Le panel constant neutralise cet effet de composition.
    """
    annees = df["annee"].nunique()
    w = df.pivot(index="IDPatrimostat", columns="annee", values="total")
    der = df["annee"].max()
    ok = (w.notna().sum(axis=1) == annees) & (w[ANNEE_REF] > 0) & (w[der] > 0)
    return w.index[ok]


def ruptures_de_serie(df: pd.DataFrame, panel, seuil: float = 4.0) -> set:
    """Musées du panel dont la série n'est pas comparable d'une année à l'autre.

    Hors années COVID (2020-2021), on signale un musée si :
    - il a déclaré 0 entrée une année (fermeture pour travaux, entrées comptées
      avec un autre musée) ;
    - ou si son année la plus forte dépasse `seuil` fois son année la plus faible.

    Exemple typique : à partir de 2022, le Muséum national d'histoire naturelle
    (Paris) déclare une fréquentation cumulée pour plusieurs de ses galeries, qui
    étaient comptées séparément auparavant. Sa « hausse » de +1,3 million
    d'entrées est un changement de mode de déclaration, pas un afflux de visiteurs.
    """
    w = df[df["IDPatrimostat"].isin(panel)].pivot(index="IDPatrimostat", columns="annee", values="total")
    hors_covid = w.drop(columns=[c for c in (2020, 2021) if c in w.columns])
    mini, maxi = hors_covid.min(axis=1), hors_covid.max(axis=1)
    rupture = (mini <= 0) | (maxi / mini.where(mini > 0) > seuil)
    return set(w.index[rupture])
