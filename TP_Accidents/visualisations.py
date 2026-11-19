"""
TP Cartographie des accidents corporels - Paris, 2025
Construit les figures du compte rendu à partir des fichiers agrégés de data/
(produits par preparation_donnees.py).

Usage : python visualisations.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
import pandas as pd

ICI = Path(__file__).parent
DATA = ICI / "data"
FIG = ICI / "figures"
FIG.mkdir(exist_ok=True)

# --- Paramètres graphiques communs (règle 10 : pas de chartjunk) -------------
BLEU = "#256abf"          # couleur unique pour les quantités
ACCENT = "#e4572e"        # couleur d'accent réservée à ce qui doit ressortir
GRIS = "#9a9a9a"
TEXTE = "#2b2b2b"
SEQ = mcolors.LinearSegmentedColormap.from_list(
    "bleus", ["#e8f1fc", "#9ec5f4", "#3987e5", "#1c5cab", "#0d366b"])

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#bdbdbd",
    "axes.labelcolor": TEXTE,
    "xtick.color": "#555555",
    "ytick.color": "#555555",
    "figure.dpi": 110,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
})

LAT0, LON0, DLAT, DLON = 48.810, 2.220, 0.0036, 0.0054
COSLAT = np.cos(np.radians(48.86))  # correction de l'aspect (degrés -> km)


def source(ax, texte="Source : ONISR, base BAAC 2025 (data.gouv.fr) – Paris (75), 3 681 accidents corporels", dy=-0.02):
    ax.annotate(texte, xy=(0, dy), xycoords="axes fraction", va="top",
                fontsize=8.5, color="#777777")


# ============================================================================
# Figure 1 : carte de densité des accidents (binning carré ~400 m)
# ============================================================================
def carte():
    g = pd.read_csv(DATA / "grille_paris_2025.csv")
    arr = pd.read_csv(DATA / "arrondissements_2025.csv")
    mort = pd.read_csv(DATA / "accidents_mortels_2025.csv")

    nr, nc = 27, 48
    z = np.full((nr, nc), np.nan)
    z[g.ligne, g.colonne] = g.nb_accidents

    fig, ax = plt.subplots(figsize=(11, 7.6))
    extent = [LON0, LON0 + nc * DLON, LAT0, LAT0 + nr * DLAT]
    im = ax.imshow(z, origin="lower", extent=extent, cmap=SEQ,
                   vmin=1, vmax=25, interpolation="nearest")
    ax.set_aspect(1 / COSLAT)

    # Accidents mortels : accent unique, anneau blanc pour rester lisible
    ax.scatter(mort.lon, mort.lat, s=46, color=ACCENT, edgecolor="white",
               linewidth=1.3, zorder=3)

    # Étiquetage direct des arrondissements (règle 9)
    for _, r in arr.iterrows():
        n = int(r.arrondissement)
        lab = "1er" if n == 1 else f"{n}e"
        ax.text(r.lon_moy, r.lat_moy, lab, ha="center", va="center", fontsize=9,
                color=TEXTE, fontweight="bold", zorder=2,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))

    # Échelle 2 km au lieu d'axes en degrés (règles 7 et 10)
    km = 1 / (111.32 * COSLAT)
    x0, y0 = 2.235, 48.818
    ax.plot([x0, x0 + 2 * km], [y0, y0], color=TEXTE, lw=2)
    ax.text(x0 + km, y0 + 0.0015, "2 km", ha="center", fontsize=9, color=TEXTE)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlim(2.222, 2.478); ax.set_ylim(48.811, 48.905)

    cb = fig.colorbar(im, ax=ax, shrink=0.55, pad=0.01, ticks=[1, 5, 10, 15, 20, 25])
    cb.ax.set_yticklabels(["1", "5", "10", "15", "20", "25 et +"])
    cb.set_label("Accidents par carré de ~400 m", color=TEXTE)
    cb.outline.set_visible(False)

    ax.scatter([], [], s=46, color=ACCENT, edgecolor="white", label="Accident mortel (32)")
    ax.legend(loc="upper left", frameon=False, fontsize=10, bbox_to_anchor=(0.0, 1.0))

    ax.set_title("Les accidents se concentrent au centre et le long des grands axes ;\n"
                 "les accidents mortels sont dispersés, avec un maximum dans le 16e (8 tués)", pad=12)
    source(ax)
    fig.savefig(FIG / "1_carte_densite_paris_2025.png")
    plt.close(fig)


# ============================================================================
# Figure 2 : accidents par heure selon la luminosité (lignes, étiquetage direct)
# ============================================================================
def heure_luminosite():
    d = pd.read_csv(DATA / "heure_luminosite_2025.csv")
    # Règle 11 : 5 modalités -> 3 groupes
    series = {
        "Plein jour": d.plein_jour,
        "Aube / crépuscule": d.crepuscule_aube,
        "Nuit": d.nuit_sans_eclairage + d.nuit_eclairage_eteint + d.nuit_eclairage_allume,
    }
    couleurs = {"Plein jour": BLEU, "Aube / crépuscule": GRIS, "Nuit": "#0d366b"}

    fig, ax = plt.subplots(figsize=(10, 5.2))
    for nom, s in series.items():
        ax.plot(d.heure, s, color=couleurs[nom], lw=2.2,
                marker="o", ms=4 if nom != "Aube / crépuscule" else 3)
    # étiquettes au contact des courbes, pas de légende détachée
    ax.text(11.2, 232, "Plein jour", color=BLEU, fontweight="bold")
    ax.text(22.3, 124, "Nuit", color="#0d366b", fontweight="bold")
    ax.text(16.6, 40, "Aube /\ncrépuscule", color="#6f6f6f", fontweight="bold", fontsize=10)
    ax.annotate("Pointe du matin : 280 accidents\nentre 9 h et 10 h",
                xy=(9, 280), xytext=(1.2, 255), fontsize=9.5, color=TEXTE,
                arrowprops=dict(arrowstyle="-", color="#999999"))

    ax.set_xticks(range(0, 24, 3))
    ax.set_xticklabels([f"{h} h" for h in range(0, 24, 3)])   # règle 15
    ax.set_xlim(-0.5, 23.8); ax.set_ylim(0, 300)
    ax.set_ylabel("Nombre d'accidents (année 2025)")
    ax.grid(axis="y", color="#ececec"); ax.set_axisbelow(True)
    ax.set_title("Le jour concentre les volumes, mais près d'un accident sur trois a lieu de nuit\n"
                 "(1 064 sur 3 681), surtout entre 18 h et 2 h", pad=10)
    source(ax, dy=-0.1)
    fig.savefig(FIG / "2_heure_luminosite.png")
    plt.close(fig)


# ============================================================================
# Figure 3 : heatmap jour de la semaine x heure
# ============================================================================
def heatmap_jour_heure():
    d = pd.read_csv(DATA / "jour_heure_2025.csv").set_index("jour_semaine")
    ordre = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
    d = d.loc[ordre]

    fig, ax = plt.subplots(figsize=(11, 3.9))
    im = ax.imshow(d.values, cmap=SEQ, aspect="auto", vmin=0, vmax=62)
    ax.set_yticks(range(7)); ax.set_yticklabels([j.capitalize() for j in ordre])
    ax.set_xticks(range(0, 24, 3)); ax.set_xticklabels([f"{h} h" for h in range(0, 24, 3)])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    # séparation semaine / week-end
    ax.axhline(4.5, color="white", lw=3)
    cb = fig.colorbar(im, ax=ax, pad=0.01, shrink=0.9)
    cb.set_label("Accidents", color=TEXTE); cb.outline.set_visible(False)
    ax.set_title("En semaine, le pic est à 9 h (trajets domicile-travail) ;\n"
                 "le week-end, les accidents glissent vers l'après-midi et la nuit", pad=10)
    source(ax, dy=-0.12)
    fig.savefig(FIG / "3_heatmap_jour_heure.png")
    plt.close(fig)


# ============================================================================
# Figure 4 : part d'accidents graves selon la luminosité
# ============================================================================
def gravite_luminosite():
    d = pd.read_csv(DATA / "luminosite_gravite_2025.csv")
    groupe = {1: "Plein jour", 2: "Aube / crépuscule", 3: "Nuit", 4: "Nuit", 5: "Nuit"}
    d["groupe"] = d.lum.map(groupe)
    t = d.groupby("groupe").apply(
        lambda x: pd.Series({
            "total": x.nb_accidents.sum(),
            "graves": x.loc[x.gravite_max.isin(["hospitalise", "tue"]), "nb_accidents"].sum(),
            "mortels": x.loc[x.gravite_max == "tue", "nb_accidents"].sum()}),
        include_groups=False)
    t["part_graves"] = 100 * t.graves / t.total
    t["part_mortels"] = 100 * t.mortels / t.total
    t = t.loc[["Plein jour", "Aube / crépuscule", "Nuit"]]   # ordre sémantique (règle 12)

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
    panneaux = [("part_graves", "graves", "Accidents graves (hospitalisé ou tué)", 14),
                ("part_mortels", "mortels", "Accidents mortels", 1.6)]
    for ax, (col, n, titre, xmax) in zip(axes, panneaux):
        couleurs = [ACCENT if (g == "Nuit" and col == "part_mortels") else "#b9c9dd" for g in t.index]
        ax.barh(t.index, t[col], color=couleurs, height=0.55)
        for i, (g, r) in enumerate(t.iterrows()):
            ax.text(r[col] + xmax * 0.015, i, f"{r[col]:.1f} %  ({int(r[n])} / {int(r.total)})".replace(".", ","),
                    va="center", fontsize=9.5, color=TEXTE)          # règle 14
        ax.set_xlim(0, xmax * 1.45); ax.set_xticks([])
        ax.spines["bottom"].set_visible(False); ax.tick_params(axis="y", length=0)
        ax.set_title(titre, fontsize=11, fontweight="normal", color="#555555")
        ax.invert_yaxis()
    fig.suptitle("La part d'accidents graves varie peu avec la lumière,\n"
                 "mais la part d'accidents mortels est 1,7 fois plus forte la nuit",
                 x=0.02, ha="left", fontsize=14, fontweight="bold", y=1.08)
    source(axes[0], "Source : ONISR, BAAC 2025 – Paris. Petits effectifs pour les mortels (32 au total) : à lire avec prudence.")
    fig.savefig(FIG / "4_gravite_luminosite.png")
    plt.close(fig)
    return t


# ============================================================================
# Figure 5 : avant / après sur un même graphique (accidents par arrondissement)
# ============================================================================
def avant_apres():
    a = pd.read_csv(DATA / "arrondissements_2025.csv")
    a["taux_graves"] = 100 * a.nb_graves / a.nb_accidents

    _apres(a.copy())
    # ---- AVANT : ce qu'il ne faut pas faire
    with plt.rc_context(plt.rcParamsDefault):
        _avant(a)

def _avant(a):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    cols = plt.cm.jet(np.linspace(0, 1, 20))
    ax.bar([f"Arrondissement {i}" for i in a.arrondissement], a.taux_graves,
           color=cols, edgecolor="black", linewidth=1.5)
    ax.set_xticks(range(20))
    ax.set_xticklabels([f"Arrondissement {i}" for i in a.arrondissement], rotation=60, fontsize=7)
    ax.set_yticks(np.linspace(0, a.taux_graves.max(), 13))
    ax.set_yticklabels([f"{v:.4f}" for v in np.linspace(0, a.taux_graves.max(), 13)], fontsize=7)
    ax.grid(True, color="#888888", linestyle="-", linewidth=0.8)
    ax.set_title("Taux", loc="center")
    fig.savefig(FIG / "5a_arrondissements_avant.png", bbox_inches="tight")
    plt.close(fig)


def _apres(a):
    a = a.sort_values("taux_graves")
    fig, ax = plt.subplots(figsize=(9, 6.2))
    moy = 100 * a.nb_graves.sum() / a.nb_accidents.sum()
    couleurs = [ACCENT if t >= 15 else "#b9c9dd" for t in a.taux_graves]
    lab = ["1er" if i == 1 else f"{i}e" for i in a.arrondissement]
    ax.barh(lab, a.taux_graves, color=couleurs, height=0.7)
    for i, (t, n) in enumerate(zip(a.taux_graves, a.nb_accidents)):
        ax.text(t + 0.3, i, f"{t:.0f} %", va="center", fontsize=9.5, color=TEXTE)
    ax.axvline(moy, color="#555555", lw=1, ls="--")
    ax.text(moy + 0.3, -1.05, f"Moyenne Paris : {moy:.0f} %", fontsize=9, color="#555555")
    ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.set_ylim(-1.6, 19.6)
    ax.set_title("Dans les 3e, 4e, 7e et 8e, près d'un accident sur cinq\n"
                 "fait au moins un hospitalisé ou un tué, deux fois la moyenne", pad=10)
    source(ax, "Part des accidents avec au moins un hospitalisé ou un tué – BAAC 2025, Paris")
    fig.savefig(FIG / "5b_arrondissements_apres.png")
    plt.close(fig)


if __name__ == "__main__":
    carte()
    heure_luminosite()
    heatmap_jour_heure()
    print(gravite_luminosite())
    avant_apres()
    print("Figures écrites dans", FIG)
