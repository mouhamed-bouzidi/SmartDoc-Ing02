import sys
from pathlib import Path

import cv2
import pytesseract

# Chemin de Tesseract sous Windows 
WIN_PATH = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if WIN_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(WIN_PATH)

ROOT = Path(__file__).resolve().parent.parent  


def read_image(path):
    """Charge l'image. OpenCV renvoie None (sans erreur) si le fichier est introuvable."""
    img = cv2.imread(str(path))
    if img is None:
        raise FileNotFoundError(f"Image introuvable ou illisible : {path}")
    return img


def ocr(img, lang, psm=6):
    """Lit le texte de l'image avec Tesseract."""
    config = f"--oem 1 --psm {psm}"
    return pytesseract.image_to_string(img, lang=lang, config=config)


if __name__ == "__main__":
    # Usage : python src/ocr_engine.py document-fr.png fra
    name, lang = sys.argv[1], sys.argv[2]
    img = read_image(ROOT / "documents" / name)
    text = ocr(img, lang)

    out = ROOT / "outputs" / f"{Path(name).stem}_raw.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"\n--- texte sauvegardé dans {out} ---")