import streamlit as st
import pandas as pd
import plotly.express as px
from database import ajouter_parfum, recuperer_donnees, create_db

# Initialisation de la base de données
create_db()

st.set_page_config(page_title="MJS PARFUMERIES - Management", page_icon="💎", layout="wide")

# --- CHARGEMENT DU STYLE ---
try:
    with open("style.css", "r") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
except:
    pass

# --- LISTES DE RÉFÉRENCE ---
parfums_femme = ["La petite robe noire", "Libre intense", "Miss Dior", "Bulgarie Omnia", "Coco chanel mademoiselle", "Kayaly", "Burberry blush"]
parfums_homme = ["Bleu de channel", "Dior sauvage", "Vétiver d'hiver", "Ombre nomade", "Élixir", "Serge Lutens", "Kamrha Lattafa"]

# --- NAVIGATION ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3062/3062327.png", width=80)
    st.title("MJS PARFUMERIES")
    menu = st.radio("Navigation", [
        "📥 Collecte de données", 
        "📊 Analyses & Graphiques", 
        "🗄️ Base de données"
    ])

# --- CHARGEMENT DES DONNÉES ---
# On récupère les données fraîches pour toutes les pages
data = recuperer_donnees()
df = pd.DataFrame(data, columns=["ID", "Nom", "Marque", "Type", "Prix", "Famille", "Genre", "Stock", "Date"])

# --- 1. PAGE COLLECTE DE DONNÉES ---
if menu == "📥 Collecte de données":
    st.header("📝 Enregistrement d'un achat")
    st.info("Saisissez les détails du parfum acheté ci-dessous.")
    
    with st.form("form_collecte", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            genre = st.selectbox("Genre du parfum", ["Femme", "Homme"])
            liste_noms = parfums_femme if genre == "Femme" else parfums_homme
            nom = st.selectbox("Nom du parfum", sorted(liste_noms))
            type_p = st.selectbox("Type", ["Eau de parfum", "Eau de toilette", "Huile", "Déodorant"])
            marque = st.text_input("Marque", value="MJS Collection")
            
        with col2:
            # PRIX LIBRE : L'utilisateur tape le prix exact ici
            prix = st.number_input("Prix d'achat (FCFA)", min_value=0, step=500, help="Entrez le prix exact payé")
            famille = st.selectbox("Famille olfactive", ["Floral", "Boisée", "Ambrée", "Gourmand", "Oriental", "Cuir", "Hespéridé", "Fougères"])
            quantite = st.number_input("Quantité", min_value=1, value=1)
            date = st.date_input("Date de l'achat")
            
        submit = st.form_submit_button("Valider l'enregistrement")
        
        if submit:
            if prix > 0:
                ajouter_parfum(nom, marque, type_p, prix, famille, genre, quantite, date)
                st.success(f"✅ {nom} enregistré avec un prix de {prix:,} FCFA.")
                st.rerun() # Rafraîchit les données pour les autres pages
            else:
                st.error("Veuillez indiquer un prix valide.")

# --- 2. PAGE ANALYSES & GRAPHIQUES ---
elif menu == "📊 Analyses & Graphiques":
    st.header("📊 Analyse Statistique des Ventes")
    
    if not df.empty:
        # Métriques rapides en haut
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Parfums", len(df))
        m2.metric("Stock Total", df['Stock'].sum())
        m3.metric("Valeur du Stock", f"{ (df['Prix'] * df['Stock']).sum() :,} F")
        
        st.markdown("---")
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.subheader("🏆 Top des Parfums par Volume")
            fig_bar = px.bar(df.groupby("Nom")["Stock"].sum().reset_index().sort_values("Stock", ascending=False), 
                             x="Stock", y="Nom", orientation='h',
                             color="Stock", color_continuous_scale='Viridis')
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_right:
            st.subheader("👫 Part Hommes vs Femmes")
            fig_pie = px.pie(df, names="Genre", hole=0.4,
                             color_discrete_map={'Femme': '#ff6b81', 'Homme': '#2c3e50'})
            st.plotly_chart(fig_pie, use_container_width=True)

        st.subheader("💰 Analyse des prix d'achat réels")
        # Ce graphique montre maintenant la distribution de tous les prix saisis
        fig_price = px.scatter(df, x="Date", y="Prix", size="Stock", color="Nom",
                               title="Historique des prix payés par parfum")
        st.plotly_chart(fig_price, use_container_width=True)
    else:
        st.warning("Aucune donnée disponible. Allez dans la section 'Collecte' pour commencer.")

# --- 3. PAGE BASE DE DONNÉES ---
elif menu == "🗄️ Base de données":
    st.header("🗄️ Inventaire et Historique")
    if not df.empty:
        st.dataframe(df.drop(columns=["ID"]), use_container_width=True)
        
        # Option de téléchargement CSV pour tes archives
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Exporter en Excel/CSV", data=csv, file_name="inventaire_mjs.csv", mime="text/csv")
    else:
        st.info("La base de données est vide.")