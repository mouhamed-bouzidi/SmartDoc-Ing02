"""OCR + extraction par règles : nom de l'entreprise, matricule fiscal, adresse.

Principe (la fiche est un tableau « libellé | valeur ») :
  1. Prétraitement (voir preprocess.py) puis OCR Tesseract mot par mot, avec positions.
  2. On reconstruit le tableau d'après la GÉOMÉTRIE : rangées = mots au même niveau vertical ;
     colonnes = séparées par la bande verticale vide entre libellés et valeurs.
     Avantage sur la lecture ligne à ligne : en arabe (écriture de droite à gauche), l'ordre des
     mots renvoyé par Tesseract varie selon la qualité de l'image (le libellé passe parfois
     après la valeur) ; les positions, elles, ne mentent pas.
  3. Chaque libellé est rapproché d'une liste de libellés connus par similarité floue.
     Une valeur sur deux lignes (adresse, raison sociale) est recollée : rangée suivante sans libellé.
  4. Matricule fiscal : relecture ciblée de la zone de la valeur (chiffres et majuscules seulement),
     puis validation par expression régulière (7 chiffres + lettre clé).

Usage :  python src/extract.py document-fr.png [fra|ara]   (la langue est détectée si omise)
"""
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import cv2
import numpy as np
import pytesseract

from ocr_engine import ROOT, read_image
from preprocess import preprocess

# Libellés connus. Liste fermée : c'est une limite assumée (voir README). Les libellés « autres »
# servent à reconnaître la fin d'une valeur multi-lignes et à éviter les confusions
# (« Nom commercial » n'est pas « Raison sociale »).
LABELS = {
    "fr": {
        "nom_entreprise": ["raison sociale", "denomination sociale", "nom de l'entreprise"],
        "matricule_fiscal": ["n d'immatriculation fiscale", "matricule fiscal", "identifiant fiscal"],
        "adresse": ["adresse", "adresse du siege", "siege social"],
        "_autres": [
            "n d'immatriculation au registre de commerce", "etat du registre",
            "date debut d'activite", "n de gestion", "nom commercial", "sigle",
            "forme juridique", "capital en dinar tunisien", "duree", "date d'immatriculation",
            "greffe", "activite", "objet de l'activite principale", "code activite principale",
            "les dirigeants", "historique de l'entreprise", "identite",
        ],
    },
    "ar": {
        "nom_entreprise": ["اسم الشركة الجماعي", "اسم الشركة", "اسم المؤسسة", "التسمية الاجتماعية"],
        "matricule_fiscal": ["رقم المعرف الجبائي", "المعرف الجبائي"],
        "adresse": ["عنوان المقر", "العنوان", "المقر الاجتماعي"],
        "_autres": [
            "رقم السجل التجاري", "حالة السجل التجاري", "تاريخ بداية النشاط", "رقم التصرف الداخلي",
            "الاسم التجاري", "العلامة", "النظام القانوني", "قيمة راس المال بالدينار التونسي",
            "مدة الشركة", "تاريخ التسجيل", "المحكمة الابتدائية", "نوع النشاط",
            "موضوع النشاط الاصلي", "رمز النشاط الاصلي", "المسيرون", "التقييدات", "التعريف",
        ],
    },
}
ALL_LABELS = {lang: [(f, lab) for f, labs in g.items() for lab in labs] for lang, g in LABELS.items()}
LANG_CODE = {"fra": "fr", "ara": "ar"}
TESS_LANG = {"fr": "fra", "ar": "ara+eng"}

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
BIDI_MARKS = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")
# Matricule fiscal tunisien : 7 chiffres + lettre clé, éventuellement /TVA/catégorie/établissement.
MF_RE = re.compile(r"(\d{7})\s*/?\s*([A-Z])(?:\s*/\s*[A-Z]){0,2}(?:\s*/\s*\d{3})?")


# --------------------------------------------------------------------------- OCR
def ocr_words(img: np.ndarray, tess_lang: str, psm: int = 6) -> tuple[list[dict], float]:
    """Mots avec boîtes englobantes + confiance moyenne des mots (pas une confiance par champ)."""
    d = pytesseract.image_to_data(img, lang=tess_lang, config=f"--oem 1 --psm {psm}",
                                  output_type=pytesseract.Output.DICT)
    words, confs = [], []
    for i, txt in enumerate(d["text"]):
        t = BIDI_MARKS.sub("", txt).strip()
        conf = float(d["conf"][i])
        if not t or conf < 0:
            continue
        x0, y0, w, h = d["left"][i], d["top"][i], d["width"][i], d["height"][i]
        words.append({"t": t, "x0": x0, "y0": y0, "x1": x0 + w, "y1": y0 + h,
                      "cx": x0 + w / 2, "cy": y0 + h / 2, "h": h})
        confs.append(conf)
    return words, (round(float(np.mean(confs)), 2) if confs else 0.0)


def detect_language(img: np.ndarray) -> str:
    text = pytesseract.image_to_string(img, lang="ara+fra", config="--oem 1 --psm 6")
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    latin = len(re.findall(r"[A-Za-zÀ-ÿ]", text))
    return "ar" if arabic > latin else "fr"


# --------------------------------------------------------------------------- normalisation
def norm(s: str) -> str:
    """Pour comparer : sans accents ni diacritiques, alef/ya/ta marbuta unifiés, minuscules."""
    s = BIDI_MARKS.sub("", s.translate(ARABIC_DIGITS))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub("[أإآٱ]", "ا", s).replace("ى", "ي").replace("ـ", "").replace("ة", "ه")
    s = s.replace("’", "'").replace("°", "").replace("º", "").replace("ª", "")
    s = re.sub(r"[:：|_*]", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def clean(s: str | None) -> str:
    """Nettoyage léger d'une valeur (espaces, marques bidi, ponctuation de bord)."""
    s = BIDI_MARKS.sub("", s or "")
    return re.sub(r"\s+", " ", s).strip(" :.-|_—*")


# --------------------------------------------------------------------------- mise en page
def group_rows(words: list[dict]) -> list[list[dict]]:
    """Regroupe les mots en rangées d'après leur centre vertical."""
    if not words:
        return []
    thr = 0.6 * float(np.median([w["h"] for w in words]))
    rows, cur = [], []
    for w in sorted(words, key=lambda w: w["cy"]):
        if cur and w["cy"] - np.mean([c["cy"] for c in cur]) > thr:
            rows.append(cur)
            cur = []
        cur.append(w)
    if cur:
        rows.append(cur)
    return rows


def find_gutter(img: np.ndarray, lang: str) -> float:
    """x de la frontière entre colonne « libellé » et colonne « valeur », par projection de l'encre
    sur le corps du tableau : plus longue bande verticale quasi vide au centre de la page.
    La colonne des valeurs est celle dont le bord est aligné (à gauche en français, à droite en
    arabe) ; les libellés ont un bord irrégulier. La frontière est donc placée juste à côté du
    bord de la colonne des valeurs."""
    H, W = img.shape
    ink = (img[int(0.34 * H):int(0.70 * H), :] < 150).astype(np.float32)
    cov = cv2.GaussianBlur(ink.sum(axis=0).reshape(1, -1), (0, 0), sigmaX=3).ravel()
    lo, hi = int(0.36 * W), int(0.70 * W)
    seg = cov[lo:hi]
    thr = seg.min() + 0.08 * (seg.max() - seg.min())
    best, start = None, None
    for i, quiet in enumerate(list(seg <= thr) + [False]):
        if quiet and start is None:
            start = i
        elif not quiet and start is not None:
            if best is None or i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    if best is None:
        return W / 2
    margin = 0.012 * W
    return lo + best[1] - margin if lang == "fr" else lo + best[0] + margin


def match_label(text: str, lang: str, threshold: float = 0.72):
    """Libellé connu le plus proche du texte de la cellule « libellé » -> (champ, score) ou None.
    Deux critères : similarité de la chaîne entière, ou, quand l'OCR a abîmé un mot du libellé
    (« رقم المعرف Lal »), proportion de mots du libellé retrouvés — acceptée seulement si elle
    départage nettement le meilleur libellé du suivant."""
    t = norm(text)
    if len(t) < 3:
        return None
    toks = t.split()
    scored = []
    for f, lab in ALL_LABELS[lang]:
        lab_n = norm(lab)
        ratio = SequenceMatcher(None, t, lab_n).ratio()
        lw = lab_n.split()
        hit = sum(1 for w in lw if max((SequenceMatcher(None, w, x).ratio() for x in toks), default=0) >= 0.8)
        scored.append((f, ratio, hit / len(lw), len(lw)))
    f, ratio, _, _ = max(scored, key=lambda x: x[1])
    if ratio >= threshold:
        return f, ratio
    ranked = sorted(scored, key=lambda x: (x[2], x[3]), reverse=True)
    top = ranked[0]
    runner = max((x[2] for x in ranked[1:] if x[0] != top[0]), default=0.0)
    if top[2] >= 0.6 and top[3] >= 3 and top[2] - runner >= 0.2:
        return top[0], top[2]
    return None


def build_table(words: list[dict], img: np.ndarray, lang: str) -> list[dict]:
    """Rangées {label_text, label, value_words (ordre logique de lecture), cy, has_label_words}."""
    gutter = find_gutter(img, lang)
    rtl = lang == "ar"
    table = []
    for row in group_rows(words):
        lab = [w for w in row if (w["cx"] > gutter) == rtl]
        val = [w for w in row if (w["cx"] > gutter) != rtl]
        key = (lambda w: -w["x0"]) if rtl else (lambda w: w["x0"])
        lab, val = sorted(lab, key=key), sorted(val, key=key)
        lab_text = " ".join(w["t"] for w in lab if not re.fullmatch(r"[:：|]+", w["t"]))
        table.append({
            "label_text": lab_text,
            "label": match_label(lab_text, lang) if lab else None,
            "value_words": [w for w in val if not re.fullmatch(r"[:：|_.\-]+", w["t"])],
            "cy": float(np.mean([w["cy"] for w in row])),
            "has_label_words": bool(lab),
        })
    return table


def find_field(table: list[dict], field: str) -> tuple[str | None, list[dict]]:
    """(texte, mots) de la valeur d'un champ, y compris si elle continue sur la rangée suivante."""
    cands = [(i, r["label"][1]) for i, r in enumerate(table) if r["label"] and r["label"][0] == field]
    if not cands:
        return None, []
    i = max(cands, key=lambda c: c[1])[0]
    words = list(table[i]["value_words"])
    spacing = np.median(np.diff([r["cy"] for r in table])) if len(table) > 1 else 0
    j = i + 1
    while (j < len(table) and not table[j]["has_label_words"] and table[j]["value_words"]
           and table[j]["cy"] - table[j - 1]["cy"] < 1.6 * spacing):
        words += table[j]["value_words"]
        j += 1
    return " ".join(w["t"] for w in words), words


# --------------------------------------------------------------------------- matricule fiscal
def parse_matricule(text: str) -> str | None:
    t = BIDI_MARKS.sub("", (text or "").translate(ARABIC_DIGITS)).upper()
    m = MF_RE.search(t)
    return re.sub(r"\s+", "", m.group(0)) if m else None


def second_pass_matricule(img: np.ndarray, value_words: list[dict]) -> str | None:
    """Relit uniquement la zone de la valeur, avec un jeu de caractères restreint : plus fiable
    que la passe générale, surtout dans un document arabe."""
    if not value_words:
        return None
    pad = 8
    x0 = max(min(w["x0"] for w in value_words) - pad, 0)
    x1 = min(max(w["x1"] for w in value_words) + pad, img.shape[1])
    y0 = max(min(w["y0"] for w in value_words) - pad, 0)
    y1 = min(max(w["y1"] for w in value_words) + pad, img.shape[0])
    crop = cv2.copyMakeBorder(img[y0:y1, x0:x1], 20, 20, 20, 20, cv2.BORDER_REPLICATE)
    cfg = "--oem 1 --psm 7 -c tessedit_char_whitelist=0123456789ABCDEFGHJKLMNPQRSTVWXYZ/"
    return parse_matricule(pytesseract.image_to_string(crop, lang="eng", config=cfg))


# --------------------------------------------------------------------------- extraction
def fix_roman(v: str) -> str:
    """« Charguia Il » -> « Charguia II » : confusion fréquente I/l des chiffres romains après un
    nom propre. Heuristique."""
    return re.sub(r"([A-ZÀ-Ý][a-zà-ÿ]+) I[l1|]\b", r"\1 II", v)


def extract_full(path, lang: str | None = None, mode: str = "robust") -> dict:
    """lang : 'fra', 'ara' ou None (détection automatique)."""
    img = preprocess(read_image(path), mode=mode)
    code = LANG_CODE.get(lang) or detect_language(img)
    words, confidence = ocr_words(img, TESS_LANG[code])
    table = build_table(words, img, code)

    nom, _ = find_field(table, "nom_entreprise")
    adr, _ = find_field(table, "adresse")
    mf_text, mf_words = find_field(table, "matricule_fiscal")
    all_text = " ".join(w["t"] for w in words)
    mf = second_pass_matricule(img, mf_words) or parse_matricule(mf_text) or parse_matricule(all_text)

    if code == "ar":  # valeurs arabes : on écarte le bruit latin isolé que l'OCR invente parfois
        keep = lambda v: " ".join(t for t in (v or "").split() if re.search(r"[\u0600-\u06FF0-9]", t))
        nom, adr = keep(nom), keep(adr)
    adr = clean(adr) or None
    fields = {
        "nom_entreprise": clean(nom) or None,
        "matricule_fiscal": mf,
        "adresse": fix_roman(adr) if adr and code == "fr" else adr,
    }
    raw = "\n".join(f"{r['label_text']} || {' '.join(w['t'] for w in r['value_words'])}" for r in table)
    return {"fields": fields, "raw_text": raw, "ocr_confidence": confidence, "lang": code}


def extract(path, lang: str | None = "fra", mode: str = "robust", psm: int = 6):
    """Interface simple : (champs, texte brut). `psm` est conservé pour compatibilité."""
    r = extract_full(path, lang, mode)
    return r["fields"], r["raw_text"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    lang = sys.argv[2] if len(sys.argv) > 2 else None
    path = Path(name) if Path(name).exists() else ROOT / "documents" / name
    result = extract_full(path, lang)

    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    (out / f"{path.stem}.json").write_text(
        json.dumps(result["fields"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result["fields"], ensure_ascii=False, indent=2))
