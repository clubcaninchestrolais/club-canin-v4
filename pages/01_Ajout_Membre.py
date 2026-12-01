import streamlit as st
from supabase_rest import supabase, log_action
from datetime import date
# 🔒 Sécurité : vérifier la session AVANT tout
if "connected" not in st.session_state or not st.session_state["connected"]:
    st.switch_page("pages/login.py")

st.set_page_config(page_title="Ajout membre", page_icon="👤")
st.title("👤 Ajouter un membre")

# ---------------------------------------------------------
# Protection anti double-clic + message persistant
# ---------------------------------------------------------
if st.session_state.get("membre_ajoute", False):
    st.success(st.session_state["membre_ajoute"])
    st.session_state["membre_ajoute"] = False
    st.stop()

# ---------------------------------------------------------
# Formulaire simple
# ---------------------------------------------------------
nom = st.text_input("Nom")
prenom = st.text_input("Prénom")
email = st.text_input("Email")
telephone = st.text_input("Téléphone")
telephone2 = st.text_input("Téléphone 2")

adresse = st.text_input("Adresse")

code_postal = st.text_input("Code postal")

ville = st.text_input("Ville")

assurance = st.text_input("Assurance")

police_assurance = st.text_input("N° police assurance")

remarques = st.text_area("Remarques")
statut = st.selectbox(
    "Statut du membre",
    ["normal", "benevole"]
)

# ---------------------------------------------------------
# Bouton d'ajout
# ---------------------------------------------------------
if st.button("Ajouter le membre"):
    if not prenom or not nom:
        st.error("Le prénom et le nom sont obligatoires.")
        st.stop()

    # Insertion du membre
    nouveau = supabase.table("membres").insert({
        "prenom": prenom,
        "nom": nom,
        "email": email,
        "telephone": telephone,
        "telephone2": telephone2,
        "adresse": adresse,
        "code_postal": code_postal,
        "ville": ville,
        "assurance": assurance,
        "police_assurance": police_assurance,
        "remarques": remarques,
        "statut": statut,
        "date_inscription": date.today().isoformat(),
        "actif": True,
        "archive": False
}).execute() 

    if not nouveau.data:
        st.error("Erreur lors de l'ajout du membre.")
        st.stop()

    membre_id = nouveau.data[0]["id"]

    # ---------------------------------------------------------
    # 🔍 Audit log avec identification de l'utilisateur
    # ---------------------------------------------------------
    log_action(
        "Ajout membre",
        f"{prenom} {nom} — utilisateur : {st.session_state.get('username', 'inconnu')}"
    )

    # ---------------------------------------------------------
    # LOGIQUE AUTOMATIQUE : bénévole = gratuit
    # ---------------------------------------------------------
    if statut == "benevole":

        # Cotisation gratuite
        supabase.table("cotisations").upsert({
            "membre_id": membre_id,
            "date_expiration": "2035-01-01",
            "type": "gratuit",
            "statut": "gratuit",
            "montant": 0,
            "paye": True,
            "mode_de_paiement": "gratuit"
        }).execute()

        # Abonnement gratuit illimité
        supabase.table("abonnements").upsert({
            "membre_id": membre_id,
            "actif": True,
            "seances_total": -1,
            "seances_restantes": -1,
            "type": "gratuit"
        }).execute()

        st.session_state["membre_ajoute"] = (
            "Membre bénévole ajouté avec cotisation + abonnement gratuits !"
        )
        st.rerun()

    # ---------------------------------------------------------
    # Cas normal
    # ---------------------------------------------------------
    st.session_state["membre_ajoute"] = "Membre ajouté avec succès."
    st.rerun()

