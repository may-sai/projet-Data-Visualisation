#!/usr/bin/env python
# coding: utf-8

# In[106]:


import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
import numpy as np

# --- Titre principal ---
st.markdown("<h1 style='text-align: center; color: #3f51b5;'>🌍 World Happiness Report Visualisation</h1>", unsafe_allow_html=True)
st.write("Exploration interactive des rapports de bonheur mondial de 2015 à 2019.")

st.image("ha.jpg", caption="Bonheur mondial", use_column_width=True)

# --- Menu latéral pour choisir la vue ---
view = st.sidebar.radio("📂 Choisissez une vue", ["Exploration par année", "Analyse globale"])

# --- Chargement des fichiers CSV ---
df_map = {
    "2015": pd.read_csv("2015.csv"),
    "2016": pd.read_csv("2016.csv"),
    "2017": pd.read_csv("2017.csv"),
    "2018": pd.read_csv("2018.csv"),
    "2019": pd.read_csv("2019.csv")
}

# --- Exploration par année ---
if view == "Exploration par année":
    # --- Sélection de l'année ---
    year = st.sidebar.selectbox("📅 Choisissez une année", list(df_map.keys()))
    df = df_map[year]

    # --- Renommer les colonnes pour 2018 et 2019 ---
    if year in ["2018", "2019"]:
        df.rename(columns={
            "Score": "Happiness Score",
            "Overall rank": "Happiness Rank"
        }, inplace=True)

        # Supprimer l'ancienne colonne 'Overall rank' si elle existe après renommage
        if "Overall rank" in df.columns:
            df.drop(columns=["Overall rank"], inplace=True)

    # --- Nettoyage optionnel ---
    df.drop(columns=[col for col in ['Country', 'Country or region', 'Student_ID'] if col in df.columns], inplace=True, errors='ignore')

    # --- Détection des colonnes ---
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    categorical_cols = df.select_dtypes(include='object').columns.tolist()

    # --- Type de graphique (Boxplot seulement pour 2015 et 2016) ---
    if year in ["2015", "2016"]:
        chart_options = ["Histogramme", "Boxplot", "Scatter plot", "Heatmap", "Courbe de tendance"]
    else:
        chart_options = ["Histogramme", "Scatter plot", "Heatmap", "Courbe de tendance"]

    chart_type = st.sidebar.selectbox("📊 Type de graphique", chart_options)

    # --- Sélections conditionnelles pour X et Y ---
    x = y = None
    if chart_type == "Histogramme":
        x = st.sidebar.selectbox("📈 Axe X", numeric_cols)
    elif chart_type == "Boxplot":
        y = st.sidebar.selectbox("📉 Axe Y", numeric_cols)
    elif chart_type in ["Scatter plot", "Courbe de tendance"]:
        x = st.sidebar.selectbox("📈 Axe X", numeric_cols)
        y = st.sidebar.selectbox("📉 Axe Y", numeric_cols, index=1 if len(numeric_cols) > 1 else 0)

    # --- Couleur personnalisée ---
    color = st.sidebar.color_picker('🎨 Couleur principale', '#3f51b5')

    # --- Aperçu des données ---
    st.subheader(f"📄 Données - {year}")
    st.dataframe(df.head())

    # --- Visualisation selon le type ---
    st.subheader("📊 Visualisation")

    if chart_type == "Histogramme":
        fig, ax = plt.subplots()
        sns.histplot(df[x].dropna().round(2), kde=True, color=color, ax=ax)
        st.pyplot(fig)

    elif chart_type == "Boxplot":
        if "Region" in df.columns:
            df_clean = df[["Region", y]].dropna()
            fig = px.box(df_clean, x="Region", y=y, color="Region", color_discrete_sequence=px.colors.qualitative.Set2)
            st.plotly_chart(fig)
        else:
            st.warning("Pas de colonne 'Region' disponible pour le boxplot.")

    elif chart_type == "Scatter plot":
        fig = px.scatter(df, x=x, y=y, color_discrete_sequence=[color])
        st.plotly_chart(fig)

    elif chart_type == "Heatmap":
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(df[numeric_cols].corr(), annot=True, cmap='coolwarm', ax=ax)
        st.pyplot(fig)

    elif chart_type == "Courbe de tendance":
        fig = px.scatter(df, x=x, y=y, trendline="ols", color_discrete_sequence=[color])
        st.plotly_chart(fig)

    # --- Bouton de téléchargement ---
    st.download_button(
        label="📥 Télécharger le dataset",
        data=df.to_csv(index=False),
        file_name=f"happiness_{year}_filtered.csv",
        mime="text/csv"
    )

# --- Analyse globale du Happiness Score (2015-2019) ---
elif view == "Analyse globale":
    st.markdown("## 📊 Analyse globale du Happiness Score (2015-2019)")

    combined = []

    for y, df_temp in df_map.items():
        df_copy = df_temp.copy()
        df_copy["Year"] = int(y)
        # Harmonisation du nom de la colonne de score
        if "Score" in df_copy.columns:
            df_copy.rename(columns={"Score": "Happiness Score"}, inplace=True)
        elif "Happiness.Score" in df_copy.columns:
            df_copy.rename(columns={"Happiness.Score": "Happiness Score"}, inplace=True)
        combined.append(df_copy[["Happiness Score", "Year"]])

    df_all_years = pd.concat(combined, ignore_index=True)

    # Histogramme du score de bonheur global
    fig, ax = plt.subplots()
    sns.histplot(data=df_all_years, x="Happiness Score", kde=True, hue="Year", palette="Set2", multiple="stack")
    st.pyplot(fig)

    # --- Bouton de téléchargement pour l'analyse globale ---
    st.download_button(
        label="📥 Télécharger l'analyse globale",
        data=df_all_years.to_csv(index=False),
        file_name="happiness_global_analysis.csv",
        mime="text/csv"
    )


# In[ ]:





# In[ ]:




