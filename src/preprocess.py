"""Prétraitement d'image avant OCR.

Trois niveaux, comparés dans `evaluate.py` :
  - "base"   : niveaux de gris + agrandissement (référence, sans traitement avancé)
  - "norm"   : + correction de l'éclairage (division par le fond estimé)
  - "robust" : + détection de la feuille et correction de perspective, + redressement fin (deskew)

Pas de binarisation : sur ces documents, le moteur LSTM de Tesseract lit mieux le gris normalisé
que du noir et blanc.
"""
import cv2
import numpy as np

MODES = ("base", "norm", "robust")
TARGET_W = 2300  # largeur cible en pixels (~3,5x les images de test) ; 4,5x dégradait l'arabe


def to_gray(img: np.ndarray) -> np.ndarray:
    return img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def _order_quad(pts: np.ndarray) -> np.ndarray:
    s, d = pts.sum(axis=1), np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)], pts[np.argmax(s)], pts[np.argmax(d)]], np.float32)


def rectify_page(gray: np.ndarray) -> np.ndarray:
    """Repère la feuille (grand quadrilatère clair sur fond plus sombre) et corrige la perspective.
    Si rien de fiable n'est trouvé, l'image est rendue telle quelle."""
    h, w = gray.shape
    blur = cv2.GaussianBlur(gray, (7, 7), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return gray
    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.5 * h * w:
        return gray
    approx = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
    if len(approx) != 4:
        return gray
    quad = _order_quad(approx.reshape(4, 2).astype(np.float32))
    if quad[:, 0].min() < 3 and quad[:, 1].min() < 3 and quad[:, 0].max() > w - 4 and quad[:, 1].max() > h - 4:
        return gray  # feuille déjà plein cadre
    tw = int(max(np.linalg.norm(quad[0] - quad[1]), np.linalg.norm(quad[3] - quad[2])))
    th = int(max(np.linalg.norm(quad[0] - quad[3]), np.linalg.norm(quad[1] - quad[2])))
    if tw < 0.5 * w or th < 0.5 * h:
        return gray
    dst = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], np.float32)
    M = cv2.getPerspectiveTransform(quad, dst)
    return cv2.warpPerspective(gray, M, (tw, th), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def flatten_illumination(gray: np.ndarray) -> np.ndarray:
    """Divise l'image par une estimation du fond (fermeture morphologique + flou) : supprime
    ombres, vignettage et dégradés qui font échouer un seuillage global."""
    k = max(15, (min(gray.shape) // 25) | 1)
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    bg = cv2.GaussianBlur(bg, (0, 0), k / 2)
    flat = cv2.divide(gray, np.maximum(bg, 1), scale=255)
    return cv2.normalize(flat, None, 0, 255, cv2.NORM_MINMAX)


def estimate_skew(gray: np.ndarray) -> float:
    """Angle (degrés) qui rend les lignes de texte les plus horizontales (profil de projection)."""
    small = cv2.GaussianBlur(cv2.resize(gray, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), (3, 3), 0)
    edges = cv2.Canny(small, 50, 150)
    h, w = edges.shape

    def score(angle: float) -> float:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        prof = cv2.warpAffine(edges, M, (w, h)).sum(axis=1).astype(np.float64)
        return float(np.sum(np.diff(prof) ** 2))

    coarse = max(range(-20, 21, 2), key=score)
    return max(np.arange(coarse - 2, coarse + 2.01, 0.25), key=score)


def deskew(gray: np.ndarray) -> np.ndarray:
    angle = estimate_skew(gray)
    if abs(angle) < 0.3:
        return gray
    h, w = gray.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def preprocess(img: np.ndarray, mode: str = "robust", target_w: int = TARGET_W) -> np.ndarray:
    if mode not in MODES:
        raise ValueError(f"mode inconnu : {mode!r} (attendu : {MODES})")
    gray = to_gray(img)
    if mode == "robust":
        gray = rectify_page(gray)
    if mode in ("norm", "robust"):
        gray = flatten_illumination(gray)
    if mode == "robust":
        gray = deskew(gray)
    scale = target_w / gray.shape[1]
    interp = cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA
    return cv2.resize(gray, None, fx=scale, fy=scale, interpolation=interp)
