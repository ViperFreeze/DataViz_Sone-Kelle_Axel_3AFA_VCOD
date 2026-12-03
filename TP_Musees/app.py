"""Tableau de bord — Fréquentation des Musées de France (2014-2024).

Question : comment la fréquentation des musées a-t-elle évolué et quelles
différences observe-t-on entre les établissements ?

Lancement : streamlit run app.py
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data_prep import ANNEE_REF, charger, panel_constant, ruptures_de_serie

st.set_page_config(page_title="Fréquentation des musées de France", page_icon="🏛️", layout="wide")

# --------------------------------------------------------------------------- #
# Palette (validée daltonisme) — règles 19, 24 et 25
# --------------------------------------------------------------------------- #
CATEGORIELLE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
BLEU, ROUGE, GRIS = "#257de0", "#ec4647", "#b9b9b9"
GRIS_NEUTRE = "#efefef"
# Divergente : rouge (baisse) -> gris neutre (= référence) -> bleu (hausse)
DIVERGENTE = [[0, "#b3261e"], [0.25, "#ec8a8a"], [0.5, GRIS_NEUTRE], [0.75, "#84b9f3"], [1, "#1757ac"]]
# Séquentielle mono-teinte (clair -> foncé)
SEQUENTIELLE = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]

# Règle 22 : un seul rapport hauteur/largeur pour toutes les séries temporelles
H_SERIE = 380
FMT_FR = dict(separators=", ")  # virgule décimale, espace pour les milliers


def mise_en_page(fig, titre=None, hauteur=H_SERIE, **kw):
    fig.update_layout(
        template="plotly_white", height=hauteur, title=titre,
        margin=dict(l=10, r=10, t=50 if titre else 20, b=10),
        font=dict(size=13), hoverlabel=dict(bgcolor="white"), **FMT_FR, **kw,
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#ececec", zerolinecolor="#9c9c9c")
    return fig


def fmt(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", "\u202f").replace(".", ",")


def pct(x, dec=0, signe=False):
    """Pourcentage à la française : « +7,5 % »."""
    v = f"{x * 100:{'+' if signe else ''}.{dec}f}".replace(".", ",")
    return f"{v} %"


# --------------------------------------------------------------------------- #
# Données
# --------------------------------------------------------------------------- #
@st.cache_data
def donnees():
    df = charger()
    panel = set(panel_constant(df))
    return df, panel, ruptures_de_serie(df, panel)


df_all, PANEL_BRUT, RUPTURES = donnees()
ANNEES = sorted(df_all["annee"].unique())
DER = ANNEES[-1]

# --------------------------------------------------------------------------- #
# Barre latérale : filtres
# --------------------------------------------------------------------------- #
st.sidebar.header("Filtres")
perimetre = st.sidebar.radio(
    "Périmètre",
    ["Panel constant (recommandé)", "Tous les musées déclarants"],
    help=(
        "Le nombre de musées qui déclarent leur fréquentation varie de 1 040 à 1 170 "
        "selon les années. Le panel constant ne garde que les "
        f"{len(PANEL_BRUT)} musées présents les {len(ANNEES)} années : les évolutions "
        "reflètent alors la fréquentation, pas l'échantillon."
    ),
)
exclure = st.sidebar.checkbox(
    "Exclure les ruptures de série", value=True,
    help=(
        f"{len(RUPTURES)} musées du panel ont une série non comparable : fermeture pour travaux "
        "(0 entrée une année hors COVID) ou changement de mode de déclaration (ex. le Muséum "
        "national d'histoire naturelle déclare depuis 2022 un total cumulé pour plusieurs galeries)."
    ),
)
PANEL = PANEL_BRUT - RUPTURES if exclure else PANEL_BRUT
regions = sorted(df_all["region"].unique())
choix_regions = st.sidebar.multiselect("Régions", regions, placeholder="Toutes les régions")

df = df_all[df_all["IDPatrimostat"].isin(PANEL)] if perimetre.startswith("Panel") else df_all
if choix_regions:
    df = df[df["region"].isin(choix_regions)]

st.sidebar.caption(
    "Source : Ministère de la Culture — *Fréquentation des Musées de France*, "
    "data.gouv.fr (licence ouverte). Données 2014-2024."
)

# --------------------------------------------------------------------------- #
# En-tête et indicateurs clés
# --------------------------------------------------------------------------- #
st.title("🏛️ Fréquentation des Musées de France, 2014-2024")
st.markdown(
    "**Question :** comment la fréquentation des musées a-t-elle évolué, et quelles "
    "différences observe-t-on entre les établissements ?"
)

nat = df.groupby("annee")[["total", "payant", "gratuit"]].sum()
nb_musees = df[df["declare"]].groupby("annee")["IDPatrimostat"].nunique()

if nat.empty or nat.loc[ANNEE_REF, "total"] == 0:
    st.warning("Aucune donnée pour cette sélection.")
    st.stop()

var_ref = nat.loc[DER, "total"] / nat.loc[ANNEE_REF, "total"] - 1
creux = nat["total"].idxmin()
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Entrées {DER}", f"{fmt(nat.loc[DER, 'total'] / 1e6, 1)} M")
c2.metric(f"Évolution {DER} / {ANNEE_REF}", pct(var_ref, 1, True))
c3.metric(f"Point bas ({creux})", pct(nat.loc[creux, 'total'] / nat.loc[ANNEE_REF, 'total'] - 1, 0, True))
c4.metric(f"Musées déclarants {DER}", fmt(nb_musees.get(DER, 0)))

onglets = st.tabs([
    "📈 Évolution", "🗺️ Territoires", "🏛️ Établissements",
    "🔍 Comparer des musées", "✅ Méthode & intégrité",
])

# =========================================================================== #
# 1. ÉVOLUTION NATIONALE
# =========================================================================== #
with onglets[0]:
    mode = st.radio("Échelle", ["Entrées (millions)", f"Indice base 100 = {ANNEE_REF}"],
                    horizontal=True, key="mode_evol")
    serie = nat["total"] / 1e6 if mode.startswith("Entrées") else nat["total"] / nat.loc[ANNEE_REF, "total"] * 100

    # Règle 18 : série temporelle -> courbe
    fig = go.Figure(go.Scatter(
        x=serie.index, y=serie.values, mode="lines+markers",
        line=dict(color=BLEU, width=2.5), marker=dict(size=8),
        hovertemplate="%{x} : %{y:.1f}<extra></extra>",
    ))
    fig.add_vrect(x0=2019.5, x1=2021.5, fillcolor="#9c9c9c", opacity=0.12, line_width=0,
                  annotation_text="Fermetures COVID-19", annotation_position="top left")
    if not mode.startswith("Entrées"):
        fig.add_hline(y=100, line_dash="dot", line_color="#666",
                      annotation_text=f"niveau {ANNEE_REF}", annotation_position="bottom right")
    # Règle 17 : axe à partir de zéro pour ne pas dramatiser les variations
    fig.update_yaxes(rangemode="tozero", title="Millions d'entrées" if mode.startswith("Entrées") else "Indice")
    fig.update_xaxes(dtick=1, title=None)
    st.plotly_chart(mise_en_page(fig, "Fréquentation totale"), width="stretch")

    col_a, col_b = st.columns(2)
    with col_a:
        # Règle 21 : aires empilées ancrées sur zéro
        long = (nat[["payant", "gratuit"]] / 1e6).reset_index().melt("annee", var_name="Type", value_name="M")
        long["Type"] = long["Type"].map({"payant": "Entrées payantes", "gratuit": "Entrées gratuites"})
        fig = px.area(long, x="annee", y="M", color="Type",
                      color_discrete_map={"Entrées payantes": BLEU, "Entrées gratuites": "#f47230"})
        fig.update_traces(hovertemplate="%{y:.1f} M<extra></extra>", line_width=1.5)
        fig.update_yaxes(rangemode="tozero", title="Millions d'entrées")
        fig.update_xaxes(dtick=2, title=None)
        st.plotly_chart(mise_en_page(fig, "Entrées payantes et gratuites", hovermode="x unified",
                                     legend=dict(orientation="h", y=-0.15, title=None)),
                        width="stretch")
    with col_b:
        # Règle 20 : la part gratuite a son propre graphique, pas un 2e axe
        part = nat["gratuit"] / nat["total"] * 100
        fig = go.Figure(go.Scatter(x=part.index, y=part.values, mode="lines+markers",
                                   line=dict(color="#f47230", width=2.5), marker=dict(size=8),
                                   hovertemplate="%{x} : %{y:.1f} %<extra></extra>"))
        fig.update_yaxes(range=[0, 100], ticksuffix=" %", title="Part des entrées gratuites")
        fig.update_xaxes(dtick=2, title=None)
        st.plotly_chart(mise_en_page(fig, "Part de la gratuité"), width="stretch")

    p20 = nat.loc[2020, "total"] / nat.loc[ANNEE_REF, "total"] - 1
    var_pay = nat.loc[DER, "payant"] / nat.loc[ANNEE_REF, "payant"] - 1
    var_gra = nat.loc[DER, "gratuit"] / nat.loc[ANNEE_REF, "gratuit"] - 1
    retour = "dépasse" if var_ref > 0.005 else ("retrouve à peu près" if var_ref > -0.005 else "reste sous")
    st.info(
        f"**Lecture.** La fréquentation s'effondre en 2020 ({pct(p20, 0, True)} par rapport à "
        f"{ANNEE_REF}) avec les fermetures sanitaires, se redresse partiellement en 2021, puis "
        f"rattrape son niveau d'avant-crise en 2022-2023. En {DER}, elle {retour} celui de "
        f"{ANNEE_REF} ({pct(var_ref, 1, True)}) : la crise a été un choc brutal mais "
        f"temporaire. La part de la gratuité monte pendant la crise (moins de touristes, "
        f"davantage de publics locaux et scolaires) puis revient à {fmt(part.loc[DER])} % en {DER}. "
        f"Entre {ANNEE_REF} et {DER}, les entrées payantes évoluent de {pct(var_pay, 1, True)} "
        f"et les gratuites de {pct(var_gra, 1, True)}."
    )

# =========================================================================== #
# 2. TERRITOIRES
# =========================================================================== #
with onglets[1]:
    st.caption("Calculs sur le panel constant de musées, pour que les régions soient comparables dans le temps.")
    dp = df_all[df_all["IDPatrimostat"].isin(PANEL)]
    reg = dp.pivot_table(index="region", columns="annee", values="total", aggfunc="sum")
    nb_reg = dp.groupby("region")["IDPatrimostat"].nunique()
    reg = reg[nb_reg >= 5]  # trop peu de musées = variations non interprétables
    var = ((reg[DER] / reg[ANNEE_REF] - 1) * 100).sort_values()

    col_a, col_b = st.columns([3, 2])
    with col_a:
        # Règle 25 : valeurs divergentes -> ligne zéro explicite + 2 couleurs opposées
        fig = go.Figure(go.Bar(
            x=var.values, y=var.index, orientation="h",
            marker_color=[ROUGE if v < 0 else BLEU for v in var.values],
            customdata=nb_reg.reindex(var.index).values,
            hovertemplate="%{y}<br>%{x:+.1f} %<br>%{customdata} musées<extra></extra>",
        ))
        fig.add_vline(x=0, line_color="#191919", line_width=1.5)
        fig.update_xaxes(ticksuffix=" %", title=f"Variation des entrées {DER} / {ANNEE_REF}", showgrid=True,
                         gridcolor="#ececec")
        fig.update_yaxes(title=None)
        st.plotly_chart(mise_en_page(fig, f"Reprise post-COVID par région ({DER} vs {ANNEE_REF})", hauteur=520),
                        width="stretch")
    with col_b:
        # Règle 17 : barres à partir de zéro
        an_part = st.select_slider("Année", ANNEES, value=DER, key="an_part")
        part_reg = (dp[dp["annee"] == an_part].groupby("region")["total"].sum()
                    .pipe(lambda s: s / s.sum() * 100).sort_values())
        fig = go.Figure(go.Bar(x=part_reg.values, y=part_reg.index, orientation="h",
                               marker_color=[BLEU if r == "Île-de-France" else GRIS for r in part_reg.index],
                               hovertemplate="%{y} : %{x:.1f} %<extra></extra>"))
        fig.update_xaxes(rangemode="tozero", ticksuffix=" %", title="Part des entrées nationales")
        st.plotly_chart(mise_en_page(fig, f"Poids de chaque région ({an_part})", hauteur=470),
                        width="stretch")

    # Règle 19 : palette divergente centrée sur 100, pas d'arc-en-ciel
    idx = reg.div(reg[ANNEE_REF], axis=0) * 100
    idx = idx.loc[var.index[::-1]]
    ecart = float(np.nanmax(np.abs(idx.values - 100)))
    ecart = min(ecart, 100)
    fig = go.Figure(go.Heatmap(
        z=idx.values, x=idx.columns, y=idx.index, colorscale=DIVERGENTE,
        zmin=100 - ecart, zmax=100 + ecart, zmid=100,
        colorbar=dict(title=f"Indice<br>{ANNEE_REF}=100"),
        hovertemplate="%{y} — %{x}<br>indice %{z:.0f}<extra></extra>",
    ))
    fig.update_xaxes(dtick=1)
    st.plotly_chart(mise_en_page(fig, f"Trajectoire de chaque région (indice base 100 = {ANNEE_REF})", hauteur=520),
                    width="stretch")

    idf = (dp[dp["annee"] == DER].groupby(dp["region"] == "Île-de-France")["total"].sum())
    en_retard = [r for r, v in var.items() if v < 0]
    st.info(
        f"**Lecture.** L'Île-de-France concentre à elle seule {pct(idf.get(True, 0) / idf.sum())} "
        f"des entrées du panel en {DER}. La reprise est inégale : {len(var) - len(en_retard)} "
        f"régions sur {len(var)} dépassent leur niveau de {ANNEE_REF} (en tête : {var.index[-1]}, "
        f"{pct(var.iloc[-1] / 100, 0, True)}). "
        + ("Ne l'ont pas retrouvé : " + ", ".join(en_retard) + ". " if en_retard else "Aucune n'est en retard. ")
        + "La carte de chaleur montre que 2020 a touché toutes les régions de la même façon "
        "(cases rouge foncé) ; les écarts entre régions apparaissent pendant la reprise."
    )

# =========================================================================== #
# 3. ÉTABLISSEMENTS : CONCENTRATION ET DISPARITÉS
# =========================================================================== #
with onglets[2]:
    an = st.select_slider("Année analysée", ANNEES, value=DER, key="an_etab")
    d_an = df[(df["annee"] == an) & df["declare"]]
    if len(d_an) < 5:
        st.warning("Trop peu de musées dans la sélection pour analyser les établissements.")
        st.stop()

    col_a, col_b = st.columns(2)
    with col_a:
        # Règle 23 : histogramme avec nombre de classes réglable (échelle log)
        nb_classes = st.slider("Nombre de classes de l'histogramme", 5, 60, 25,
                               help="Trop peu de classes masquent la forme, trop en font apparaître du bruit.")
        logv = np.log10(d_an["total"])
        bornes = np.linspace(np.floor(logv.min()), np.ceil(logv.max()), nb_classes + 1)
        cpt, _ = np.histogram(logv, bins=bornes)
        centres = (bornes[:-1] + bornes[1:]) / 2
        etiq = [f"{fmt(10 ** a)} – {fmt(10 ** b)}" for a, b in zip(bornes[:-1], bornes[1:])]
        fig = go.Figure(go.Bar(x=centres, y=cpt, width=(bornes[1] - bornes[0]) * 0.95,
                               marker_color=BLEU, customdata=etiq,
                               hovertemplate="%{customdata} entrées<br>%{y} musées<extra></extra>"))
        ticks = [v for v in range(int(bornes[0]), int(bornes[-1]) + 1)]
        fig.update_xaxes(tickvals=ticks, ticktext=[fmt(10 ** t) for t in ticks],
                         title="Entrées annuelles (échelle logarithmique)")
        fig.update_yaxes(rangemode="tozero", title="Nombre de musées")
        st.plotly_chart(mise_en_page(fig, f"Distribution de la fréquentation ({an})"), width="stretch")
        st.caption(f"Médiane : **{fmt(d_an['total'].median())}** entrées — moyenne : "
                   f"**{fmt(d_an['total'].mean())}**. L'écart traduit une distribution très asymétrique.")

    with col_b:
        # Courbe de concentration : part cumulée des entrées des N premiers musées
        s = d_an["total"].sort_values(ascending=False).reset_index(drop=True)
        cum = np.r_[0, s.cumsum() / s.sum() * 100]
        rang_pct = np.r_[0, np.arange(1, len(s) + 1) / len(s) * 100]
        fig = go.Figure(go.Scatter(x=rang_pct, y=cum, mode="lines", line=dict(color=BLEU, width=2.5),
                                   hovertemplate="%{x:.1f} % des musées<br>%{y:.1f} % des entrées<extra></extra>"))
        fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color="#9c9c9c", dash="dot"),
                                 name="Répartition égale", hoverinfo="skip"))
        fig.update_xaxes(range=[0, 100], ticksuffix=" %", title="Part des musées (des plus aux moins visités)")
        fig.update_yaxes(range=[0, 100], ticksuffix=" %", title="Part cumulée des entrées")
        st.plotly_chart(mise_en_page(fig, f"Concentration des entrées ({an})", showlegend=False),
                        width="stretch")
        top10 = s.head(10).sum() / s.sum()
        st.caption(f"Les **10 musées** les plus visités (sur {len(s)}) captent **{pct(top10)}** des entrées.")

    # Top 15 : barres horizontales à partir de zéro (règle 17)
    top = d_an.nlargest(15, "total").sort_values("total")
    fig = go.Figure(go.Bar(x=top["total"] / 1e6, y=top["libelle"], orientation="h",
                           marker_color=[BLEU if r == "Île-de-France" else GRIS for r in top["region"]],
                           hovertemplate="%{y}<br>%{x:.2f} M d'entrées<extra></extra>"))
    fig.update_xaxes(rangemode="tozero", title="Millions d'entrées")
    st.plotly_chart(mise_en_page(fig, f"Les 15 musées les plus fréquentés en {an} "
                                      "(bleu : Île-de-France, gris : autres régions)", hauteur=500),
                    width="stretch")

    # Reprise selon la taille : médiane de la variation par quartile de 2019
    st.subheader(f"Qui porte la reprise ? ({DER} vs {ANNEE_REF})")
    dp = df[df["IDPatrimostat"].isin(PANEL)]
    w = dp.pivot(index="libelle", columns="annee", values="total")
    if len(w) >= 20:
        col_a, col_b = st.columns(2)
        with col_a:
            # Contributions absolues : quelques établissements font l'essentiel du solde
            diff = (w[DER] - w[ANNEE_REF]).sort_values()
            ext = pd.concat([diff.head(8), diff.tail(8)])
            noms = [n if len(n) <= 55 else n[:52] + "…" for n in ext.index]
            fig = go.Figure(go.Bar(x=ext.values / 1e3, y=noms, orientation="h",
                                   marker_color=[ROUGE if v < 0 else BLEU for v in ext.values],
                                   customdata=ext.index,
                                   hovertemplate="%{customdata}<br>%{x:+,.0f} milliers d'entrées<extra></extra>"))
            fig.add_vline(x=0, line_color="#191919", line_width=1.5)  # règle 25
            fig.update_xaxes(title="Écart d'entrées (milliers)", showgrid=True, gridcolor="#ececec")
            st.plotly_chart(mise_en_page(fig, "Plus fortes hausses et baisses", hauteur=560), width="stretch")
        with col_b:
            # Variation médiane par classe de taille (robuste aux valeurs extrêmes)
            taille = pd.qcut(w[ANNEE_REF], 4, labels=["Petits", "Moyens-", "Moyens+", "Grands"])
            bornes_q = w[ANNEE_REF].groupby(taille, observed=True).agg(["min", "max"])
            var_m = ((w[DER] / w[ANNEE_REF] - 1) * 100).groupby(taille, observed=True).median()
            lib = [f"{q}<br>{fmt(bornes_q.loc[q, 'min'])}–{fmt(bornes_q.loc[q, 'max'])}"
                   for q in var_m.index]
            fig = go.Figure(go.Bar(x=lib, y=var_m.values, marker_color=[ROUGE if v < 0 else BLEU for v in var_m],
                                   hovertemplate="%{x}<br>variation médiane : %{y:+.1f} %<extra></extra>"))
            fig.add_hline(y=0, line_color="#191919", line_width=1.5)  # règle 25
            fig.update_yaxes(ticksuffix=" %", title=f"Variation médiane {DER} / {ANNEE_REF}")
            fig.update_xaxes(title=f"Classe de taille (entrées en {ANNEE_REF})")
            st.plotly_chart(mise_en_page(fig, "Variation du musée médian, par taille", hauteur=560),
                            width="stretch")
        gain = diff.sum()
        top10 = d_an["total"].nlargest(10).sum() / d_an["total"].sum()
        meds = ", ".join(f"{k.lower()} {pct(v / 100, 0, True)}" for k, v in var_m.items())
        st.info(
            f"**Lecture.** La fréquentation est extrêmement concentrée : la moitié des musées reçoit "
            f"moins de {fmt(d_an['total'].median())} visiteurs en {an}, et les 10 premiers captent "
            f"{pct(top10)} des entrées. Entre {ANNEE_REF} et {DER}, le solde net est de "
            f"{'+' if gain >= 0 else ''}{fmt(gain / 1e3)} milliers d'entrées, mais il résulte de "
            f"mouvements opposés bien plus importants (graphique de gauche) : quelques grands "
            f"établissements gagnent ou perdent chacun plusieurs centaines de milliers de visiteurs. "
            + ("Le Louvre, premier musée de France, reste nettement sous son niveau de "
               f"{ANNEE_REF}. " if not choix_regions else "")
            + f"Pour le musée *médian* de chaque classe de taille, la variation est modeste "
            f"({meds}) : la reprise globale ne dit pas que tous les musées vont mieux."
        )
    else:
        st.write("Pas assez de musées dans la sélection pour cette analyse.")

# =========================================================================== #
# 4. COMPARER DES MUSÉES
# =========================================================================== #
with onglets[3]:
    # Règle 24 : chaque musée garde SA couleur tant qu'il reste sélectionné
    if "couleurs" not in st.session_state:
        st.session_state.couleurs = {}
    dernier = df_all[df_all["annee"] == DER].sort_values("total", ascending=False)
    options = dernier["libelle"].tolist() + sorted(set(df_all["libelle"]) - set(dernier["libelle"]))
    defaut = [l for l in options if l.startswith(("musée du Louvre", "musée d'Orsay", "musée des Confluences"))][:3]
    choix = st.multiselect("Musées à comparer (6 au maximum)", options, default=defaut, max_selections=6)
    echelle = st.radio("Échelle", ["Entrées", f"Indice base 100 = {ANNEE_REF}"], horizontal=True, key="ech_cmp")

    coul = st.session_state.couleurs
    for k in list(coul):
        if k not in choix:
            del coul[k]
    for m in choix:
        if m not in coul:
            libres = [c for c in CATEGORIELLE if c not in coul.values()]
            coul[m] = libres[0]

    if choix:
        sel = df_all[df_all["libelle"].isin(choix)].copy()
        if echelle != "Entrées":
            base = sel[sel["annee"] == ANNEE_REF].set_index("libelle")["total"]
            sel["y"] = sel["total"] / sel["libelle"].map(base) * 100
            ytitre = "Indice"
        else:
            sel["y"] = sel["total"]
            ytitre = "Entrées"
        fig = go.Figure()
        for m in choix:
            s = sel[sel["libelle"] == m].sort_values("annee")
            fig.add_trace(go.Scatter(x=s["annee"], y=s["y"], name=m, mode="lines+markers",
                                     line=dict(color=coul[m], width=2.5), marker=dict(size=8),
                                     hovertemplate="%{y:,.0f}<extra>" + m[:40] + "</extra>"))
        fig.add_vrect(x0=2019.5, x1=2021.5, fillcolor="#9c9c9c", opacity=0.12, line_width=0)
        if echelle != "Entrées":
            fig.add_hline(y=100, line_dash="dot", line_color="#666")
        fig.update_yaxes(rangemode="tozero", title=ytitre)
        fig.update_xaxes(dtick=1)
        st.plotly_chart(mise_en_page(fig, hauteur=H_SERIE + 60, hovermode="x unified",
                                     legend=dict(orientation="h", y=-0.2, title=None)),
                        width="stretch")
        st.caption("Astuce : en mode *indice*, des musées de tailles très différentes deviennent comparables "
                   "(chacun vaut 100 en 2019). Un musée absent en 2019 n'a pas d'indice.")
        tab = sel.pivot(index="libelle", columns="annee", values="total")
        st.dataframe(tab.style.format(lambda v: "" if pd.isna(v) else fmt(v)), width="stretch")

# =========================================================================== #
# 5. MÉTHODE ET RÈGLES D'INTÉGRITÉ
# =========================================================================== #
with onglets[4]:
    st.markdown(f"""
### Données et choix de méthode
- **Source** : Ministère de la Culture, *Fréquentation des Musées de France* (data.gouv.fr), années 2014 à {DER}.
- **Nettoyage** : 2 doublons supprimés ; les fréquentations nulles (musée fermé ou entrées comptées avec un autre
  musée, colonne `lien_avec`) sont exclues des médianes et des histogrammes.
- **Panel constant** ({len(PANEL_BRUT)} musées) : le nombre de musées déclarants varie de 1 040 à 1 170 selon les années.
  Sans panel constant, une partie de la « baisse » 2014-2016 viendrait simplement de musées qui ne déclarent plus.
- **Ruptures de série** ({len(RUPTURES)} musées, exclues par défaut) : 0 entrée une année hors COVID (travaux,
  entrées comptées avec un autre musée) ou année maximale plus de 4 fois supérieure à l'année minimale. Exemple :
  le Muséum national d'histoire naturelle (Paris) déclare depuis 2022 un total cumulé pour plusieurs galeries,
  ce qui crée une fausse hausse de 1,3 million d'entrées. Sans cette exclusion, la reprise {ANNEE_REF}-{DER}
  paraît environ deux fois plus forte qu'elle ne l'est ; la case à cocher permet de le vérifier.
- **Indices base 100 = {ANNEE_REF}** : {ANNEE_REF} est la dernière année avant la crise sanitaire.

### Règles d'intégrité graphique appliquées
| Règle | Application dans ce tableau de bord |
|---|---|
| **17 – Échelle appropriée** | Toutes les barres et les courbes de fréquentation partent de zéro. |
| **18 – Type de graphique** | Courbes pour le temps, barres pour les régions et les musées, histogramme pour la distribution, courbe de concentration pour l'inégalité. |
| **19 – Palette continue** | Carte de chaleur en palette divergente rouge → gris → bleu centrée sur l'indice 100 ; aucun arc-en-ciel. |
| **20 – Pas de double axe** | La part de la gratuité (en %) a son propre graphique au lieu d'un second axe sur le graphique des entrées. |
| **21 – Base des aires** | Les aires empilées payant / gratuit sont ancrées sur zéro. |
| **22 – Rapport hauteur/largeur** | Toutes les séries temporelles ont la même hauteur fixe et occupent la largeur de la page. |
| **23 – Classes d'histogramme** | Nombre de classes réglable par l'utilisateur, échelle logarithmique adaptée à une distribution très asymétrique. |
| **24 – Couleurs catégorielles** | Bleu = Île-de-France partout ; dans la comparaison, chaque musée garde sa couleur quand on en ajoute ou en retire un. Palette testée pour le daltonisme. |
| **25 – Référence zéro** | Les variations par région et par taille ont une ligne zéro marquée, rouge pour les baisses et bleu pour les hausses. |
""")
