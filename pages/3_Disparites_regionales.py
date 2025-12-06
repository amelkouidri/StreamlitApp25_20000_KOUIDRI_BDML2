import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go
import altair as alt
import seaborn as sns
import matplotlib.pyplot as plt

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
st.title("🗺️ Disparités régionales")

st.markdown(
    """
**Après avoir regardé l’évolution globale et le détail par pathologie, cette page se concentre sur la dimension territoriale :  
quelles régions sont les plus touchées, et pour quelles pathologies ?**

L’idée est de passer d’une vision “France entière” à une vision **“France découpée par régions”** :

- repérer les régions les plus affectées,
- comparer les profils régionaux selon les pathologies,
- voir si la situation se dégrade ou s’améliore au fil du temps.

On va utiliser plusieurs visualisations pour croiser les axes : **région × pathologie × temps**.
"""
)

# ----------------------------------------------------
# FILTRES
# ----------------------------------------------------
st.subheader("🎛 Filtres")

c1, c2, c3 = st.columns(3)

with c1:
    annees = sorted(df["annee"].unique())
    annee_selection = st.selectbox(
        "Année",
        options=annees,
        index=len(annees) - 1  # dernière année par défaut
    )

with c2:
    pathologies = sorted(df["patho_niv1"].unique())
    pathos_selection = st.multiselect(
        "Pathologies",
        options=pathologies,
        default=pathologies,   # toutes par défaut
    )

with c3:
    sexes = sorted(df["libelle_sexe"].unique())
    sexe_selection = st.selectbox(
        "Sexe",
        options=sexes,
    )

df_reg = df[
    (df["annee"] == annee_selection)
    & (df["patho_niv1"].isin(pathos_selection))
    & (df["libelle_sexe"] == sexe_selection)
].copy()

if df_reg.empty:
    st.warning("Aucune donnée pour ces filtres.")
    st.stop()

st.markdown(
    f"**Année : `{annee_selection}` – Sexe : `{sexe_selection}` – Pathologies sélectionnées : {', '.join(pathos_selection)}**"
)

# ----------------------------------------------------
# 1️⃣ BAR CHART – PRÉVALENCE PAR RÉGION (PLOTLY)
# ----------------------------------------------------
st.subheader("1️⃣ Prévalence moyenne par région – Plotly")

df_region_prev = (
    df_reg
    .groupby("region", as_index=False)["prev"]
    .mean()
    .sort_values("prev", ascending=False)
)

fig_bar = px.bar(
    df_region_prev,
    x="region",
    y="prev",
    labels={"region": "Code région", "prev": "Prévalence moyenne (%)"},
    title=f"Prévalence moyenne par région – {annee_selection} ({sexe_selection})",
)

st.plotly_chart(fig_bar, use_container_width=True)

st.markdown(
    """
 **Lecture :** ce graphique permet de repérer immédiatement les régions où la prévalence
est la plus élevée (à gauche) ou la plus faible (à droite) pour la sélection actuelle.
"""
)

# ----------------------------------------------------
# 2️⃣ TREEMAP – PATIENTS PAR RÉGION ET PATHOLOGIE (PLOTLY TREEMAP)
# ----------------------------------------------------
st.subheader("2️⃣ Poids des pathologies par région – Treemap")

df_treemap = (
    df_reg
    .groupby(["region", "patho_niv1"], as_index=False)["Ntop"]
    .sum()
)

fig_tree = px.treemap(
    df_treemap,
    path=["region", "patho_niv1"],
    values="Ntop",
    color="Ntop",
    color_continuous_scale="Blues",
    labels={"region": "Région", "patho_niv1": "Pathologie", "Ntop": "Patients"},
    title="Répartition du nombre de patients par région et pathologie",
)

st.plotly_chart(fig_tree, use_container_width=True)

st.markdown(
    """
 **Lecture :** chaque rectangle représente une région, subdivisée par pathologie.  
Plus un rectangle est grand, plus il y a de patients.  
C’est une bonne façon de voir, par exemple, si certaines régions sont surtout marquées par le diabète
ou par les maladies cardio-neurovasculaires.
"""
)

# ----------------------------------------------------
# 3️⃣ BOX PLOT – DISTRIBUTION INTER-RÉGIONS (SEABORN)
# ----------------------------------------------------
st.subheader("3️⃣ Distribution inter-régions de la prévalence – Seaborn")

df_box = (
    df_reg
    .groupby(["region", "patho_niv1"], as_index=False)["prev"]
    .mean()
)

plt.figure(figsize=(10, 5))
sns.boxplot(
    data=df_box,
    x="patho_niv1",
    y="prev",
)
plt.xticks(rotation=45, ha="right")
plt.xlabel("Pathologie")
plt.ylabel("Prévalence (%)")
plt.title(
    f"Distribution de la prévalence par pathologie (variation entre régions) – {annee_selection}"
)

st.pyplot(plt.gcf())
plt.clf()

st.markdown(
    """
 **Lecture :** ce boxplot montre la dispersion de la prévalence entre les régions pour chaque pathologie.
Une boîte très étendue signifie de fortes disparités territoriales.
"""
)

# ----------------------------------------------------
# 4️⃣ FACET GRID – ALTair PETITES MULTIPLES PAR RÉGION
# ----------------------------------------------------
st.subheader("4️⃣ Petites multiples : prévalence par région et pathologie – Altair")

df_small = (
    df_reg
    .groupby(["region", "patho_niv1"], as_index=False)["prev"]
    .mean()
)

chart_facet = (
    alt.Chart(df_small)
    .mark_bar()
    .encode(
        x=alt.X("patho_niv1:N", title="Pathologie"),
        y=alt.Y("prev:Q", title="Prévalence moyenne (%)"),
        column=alt.Column("region:N", title="Région"),
        tooltip=["region", "patho_niv1", "prev"],
    )
    .properties(
        height=250,
        width=120,
        title=f"Profil des pathologies par région – {annee_selection} ({sexe_selection})",
    )
)

st.altair_chart(chart_facet, use_container_width=True)

st.markdown(
    """
 **Lecture :** chaque colonne correspond à une région, avec ses différentes pathologies.
On peut comparer visuellement les “profils” de morbidité d’une région à l’autre.
"""
)

# ----------------------------------------------------
# 5️⃣ ÉVOLUTION TEMPORELLE PAR RÉGION (MATPLOTLIB)
# ----------------------------------------------------
st.subheader("5️⃣ Évolution temporelle d'une région – Matplotlib")

regions_dispo = sorted(df["region"].unique())
region_focus = st.selectbox(
    "Choisir une région pour le zoom temporel",
    options=regions_dispo,
)

df_region_time = df[
    (df["region"] == region_focus)
    & (df["patho_niv1"].isin(pathos_selection))
    & (df["libelle_sexe"] == sexe_selection)
].copy()

df_region_time = (
    df_region_time
    .groupby(["annee", "patho_niv1"], as_index=False)["prev"]
    .mean()
    .sort_values("annee")
)

plt.figure(figsize=(8, 4))
for patho in df_region_time["patho_niv1"].unique():
    subset = df_region_time[df_region_time["patho_niv1"] == patho]
    plt.plot(subset["annee"], subset["prev"], marker="o", label=patho)

plt.xlabel("Année")
plt.ylabel("Prévalence moyenne (%)")
plt.title(f"Évolution de la prévalence – Région {region_focus} ({sexe_selection})")
plt.legend(fontsize=8)
plt.grid(True, alpha=0.2)

st.pyplot(plt.gcf())
plt.clf()

st.markdown(
    """
 **Lecture :** ce graphique montre comment la situation évolue au fil du temps dans une région donnée,
cheminement très utile pour repérer des tendances locales (amélioration, aggravation, stabilité…).
"""
)

# ----------------------------------------------------
# 6️⃣ CARTE FOLIUM – APERÇU GEO SIMPLIFIÉ
# ----------------------------------------------------
st.subheader("6️⃣ Carte simplifiée des régions – Folium")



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
    93: (43.6045, 1.4440),   # Occitanie (autre code)
}

df_map_region = df_region_prev.copy()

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
        color="darkblue",
        fill=True,
        fill_opacity=0.6,
    ).add_to(m)

folium_html = m._repr_html_()
html(folium_html, height=500)

# ----------------------------------------------------
# APERÇU DES DONNÉES RÉGIONALES
# ----------------------------------------------------
with st.expander("🔍 Aperçu des données agrégées par région"):
    st.dataframe(df_region_prev)
