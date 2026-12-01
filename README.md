# SmartDoc AI — extraction OCR de fiches d'entreprise (FR / AR)

Test pratique PFE **ING-02 – Onboarding intelligent par OCR (AmbuLink)**.

À partir de l'image d'une fiche d'entreprise tunisienne, **en français ou en arabe**, le programme extrait
automatiquement le **nom de l'entreprise**, le **matricule fiscal** et l'**adresse**, et produit un **JSON**.
Toutes les données sont **fictives**.

```json
{
  "nom_entreprise": "SOCIÉTÉ MÉDITERRANÉENNE DE LOGISTIQUE ET SERVICES",
  "matricule_fiscal": "1584392M",
  "adresse": "18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana"
}
```

## Résumé des résultats

Jeu de test : **14 images** (2 fiches propres + 12 versions dégradées : perspective, rotation, éclairage
inégal, bruit, JPEG), soit **42 valeurs** à retrouver. Mesure principale : *exactitude stricte* (la valeur
extraite est identique à la vérité terrain).

| Pipeline | Exact strict | Exact tolérant* | Erreur par caractère (CER) |
|---|---|---|---|
| Extraction directe, prétraitement `robust` | **50,0 %** (21/42) | 54,8 % | 13,9 % |
| &nbsp;&nbsp;dont français | 71,4 % (15/21) | 81,0 % | 4,7 % |
| &nbsp;&nbsp;dont arabe | 28,6 % (6/21) | 28,6 % | 23,1 % |
| Choix automatique de l'application (adaptatif) | 45,2 % (19/42) | 50,0 % | 18,3 % |

\* *Tolérant* : on ignore la ponctuation et les espaces (la virgule arabe « ، » est lue « . » ou « , »).

Par champ (prétraitement `robust`, exactitude stricte) :

| Champ | Français | Arabe |
|---|---|---|
| Nom de l'entreprise | 7/7 | **0/7** |
| Matricule fiscal | 5/7 | 6/7 |
| Adresse | 3/7 | **0/7** |

Sur les **fiches propres**, le français est lu à 100 % (3/3) ; l'arabe retrouve le matricule mais pas le nom
ni l'adresse (quelques lettres fausses).

Pour situer la progression : le pipeline initial (seuillage global + lecture ligne à ligne) retrouvait environ
**26 % (11/42)** des valeurs sur ces mêmes images, dont **0/21 en arabe**.

> **À lire avec prudence.** Ces chiffres portent sur **2 documents** et leurs variantes dégradées, qui ne sont
> pas indépendantes. Certains réglages (taille d'agrandissement, seuils) ont été choisis en regardant ces
> mêmes images : les résultats sont probablement **optimistes** et ne mesurent pas une performance sur de
> vrais documents. Les rapports complets sont dans `outputs/metrics.md` et `outputs/metrics.json`, les
> prédictions image par image dans `outputs/predictions.json`.

## Démarche

1. **Données.** Deux fiches fictives (`documents/document-fr.png`, `documents/document-ar.png`) avec des champs
   *distracteurs* (n° de registre de commerce, « nom commercial », capital, etc.) pour que l'extraction ne
   soit pas triviale. `src/degrade.py` génère des variantes dégradées (`documents/degraded/`). La vérité
   terrain est dans `documents/ground_truth.json`.
2. **Prétraitement** (`src/preprocess.py`), trois niveaux comparés :
   `base` (gris + agrandissement) → `norm` (+ correction de l'éclairage) → `robust` (+ détection de la feuille
   et correction de perspective, + redressement fin).
3. **OCR.** Tesseract 5 (`fra`, `ara`+`eng`), mot par mot avec positions.
4. **Extraction par la mise en page** (`src/extract.py`). La fiche est un tableau « libellé | valeur » :
   - les mots sont regroupés en rangées d'après leur position verticale ;
   - la frontière entre colonne des libellés et colonne des valeurs est trouvée par projection de l'encre
     (bande verticale vide) ;
   - chaque libellé est rapproché d'une liste de libellés connus par similarité floue ;
   - une valeur sur deux lignes (adresse, raison sociale) est recollée ;
   - **matricule fiscal** : relecture ciblée de la zone de la valeur (chiffres et majuscules seulement), puis
     validation par expression régulière (7 chiffres + lettre clé).
5. **Choix du prétraitement** (`src/adaptive.py`) : l'application teste plusieurs prétraitements et retient le
   mieux noté (confiance OCR moyenne + complétude des champs + forme du matricule).
6. **Évaluation** (`src/evaluate.py`) : exactitude stricte, exactitude tolérante, CER.

Pourquoi reconstruire la table par la géométrie plutôt que lire le texte ligne à ligne ? En arabe (écriture de
droite à gauche), l'ordre des mots renvoyé par Tesseract **change selon la qualité de l'image** : le libellé se
retrouve parfois *après* la valeur. Les positions, elles, restent fiables.

## Difficultés rencontrées

- **Texte arabe : confusions de lettres.** Tesseract confond les lettres à points ou proches
  (ف/ق : « صفاقس » → « صقاقس » ; ي/ب/ن : « الزيوت » → « الزبوت » ; ة/ه ; ذ/د). Résultat : 0/7 sur le nom et
  l'adresse en exact strict, avec un CER de 23 % en moyenne. C'est la principale limite du projet.
- **Ordre de lecture en arabe (RTL).** Voir plus haut : résolu en passant à une lecture par positions.
- **Images dégradées.** Photo de biais, éclairage inégal, bords gris : un seuillage global renvoyait un texte
  *vide* sur plusieurs images. Corrigé par détection de la feuille + correction de perspective + division par
  le fond estimé. Effet mesuré sur le français : CER 11,6 % (`base`) → 4,7 % (`robust`).
- **Libellés abîmés par l'OCR** (« رقم المعرف Lal » au lieu de « رقم المعرف الجبائي »). Ajout d'un rapprochement
  par mots. Cas d'échec restant (`document-ar_light_03.jpg`) : le matricule est lu sur la mauvaise rangée
  (fin du numéro de registre de commerce).
- **Chiffres du matricule confondus** sur les images françaises très dégradées (5↔6, 9↔5, 2↔7 :
  `1584392M` lu `1684997M`). Les 7 chiffres n'ont pas de somme de contrôle exploitable ici. Un vote majoritaire
  entre les trois prétraitements a été testé hors ligne : **aucun gain** (11/14 dans les deux cas).
- **Valeurs sur deux lignes.** Gérées par la rangée « de continuation », mais l'adresse est parfois tronquée
  (`document-fr_light_05.jpg` : « … 2035 are »).
- **Ponctuation.** Virgule arabe « ، » lue « . » ou « , » ; « Charguia II » lu « Charguia Il ». D'où la mesure
  « tolérante » et une petite correction des chiffres romains (heuristique).
- **Fragilité.** Un changement d'un pixel dans la taille d'agrandissement peut modifier la sortie de
  Tesseract. Une valeur correcte sur une image ne garantit rien sur la suivante.
- **Le score adaptatif n'améliore pas le résultat.** Le choix automatique (45,2 %) est moins bon que de toujours
  utiliser `robust` (50,0 %) : la confiance moyenne de Tesseract n'est pas une mesure fiable de la justesse des
  champs. Elle reste utile comme indicateur affiché, pas comme critère de décision.

## Limites

- Seulement 2 documents sources ; aucune fiche réelle, aucun tampon, aucune signature, aucune photo de
  téléphone prise dans de mauvaises conditions.
- Liste de libellés **fermée** et mise en page « tableau libellé | valeur » supposée.
- Le matricule fiscal n'est validé que par sa forme (7 chiffres + lettre), pas par une règle métier.
- Pas de confiance par champ ; l'application signale les champs manquants pour contrôle humain, mais ne
  détecte pas un champ *faux*.
- Pistes : un moteur OCR plus fort en arabe (PaddleOCR, EasyOCR) ou un modèle vision-langage pour l'extraction
  structurée ; confiance par champ avec file de relecture ; vérification du matricule dans un référentiel ;
  jeu de test plus grand et indépendant.

## Installation

**1. Tesseract** avec les langues française et arabe.
- Linux : `sudo apt install tesseract-ocr tesseract-ocr-fra tesseract-ocr-ara`
- Windows : installateur standard (chemin `C:\Program Files\Tesseract-OCR\` détecté automatiquement) en
  cochant *French* et *Arabic*.
- Si les modèles de langue sont dans un dossier personnalisé : variable d'environnement `TESSDATA_PREFIX`.

**2. Python 3.10+**

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Utilisation

Depuis la racine du projet :

```bash
python src/extract.py document-fr.png fra     # JSON dans outputs/document-fr.json
python src/extract.py document-ar.png ara     # langue détectée automatiquement si omise
python src/evaluate.py                        # mesure sur les 14 images (prétraitement robust)
python src/evaluate.py --modes base,norm,robust   # compare les prétraitements
python src/evaluate.py --adaptive             # reproduit le choix automatique de l'application
python -m unittest discover -s tests          # tests unitaires
streamlit run app.py                          # interface
```

Durée indicative : de quelques secondes à quelques dizaines de secondes par image sur CPU (l'arabe est plus
lent ; l'application teste 3 prétraitements).

## Arborescence

```
app.py                  interface Streamlit
src/
  preprocess.py         prétraitements base / norm / robust
  extract.py            OCR, reconstruction du tableau, extraction des 3 champs
  adaptive.py           essai de plusieurs prétraitements et classement
  evaluate.py           exactitude stricte / tolérante / CER -> outputs/
  degrade.py            génération d'images dégradées
  ocr_engine.py         lecture d'image et appel Tesseract
documents/
  document-fr.png, document-ar.png, ground_truth.json
  degraded/             12 images dégradées
outputs/
  document-fr.json, document-ar.json   résultats JSON des deux fiches
  metrics.md, metrics.json             résultats détaillés
  predictions.json                     sorties image par image
tests/
```
#   S m a r t D o c - I n g 0 2  
 