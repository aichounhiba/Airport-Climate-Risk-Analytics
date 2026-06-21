import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- 1. CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Airport Climate Risk Analytics",
    page_icon="✈️",
    layout="wide"
)

# Style CSS aux couleurs de l'aviation (Rouge et Blanc)
st.markdown("""
    <style>
    .main { background-color: #ffffff; }
    h1, h2, h3 { color: #D32F2F; font-family: 'Arial', sans-serif; }
    div[data-testid="stMetricValue"] { color: #B71C1C; }
    .stTabs [data-baseweb="tab"] { font-size: 16px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

st.title("✈️ Airport Climate Risk Analytics & Parametric Insurance")
st.subheader("Modélisation stochastique des risques climatiques et tarification d'assurance")
st.write("---")

# --- 2. GENERATION DE DONNEES STOCHASTIQUES ---
@st.cache_data
def generate_airport_data():
    np.random.seed(42)
    dates = pd.date_range(start="1996-01-01", end="2026-01-01", freq="D")
    n_days = len(dates)
    
    # Vent normal (Loi de Weibull)
    base_wind = np.random.weibull(a=2, size=n_days) * 25  
    
    # Événements extrêmes (Loi de Pareto)
    is_extreme = np.random.binomial(n=1, p=0.005, size=n_days) 
    extreme_winds = (np.random.pareto(a=3, size=n_days) + 1) * 65
    
    final_wind = np.where(is_extreme == 1, extreme_winds, base_wind)
    
    # Pertes financières réelles de l'aéroport au-delà de 75 km/h
    losses = np.where(final_wind > 75, (final_wind - 75) ** 2 * 180000, 0)
    
    df = pd.DataFrame({
        "Date": dates,
        "Vitesse_Vent_kmh": final_wind,
        "Perte_Financiere_DZD": losses
    })
    return df

df_data = generate_airport_data()

# --- 3. CREATION DES ONGLETS ---
tab1, tab2, tab3 = st.tabs(["📊 Données Historiques", "🧮 Analyse Actuarielle du Risque", "💰 Tarification Assurance Paramétrique"])

# --- ONGLET 1 : DONNÉES HISTORIQUES ---
with tab1:
    st.write("### Historique des indicateurs de l'infrastructure (1996 - 2026)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Observations (Jours)", f"{len(df_data):,}")
    with col2:
        st.metric("Vitesse max enregistrée", f"{df_data['Vitesse_Vent_kmh'].max():.2f} km/h")
    with col3:
        st.metric("Jours avec sinistres réels", f"{len(df_data[df_data['Perte_Financiere_DZD'] > 0]):,}")
    
    st.write("#### Aperçu des données d'exploitation quotidienne")
    st.dataframe(df_data.head(15), use_container_width=True)

# --- ONGLET 2 : ANALYSE DU RISQUE (VaR & TVaR) ---
with tab2:
    st.write("### 🧮 Calcul des Métriques de Risque Financier Réglementaires")
    pertes = df_data[df_data["Perte_Financiere_DZD"] > 0]["Perte_Financiere_DZD"]
    
    if len(pertes) > 0:
        confiance = st.slider("Niveau de confiance de la VaR (%)", min_value=90.0, max_value=99.9, value=99.0, step=0.1) / 100.0
        
        var_loss = np.quantile(pertes, confiance)
        tvar_loss = pertes[pertes >= var_loss].mean()
        
        col_risk1, col_risk2 = st.columns(2)
        with col_risk1:
            st.metric(f"Value at Risk (VaR {confiance*100:.1f}%)", f"{var_loss:,.2f} DZD")
        with col_risk2:
            st.metric(f"Tail Value at Risk (TVaR {confiance*100:.1f}%)", f"{tvar_loss:,.2f} DZD")
            
        fig = px.histogram(pertes, nbins=50, title="Distribution des Pertes Financières", color_discrete_sequence=['#D32F2F'])
        fig.add_vline(x=var_loss, line_width=3, line_dash="dash", line_color="black", annotation_text="VaR")
        fig.add_vline(x=tvar_loss, line_width=3, line_dash="dot", line_color="blue", annotation_text="TVaR")
        st.plotly_chart(fig, use_container_width=True)

# --- ONGLET 3 : PRICING DE L'ASSURANCE PARAMÉTRIQUE ---
with tab3:
    st.write("### 💰 Structuration du Contrat d'Assurance Indexée")
    st.write("L'indemnisation se déclenche automatiquement dès que la vitesse du vent dépasse le seuil défini (Trigger).")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        trigger = st.number_input("Seuil de déclenchement (Trigger en km/h)", min_value=60, max_value=120, value=80, step=5)
    with col_p2:
        capital_max = st.number_input("Capital Maximum Assuré (DZD)", min_value=1_000_000, max_value=100_000_000, value=20_000_000, step=5_000_000)
    with col_p3:
        chargement = st.slider("Marge commerciale de l'assureur (%)", min_value=5, max_value=30, value=15) / 100.0

    # Simulation des paiements de l'assurance paramétrique sur l'historique
    # Si vent > trigger, l'assurance paie proportionnellement jusqu'au capital max
    payouts = np.where(df_data["Vitesse_Vent_kmh"] > trigger, 
                       np.minimum((df_data["Vitesse_Vent_kmh"] - trigger) * (capital_max / 30), capital_max), 
                       0)
    
    total_payouts = np.sum(payouts)
    nombre_declenchements = np.sum(payouts > 0)
    
    # Calcul actuariel des primes (Annualisé sur 30 ans)
    prime_pure_annuelle = total_payouts / 30
    prime_chargee_annuelle = prime_pure_annuelle * (1 + chargement)
    
    st.write("---")
    st.write("#### ⚖️ Résultats de la Tarification Actuarielle")
    col_res1, col_res2, col_res3 = st.columns(3)
    with col_res1:
        st.metric("Nombre de déclenchements (en 30 ans)", f"{nombre_declenchements} fois")
    with col_res2:
        st.metric("Prime Pure Annuelle", f"{prime_pure_annuelle:,.2f} DZD")
    with col_res3:
        st.metric("Prime Totale Chargée (À payer)", f"{prime_chargee_annuelle:,.2f} DZD")

    # Graphique comparatif : Pertes réelles vs Remboursements Assurance
    df_compare = pd.DataFrame({
        "Date": df_data["Date"],
        "Pertes Réelles de l'Aéroport": df_data["Perte_Financiere_DZD"],
        "Remboursement de l'Assurance": payouts
    }).set_index("Date")
    
    # Filtrer uniquement les dates où il y a eu une activité pour le graphique
    df_compare_filtered = df_compare[(df_compare["Pertes Réelles de l'Aéroport"] > 0) | (df_compare["Remboursement de l'Assurance"] > 0)]
    
    fig_compare = px.line(df_compare_filtered, title="Efficacité de la Couverture : Pertes vs Remboursements", color_discrete_sequence=['#D32F2F', '#00E676'])
    st.plotly_chart(fig_compare, use_container_width=True)