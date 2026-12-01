"""Pipeline adaptatif : essaie plusieurs prétraitements et retient le résultat le mieux noté."""
from extract import extract_full

PIPELINES = ["base", "norm", "robust"]
FIELD_KEYS = ("nom_entreprise", "matricule_fiscal", "adresse")


def rank_result(fields, confidence):
    """Score heuristique (pas un modèle entraîné) : confiance OCR moyenne + complétude des champs
    + un signal simple sur la forme du matricule fiscal (au moins 7 caractères alphanumériques)."""
    present = sum(bool(fields.get(k)) for k in FIELD_KEYS)
    completeness = present / len(FIELD_KEYS)
    fiscal = fields.get("matricule_fiscal") or ""
    fiscal_ok = 1.0 if len("".join(ch for ch in fiscal if ch.isalnum())) >= 7 else 0.0
    return round(0.65 * confidence + 25 * completeness + 10 * fiscal_ok, 2)


def analyze_document(path, lang="fra", pipelines=None):
    """lang : 'fra' ou 'ara'. Renvoie {'best': ..., 'candidates': [...]}."""
    candidates = []
    for mode in pipelines or PIPELINES:
        r = extract_full(path, lang, mode)
        candidates.append({
            "pipeline": mode,
            "fields": r["fields"],
            "raw_text": r["raw_text"],
            "ocr_confidence": r["ocr_confidence"],
            "score": rank_result(r["fields"], r["ocr_confidence"]),
        })
    best = max(candidates, key=lambda item: item["score"])
    return {"best": best, "candidates": candidates}
