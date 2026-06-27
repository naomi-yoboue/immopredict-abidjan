import streamlit as st
import pandas as pd
import joblib

st.set_page_config(
    page_title="Immopredict Abidjan",
    layout="centered"
)

st.markdown("""
    <style>
    .accueil {
        text-align: center;
        padding: 80px 20px;
    }
    .accueil h1 {
        font-size: 3.5em;
        font-weight: 900;
        color: #1a5276;
        margin-bottom: 10px;
    }
    .accueil p {
        font-size: 1.2em;
        color: #555555;
        margin-bottom: 40px;
    }
    .resultat {
        background-color: #1a5276;
        padding: 25px;
        border-radius: 10px;
        margin-top: 20px;
    }
    .resultat h2 {
        color: #ffffff;
        margin: 0;
    }
    .resultat p {
        color: #aed6f1;
        font-size: 0.85em;
        margin-top: 8px;
    }
    </style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "acceuil"

if st.session_state.page == "acceuil":
    st.markdown("""
        <div class="accueil">
            <h1>Immopredict Abidjan</h1>
            <p>Bienvenue ! Ici vous trouverez une estimation du prix de la maison que vous recherchez à Abidjan.</p>
        </div>
""", unsafe_allow_html=True)
    
    col1, col2, col3= st.columns([1, 2, 1])
    with col2:
        if st.button("Découvrir", use_container_width=True):
            st.session_state.page = "estimation"
            st.rerun()

elif st.session_state.page == "estimation":
    st.markdown("## Immopredict Abidjan")
    st.markdown("### Caractéristique du bien")
    rf = joblib.load("modele_random_forest.pkl")
    le_commune = joblib.load("encodeur_commune.pkl")
    le_cat = joblib.load("encodeur_categorie.pkl")

    noms_categories = {
        "appartements": "Appartement",
        "appartements-meubles": "Appartement meublé",
        "chambres": "Chambre",
        "villas": "Villa",
    }

    col1, col2 =st.columns(2)

    with col1:
        commune = st.selectbox("Commune", le_commune.classes_)
        nbre_pieces = st.number_input(
            "Nombre de pièces", min_value=1, max_value=20, value=3
        )
        acces_bitume = st.radio(
            "Accès voie bitumée ?", [0, 1],
            format_func=lambda x: "oui" if x == 1 else "Non"
        )

    with col2:
        categorie_affichee = st.selectbox(
            "Type de bien", list(noms_categories.values())
        )
        nbre_sdb = st.number_input(
            "Nombre de salles de bain", min_value=1, max_value=10, value=2
        )
        zone_inondable = st.radio(
            "Zone inondable ?", [0, 1],
            format_func=lambda x: "oui" if x == 1 else "Non"
        )
    
    st.markdown("---")

    if st.button("Estimer le loyer", use_container_width=True):
        categorie_slug = [
           k for k, v in noms_categories.items()
           if v == categorie_affichee
        ][0]
        commune_enc = le_commune.transform([commune])[0]
        cat_enc = le_cat.transform([categorie_slug])[0]

        X = pd.DataFrame([{
            "Commune": commune_enc,
            "Nbre_Pieces": nbre_pieces,
            "Nbre_Salles_Bain": nbre_sdb,
            "Acces_Bitume": acces_bitume,
            "Zone_Inondable": zone_inondable,
            "Categorie_Source": cat_enc,
        }])

        prediction = rf.predict(X)[0]
        marge = prediction * 0.25
        borne_base = int(prediction - marge)
        borne_haute = int(prediction + marge)
    
        st.markdown(f"""
        <div class="resultat">
            <h2>{int(prediction):,} FCFA / mois</h2>
            <p><i>Estimation indicative basée sur les données du marché locatif abidjanais</i></p>
            </div>
        """.replace(",", " "), unsafe_allow_html=True)

    st.markdown("---")

    if st.button("Retour à l'accueil"):
        st.session_state.page = "acceuil"
        st.rerun()

st.markdown(
    "<p style='text_align:center; color:gray; font-size:0.8em;>"
    "Immopredict Abidjan - Projet de fin de formation EPIETCH CI 2026"
    "</p>",
    unsafe_allow_html=True
)