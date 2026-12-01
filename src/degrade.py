import random

import cv2
import numpy as np

from ocr_engine import read_image, ROOT

LIGHT = dict(persp=0.005, rot=1, noise=(0, 2), jpeg=(90, 98))
N = 3
BG = (190, 190, 190)  # fond gris autour de la feuille (table, bureau...)


def degrade(img, seed):
    p = LIGHT
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    h, w = img.shape[:2]

    # 1. perspective : le téléphone n'est jamais parfaitement parallèle au document
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    jitter = [[rng.uniform(-p["persp"], p["persp"]) * w,
               rng.uniform(-p["persp"], p["persp"]) * h] for _ in range(4)]
    dst = src + np.float32(jitter)
    img = cv2.warpPerspective(img, cv2.getPerspectiveTransform(src, dst), (w, h), borderValue=BG)

    # 2. légère rotation
    R = cv2.getRotationMatrix2D((w / 2, h / 2), rng.uniform(-p["rot"], p["rot"]), 1.0)
    img = cv2.warpAffine(img, R, (w, h), borderValue=BG)

    # 3. éclairage inégal (dégradé d'un côté à l'autre)
    grad = np.tile(np.linspace(rng.uniform(0.7, 1.0), rng.uniform(0.9, 1.1), w), (h, 1))
    img = np.clip(img * grad[:, :, None], 0, 255).astype(np.uint8)

    # 4. bruit léger du capteur
    img = np.clip(img + nrng.normal(0, rng.uniform(*p["noise"]), img.shape), 0, 255).astype(np.uint8)

    # 5. compression JPEG légère
    _, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, rng.randint(*p["jpeg"])])
    return cv2.imdecode(enc, 1)


if __name__ == "__main__":
    out_dir = ROOT / "documents" / "degraded"
    out_dir.mkdir(exist_ok=True)
    for source in sorted((ROOT / "documents").glob("document-*.png")):
        img = read_image(source)
        for i in range(N):
            output = out_dir / f"{source.stem}_light_{i:02d}.jpg"
            cv2.imwrite(str(output), degrade(img, i))
        print(f"{source.name} : {N} variantes light générées")
