"""Évaluation sur tout le jeu de test (documents/ + documents/degraded/) avec vérité terrain.

Usage :
    python src/evaluate.py                       # pipeline "robust" (rapide, ~10 s par image)
    python src/evaluate.py --modes base,norm,robust   # compare les prétraitements
    python src/evaluate.py --adaptive            # reproduit le choix automatique de l'application

Trois mesures par champ :
  - exact (strict)   : égalité exacte après nettoyage des espaces
  - exact (tolérant) : égalité après normalisation (ponctuation « , . ، » et espaces ignorés)
  - CER              : taux d'erreur par caractère (distance de Levenshtein / longueur attendue)

Écrit outputs/metrics.md, outputs/metrics.json et outputs/predictions.json (UTF-8).
"""
import argparse
import json
import re
from collections import defaultdict

from rapidfuzz.distance import Levenshtein

from adaptive import analyze_document
from extract import clean, extract_full, norm
from ocr_engine import ROOT

FIELDS = ["nom_entreprise", "matricule_fiscal", "adresse"]
LABELS = {"nom_entreprise": "Nom entreprise", "matricule_fiscal": "Matricule fiscal", "adresse": "Adresse"}
LANG_NAME = {"fra": "Français", "ara": "Arabe"}


def tolerant(s: str) -> str:
    return re.sub(r"[\s.,،;:]+", " ", norm(s)).strip()


def cer(pred: str, gold: str) -> float:
    return Levenshtein.distance(pred, gold) / max(1, len(gold))


def list_images():
    docs = ROOT / "documents"
    paths = sorted(docs.glob("document-*.png")) + sorted((docs / "degraded").glob("document-*.jpg"))
    for p in paths:
        base = p.stem.split("_")[0]  # document-fr / document-ar
        yield p, base + ".png", ("ara" if base.endswith("-ar") else "fra"), ("propre" if p.suffix == ".png" else "dégradée")


def summarize(cells):
    n = len(cells)
    return {
        "n": n,
        "exact_strict": sum(c["strict"] for c in cells) / n,
        "exact_tolerant": sum(c["tolerant"] for c in cells) / n,
        "cer": sum(c["cer"] for c in cells) / n,
    }


def run(mode: str, truth: dict, adaptive: bool = False):
    cells, preds = [], {}
    for path, gt_name, lang, kind in list_images():
        gold = truth.get(gt_name)
        if not gold:
            continue
        if adaptive:
            fields = analyze_document(path, lang)["best"]["fields"]
        else:
            fields = extract_full(path, lang, mode)["fields"]
        preds[path.name] = fields
        for f in FIELDS:
            p, g = clean(fields.get(f)), clean(gold[f])
            cells.append({"image": path.name, "lang": lang, "kind": kind, "field": f, "expected": g, "got": p,
                          "strict": p == g, "tolerant": tolerant(p) == tolerant(g), "cer": cer(p, g)})
        print(f"  {path.name:28s} {''.join('1' if c['strict'] else '0' for c in cells[-3:])}", flush=True)
    return cells, preds


def table(cells, group_keys, title):
    groups = defaultdict(list)
    for c in cells:
        groups[tuple(c[k] for k in group_keys)].append(c)
    lines = [f"**{title}**", "", "| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |", "|---|---|---|---|---|"]
    for key in sorted(groups):
        s = summarize(groups[key])
        name = " / ".join(LANG_NAME.get(k, k) for k in key)
        lines.append(f"| {name} | {s['n']} | {100 * s['exact_strict']:.1f} % | {100 * s['exact_tolerant']:.1f} % | {100 * s['cer']:.1f} % |")
    s = summarize(cells)
    lines.append(f"| **Global** | {s['n']} | **{100 * s['exact_strict']:.1f} %** | **{100 * s['exact_tolerant']:.1f} %** | **{100 * s['cer']:.1f} %** |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modes", default="robust")
    ap.add_argument("--adaptive", action="store_true")
    args = ap.parse_args()
    truth = json.loads((ROOT / "documents" / "ground_truth.json").read_text(encoding="utf-8"))

    report, all_metrics, all_preds = [], {}, {}
    runs = [("adaptatif", True)] if args.adaptive else [(m, False) for m in args.modes.split(",")]
    for name, adaptive in runs:
        print(f"== {name}")
        cells, preds = run(name, truth, adaptive)
        all_preds[name] = preds
        all_metrics[name] = {"global": summarize(cells)}
        report.append(f"### Prétraitement : {name}\n")
        report.append(table(cells, ["lang"], "Par langue"))
        report.append("")
        report.append(table(cells, ["lang", "kind"], "Par langue et type d'image"))
        report.append("")
        by_field = defaultdict(list)
        for c in cells:
            by_field[(c["lang"], c["field"])].append(c)
        report += ["**Par champ**", "", "| Langue | Champ | Exact strict | Exact tolérant | CER moyen |", "|---|---|---|---|---|"]
        for (lang, field), cs in sorted(by_field.items()):
            s = summarize(cs)
            report.append(f"| {LANG_NAME[lang]} | {LABELS[field]} | {sum(c['strict'] for c in cs)}/{s['n']} | {sum(c['tolerant'] for c in cs)}/{s['n']} | {100 * s['cer']:.1f} % |")
        report.append("")
        errors = [c for c in cells if not c["tolerant"]]
        report += [f"**Erreurs restantes (exact tolérant) : {len(errors)}**", ""]
        for c in errors:
            report.append(f"- `{c['image']}` · {LABELS[c['field']]} · attendu `{c['expected']}` · obtenu `{c['got']}`")
        report.append("")

    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    (out / "metrics.md").write_text("\n".join(report), encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps(all_metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "predictions.json").write_text(json.dumps(all_preds, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
