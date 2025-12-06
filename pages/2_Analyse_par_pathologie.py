import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import altair as alt
import matplotlib.pyplot as plt
import seaborn as sns

from bokeh.plotting import figure
from bokeh.models import ColumnDataSource, HoverTool
from bokeh.embed import file_html
from bokeh.resources import CDN

from plotnine import ggplot, aes, geom_col, theme_minimal, labs

import pygal
from streamlit.components.v1 import html

import folium


# ----------------------------------------------------
# CHARGEMENT DES DONNÉES
# ----------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(
        "data/effectifs_trie.csv",
        sep=";",
        encoding="utf-8"
    )
    for col in ["Ntop", "Npop", "prev"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


df = load_data()

# ----------------------------------------------------
# TITRE & INTRO
# ----------------------------------------------------
st.title("🧬 Analyse détaillée par pathologie")

st.markdown(
    """
**Sur cette page, on zoome sur une pathologie à la fois.  
L’objectif est de comprendre comment cette pathologie évolue dans le temps, qui elle touche le plus (âge, sexe),
et quelles régions sont les plus concernées.**

En tant que *data analyst*, on cherche à répondre à des questions comme :

- *Cette pathologie augmente-t-elle depuis 2020 ?*
- *Les hommes et les femmes sont-ils impactés de la même manière ?*
- *Quelles classes d’âge portent le plus le poids de la maladie ?*
- *Existe-t-il des profils régionaux spécifiques ?*

On va utiliser plusieurs types de visualisations avancées pour éclairer ces questions.
"""
)

# ----------------------------------------------------
# FILTRES
# ----------------------------------------------------
st.subheader("🎛 Filtres d'analyse")

c1, c2, c3 = st.columns(3)

with c1:
    pathologies = sorted(df["patho_niv1"].unique())
    pathologie_selection = st.selectbox(
        "Pathologie (niveau 1)",
        options=pathologies,
    )

with c2:
    annees = sorted(df["annee"].unique())
    annees_selection = st.multiselect(
        "Années",
        options=annees,
        default=annees,
    )

with c3:
    sexes = sorted(df["libelle_sexe"].unique())
    sexes_selection = st.multiselect(
        "Sexe",
        options=sexes,
        default=sexes,
    )

df_patho = df[df["patho_niv1"] == pathologie_selection]
df_patho = df_patho[
    df_patho["annee"].isin(annees_selection)
    & df_patho["libelle_sexe"].isin(sexes_selection)
]

if df_patho.empty:
    st.warning("Aucune donnée pour cette combinaison de filtres.")
    st.stop()

st.markdown(
    f"**Pathologie étudiée : `{pathologie_selection}` – Période : {min(annees_selection)}–{max(annees_selection)}**"
)

# ----------------------------------------------------
# KPIs SPÉCIFIQUES
# ----------------------------------------------------
st.subheader("📊 Indicateurs clés pour cette pathologie")

col1, col2, col3 = st.columns(3)

total_patients = int(df_patho["Ntop"].sum())
prev_moy = df_patho["prev"].mean()
annee_max_prev = (
    df_patho.groupby("annee")["prev"].mean().idxmax()
    if not df_patho.empty
    else "N/A"
)

col1.metric(
    "Patients (total, tous filtres)",
    f"{total_patients:,}".replace(",", " "),
)

col2.metric(
    "Prévalence moyenne",
    f"{prev_moy:.2f} %",
)

col3.metric(
    "Année la plus prévalente",
    str(annee_max_prev),
)

st.markdown("---")

# ====================================================
# 1️⃣ EVOLUTION TEMPORELLE PAR SEXE (PLOTLY)
# ====================================================
st.subheader("1️⃣ Évolution de la prévalence dans le temps (par sexe) – Plotly")

df_time_sexe = (
    df_patho
    .groupby(["annee", "libelle_sexe"], as_index=False)["prev"]
    .mean()
    .sort_values("annee")
)

fig_time_sexe = px.line(
    df_time_sexe,
    x="annee",
    y="prev",
    color="libelle_sexe",
    markers=True,
    labels={
        "annee": "Année",
        "prev": "Prévalence moyenne (%)",
        "libelle_sexe": "Sexe",
    },
    title=f"Évolution de la prévalence de {pathologie_selection} par sexe",
)

st.plotly_chart(fig_time_sexe, use_container_width=True)

st.markdown(
    """
 **Lecture :** cette courbe permet de voir si la pathologie progresse au même rythme chez les hommes et chez les femmes,
ou si l’un des deux groupes est proportionnellement plus affecté.
"""
)

# ====================================================
# 2️⃣ PROFIL PAR CLASSE D'ÂGE (ALTAIR BAR STACKED)
# ====================================================
st.subheader("2️⃣ Répartition par classe d'âge et par sexe – Altair")

df_age = (
    df_patho
    .groupby(["libelle_classe_age", "libelle_sexe"], as_index=False)["Ntop"]
    .sum()
)

df_age["libelle_classe_age"] = pd.Categorical(
    df_age["libelle_classe_age"],
    categories=sorted(df["libelle_classe_age"].unique()),
    ordered=True,
)

chart_age = (
    alt.Chart(df_age)
    .mark_bar()
    .encode(
        x=alt.X("libelle_classe_age:N", title="Classe d'âge"),
        y=alt.Y("Ntop:Q", title="Nombre de patients"),
        color=alt.Color("libelle_sexe:N", title="Sexe"),
        tooltip=["libelle_classe_age", "libelle_sexe", "Ntop"],
    )
    .properties(
        height=400,
        title=f"Répartition des patients {pathologie_selection} par âge et par sexe",
    )
)

st.altair_chart(chart_age, use_container_width=True)

st.markdown(
    """
 **Lecture :** ce graphique montre quelles tranches d’âge concentrent le plus de patients,
et si la distribution diffère entre hommes et femmes.
"""
)

# ====================================================
# 3️⃣ HEATMAP RÉGION x ÂGE (SEABORN)
# ====================================================
st.subheader("3️⃣ Carte de chaleur région × classe d'âge – Seaborn")

annee_heatmap = st.selectbox(
    "Choisir une année pour la heatmap",
    options=annees_selection,
)

df_heat = df_patho[df_patho["annee"] == annee_heatmap].copy()

pivot_heat = df_heat.pivot_table(
    index="region",
    columns="libelle_classe_age",
    values="prev",
    aggfunc="mean",
)

fig_hm, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(
    pivot_heat,
    ax=ax,
    cmap="viridis",
    cbar_kws={"label": "Prévalence (%)"},
)
ax.set_title(
    f"Prévalence de {pathologie_selection} par région et classe d'âge ({annee_heatmap})"
)
ax.set_xlabel("Classe d'âge")
ax.set_ylabel("Code région")

st.pyplot(fig_hm)

st.markdown(
    """
 **Lecture :** les zones plus foncées indiquent des combinaisons région/âge où la prévalence est plus élevée.
Cela permet de repérer des profils territoriaux spécifiques (ex : régions où les seniors sont particulièrement touchés).
"""
)

# ====================================================
# 4️⃣ SCATTER AVANCÉ (PLOTLY BUBBLE CHART)
# ====================================================
st.subheader("4️⃣ Prévalence vs nombre de patients (par classe d'âge) – Bubble Chart")

df_scatter = (
    df_patho
    .groupby(["libelle_classe_age", "libelle_sexe"], as_index=False)
    .agg({"Ntop": "sum", "prev": "mean"})
)

# Garder l'ordre des classes d'âge
df_scatter["libelle_classe_age"] = pd.Categorical(
    df_scatter["libelle_classe_age"],
    categories=sorted(df["libelle_classe_age"].unique()),
    ordered=True,
)

fig_bubble = px.scatter(
    df_scatter,
    x="libelle_classe_age",
    y="prev",
    size="Ntop",
    color="libelle_sexe",
    hover_name="libelle_classe_age",
    hover_data={"Ntop": True, "prev": True},
    labels={
        "libelle_classe_age": "Classe d'âge",
        "prev": "Prévalence (%)",
        "Ntop": "Nombre de patients",
        "libelle_sexe": "Sexe",
    },
    title=f"Prévalence vs Nombre de patients – {pathologie_selection}",
)

fig_bubble.update_layout(height=450)

st.plotly_chart(fig_bubble, use_container_width=True)

st.markdown(
    """
 **Lecture :**
- L’axe horizontal représente les classes d'âge
- La couleur différencie hommes / femmes
- Plus la bulle est grande, plus il y a de patients dans cette classe d'âge
- La position verticale indique la prévalence moyenne  
Cela permet de voir quelles catégories cumulent beaucoup de cas ET un taux élevé.
"""
)


# ====================================================
# 5️⃣ BAR CHART TEMPORAL – GGLOT (PLOTNINE)
# ====================================================
st.subheader("5️⃣ Nombre de patients par année – ggplot (plotnine)")

df_year = (
    df_patho
    .groupby("annee", as_index=False)["Ntop"]
    .sum()
)

plot_gg = (
    ggplot(df_year, aes(x="annee", y="Ntop"))
    + geom_col(fill="#4C72B0")
    + theme_minimal()
    + labs(
        title=f"Patients pris en charge pour {pathologie_selection} par année",
        x="Année",
        y="Nombre de patients",
    )
)

fig_gg = plot_gg.draw()
st.pyplot(fig_gg)

# ====================================================
# 6️⃣ PYGAL – LINE CHART
# ====================================================
st.subheader("6️⃣ Prévalence moyenne par année – Pygal (SVG)")

df_prev_year = (
    df_patho
    .groupby("annee", as_index=False)["prev"]
    .mean()
    .sort_values("annee")
)

line_chart = pygal.Line(height=300, show_legend=False)
line_chart.title = f"Prévalence moyenne de {pathologie_selection} par année"
line_chart.x_labels = [str(a) for a in df_prev_year["annee"]]
line_chart.add("Prévalence (%)", df_prev_year["prev"].round(2).tolist())

svg_data = line_chart.render_data_uri()
html(f"<embed type='image/svg+xml' src='{svg_data}' />", height=350)

# ====================================================
# 7️⃣ CARTE FOLIUM (RÉGIONS SIMPLIFIÉES)
# ====================================================
st.subheader("7️⃣ Aperçu géographique simplifié – Folium")



region_coords = {
    11: (48.8566, 2.3522),   # Île-de-France
    24: (47.9025, 1.9090),   # Centre-Val de Loire
    27: (47.2184, -1.5536),  # Pays de la Loire
    28: (48.1173, -1.6778),  # Bretagne
    32: (44.8378, -0.5792),  # Nouvelle-Aquitaine
    44: (43.6047, 1.4442),   # Occitanie
    52: (45.7640, 4.8357),   # Auvergne-Rhône-Alpes
    53: (43.2965, 5.3698),   # PACA
    75: (48.5734, 7.7521),   # Grand Est
    76: (49.2583, 4.0317),   # Hauts-de-France
    84: (47.3220, 5.0415),   # Bourgogne-Franche-Comté
    93: (43.6045, 1.4440),   # Occitanie (autre code possible)
}

annee_map = st.selectbox(
    "Année pour la vue géographique",
    options=annees_selection,
    key="annee_map",
)

df_map = df_patho[df_patho["annee"] == annee_map].copy()
df_map_region = (
    df_map
    .groupby("region", as_index=False)["prev"]
    .mean()
)

m = folium.Map(location=[46.5, 2.5], zoom_start=5)

for _, row in df_map_region.iterrows():
    try:
        code_region = int(row["region"])
    except Exception:
        continue
    prev_val = row["prev"]
    coords = region_coords.get(code_region, None)
    if coords is None or pd.isna(prev_val):
        continue

    folium.CircleMarker(
        location=coords,
        radius=5 + float(prev_val) / 2,
        popup=f"Région {code_region} - Prévalence {prev_val:.2f} %",
        color="crimson",
        fill=True,
        fill_opacity=0.6,
    ).add_to(m)

folium_html = m._repr_html_()
html(folium_html, height=500)

# ----------------------------------------------------
# APERÇU DES DONNÉES POUR CETTE PATHOLOGIE
# ----------------------------------------------------
with st.expander("🔍 Aperçu des données brutes pour cette pathologie"):
    st.dataframe(df_patho.head(300))
