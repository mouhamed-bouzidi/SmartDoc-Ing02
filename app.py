from pathlib import Path
import sys
import json
import tempfile

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from adaptive import analyze_document


st.set_page_config(page_title="SmartDoc AI", layout="wide")

# Changement de police uniquement
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap');
    html, body, .stApp, p, label, h1, h2, h3, input, textarea, button {
        font-family: 'IBM Plex Sans', 'IBM Plex Sans Arabic', sans-serif;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("SmartDoc AI")
st.caption("Extraction de fiches d'entreprise · Français / العربية · OCR local")
st.write("Importez une fiche. SmartDoc teste plusieurs prétraitements et choisit le résultat le mieux noté selon la confiance OCR et la complétude des champs.")

with st.sidebar:
    st.header("Configuration")
    lang_label = st.selectbox("Langue du document", ["Français", "العربية"])
    lang_code = "fra" if lang_label == "Français" else "ara"
    st.caption("Tesseract doit être installé localement avec la langue sélectionnée.")

uploaded = st.file_uploader("Choisir une image", type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"])
if uploaded:
    col_img, col_result = st.columns([1, 1.15], gap="large")
    with col_img:
        st.subheader("Document fourni")
        st.image(uploaded, use_container_width=True)
    if st.button("Analyser le document", type="primary", use_container_width=True):
        suffix = Path(uploaded.name).suffix or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getvalue())
            tmp_path = Path(tmp.name)
        try:
            with st.spinner("Test des pipelines OCR en cours…"):
                result = analyze_document(tmp_path, lang=lang_code)
            st.session_state["smartdoc_result"] = result
            st.session_state["smartdoc_filename"] = uploaded.name
        except Exception as exc:
            st.error(f"Analyse impossible : {exc}")
        finally:
            tmp_path.unlink(missing_ok=True)
    result = st.session_state.get("smartdoc_result")
    if result:
        best = result["best"]
        with col_result:
            st.subheader("Extraction")
            st.success(f"Pipeline retenu : {best['pipeline']}")
            st.metric("Confiance OCR moyenne (tokens)", f"{best['ocr_confidence']:.1f}%")
            fields = best["fields"]
            for label, key in [("Nom de l'entreprise", "nom_entreprise"), ("Matricule fiscal", "matricule_fiscal"), ("Adresse", "adresse")]:
                value = fields.get(key)
                st.text_input(label, value=value or "", disabled=True, key=f"view_{key}")
                if not value:
                    st.warning(f"Champ manquant : {label} — vérification manuelle recommandée.")
            payload = {"document": st.session_state.get("smartdoc_filename"), "langue": lang_label, "pipeline": best["pipeline"], "ocr_confidence": best["ocr_confidence"], "fields": fields}
            st.download_button("Télécharger le JSON", json.dumps(payload, ensure_ascii=False, indent=2), file_name="smartdoc_result.json", mime="application/json")
        with st.expander("Comparer les pipelines testés"):
            st.dataframe([{"Pipeline": c["pipeline"], "Score": c["score"], "Confiance OCR": c["ocr_confidence"], "Champs extraits": sum(bool(v) for v in c["fields"].values())} for c in result["candidates"]], use_container_width=True, hide_index=True)
        with st.expander("Texte OCR brut du meilleur pipeline"):
            st.text(best["raw_text"])
        st.info("Le score et la confiance Tesseract sont indicatifs. Ils ne remplacent pas la vérification des valeurs extraites.")
else:
    st.session_state.pop("smartdoc_result", None)
    st.session_state.pop("smartdoc_filename", None)

st.divider()
st.caption("Prototype local · Données de démonstration fictives · SmartDoc AI")
