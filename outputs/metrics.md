# Résultats d'évaluation

Jeu de test : 14 images (2 fiches propres + 12 versions dégradées), 3 champs chacune = 42 valeurs. Généré par `python src/evaluate.py`.

## Comparaison des prétraitements (extraction directe)

### Prétraitement : base

**Par langue**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | 21 | 28.6 % | 28.6 % | 36.3 % |
| Français | 21 | 61.9 % | 71.4 % | 11.6 % |
| **Global** | 42 | **45.2 %** | **50.0 %** | **24.0 %** |

**Par langue et type d'image**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe / dégradée | 18 | 27.8 % | 27.8 % | 40.4 % |
| Arabe / propre | 3 | 33.3 % | 33.3 % | 11.2 % |
| Français / dégradée | 18 | 55.6 % | 66.7 % | 13.6 % |
| Français / propre | 3 | 100.0 % | 100.0 % | 0.0 % |
| **Global** | 42 | **45.2 %** | **50.0 %** | **24.0 %** |

**Par champ**

| Langue | Champ | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | Adresse | 0/7 | 0/7 | 60.1 % |
| Arabe | Matricule fiscal | 6/7 | 6/7 | 10.7 % |
| Arabe | Nom entreprise | 0/7 | 0/7 | 38.0 % |
| Français | Adresse | 2/7 | 4/7 | 17.6 % |
| Français | Matricule fiscal | 5/7 | 5/7 | 5.4 % |
| Français | Nom entreprise | 6/7 | 6/7 | 12.0 % |

**Erreurs restantes (exact tolérant) : 21**

- `document-ar.png` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والرزبوت`
- `document-ar.png` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4. 3052 صقاقس`
- `document-ar_light_00.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات الغذائية والزبوت`
- `document-ar_light_00.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_01.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات الغذائية والزبوت`
- `document-ar_light_01.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنطقة الصناعية طريق قابس كلم 4. 3052 صفاقكس`
- `document-ar_light_02.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التوتسية للصناعات الغذالية والزبوت`
- `document-ar_light_02.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4, 3052 صفاقفكس`
- `document-ar_light_03.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu ``
- `document-ar_light_03.jpg` · Matricule fiscal · attendu `1629485A` · obtenu `5922019A`
- `document-ar_light_03.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_04.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu ``
- `document-ar_light_04.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_05.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية لتصناعات والزبوت`
- `document-ar_light_05.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-fr_light_04.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1584997M`
- `document-fr_light_04.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `18. rue des Obviers Zone industrabe Charquis II 2035 Arias`
- `document-fr_light_05.jpg` · Nom entreprise · attendu `SOCIÉTÉ MÉDITERRANÉENNE DE LOGISTIQUE ET SERVICES` · obtenu `SERVICES`
- `document-fr_light_05.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `Ariana`
- `document-fr_light_07.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1564392M`
- `document-fr_light_07.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `18, rue des Oliviers. Zone Industrielle Charguia I. 2035 Arana`

### Prétraitement : norm

**Par langue**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | 21 | 23.8 % | 23.8 % | 24.7 % |
| Français | 21 | 61.9 % | 71.4 % | 16.0 % |
| **Global** | 42 | **42.9 %** | **47.6 %** | **20.3 %** |

**Par langue et type d'image**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe / dégradée | 18 | 22.2 % | 22.2 % | 26.9 % |
| Arabe / propre | 3 | 33.3 % | 33.3 % | 11.2 % |
| Français / dégradée | 18 | 55.6 % | 66.7 % | 18.6 % |
| Français / propre | 3 | 100.0 % | 100.0 % | 0.0 % |
| **Global** | 42 | **42.9 %** | **47.6 %** | **20.3 %** |

**Par champ**

| Langue | Champ | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | Adresse | 0/7 | 0/7 | 35.4 % |
| Arabe | Matricule fiscal | 5/7 | 5/7 | 26.8 % |
| Arabe | Nom entreprise | 0/7 | 0/7 | 11.8 % |
| Français | Adresse | 2/7 | 4/7 | 28.8 % |
| Français | Matricule fiscal | 5/7 | 5/7 | 7.1 % |
| Français | Nom entreprise | 6/7 | 6/7 | 12.0 % |

**Erreurs restantes (exact tolérant) : 22**

- `document-ar.png` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والرزبوت`
- `document-ar.png` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4. 3052 صقاقس`
- `document-ar_light_00.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات الغذائية والزبوت`
- `document-ar_light_00.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كلم 4. 3052 صفاقس`
- `document-ar_light_01.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والزبوت`
- `document-ar_light_01.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنطقة الصناعية طريق قابس كام 3052 صقائكس`
- `document-ar_light_02.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التوتسية للصناعات الغذالية والزبوت`
- `document-ar_light_02.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كلم 4, 3052 صفاقفكس`
- `document-ar_light_03.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات العذائية والزبوت`
- `document-ar_light_03.jpg` · Matricule fiscal · attendu `1629485A` · obtenu `5922019J`
- `document-ar_light_03.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_04.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية صناعات الغذالية والزيون`
- `document-ar_light_04.jpg` · Matricule fiscal · attendu `1629485A` · obtenu ``
- `document-ar_light_04.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_05.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية لتصناعات الغذائبة والزبوت`
- `document-ar_light_05.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كذم 4, 3052 صقاقكس`
- `document-fr_light_04.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1684357M`
- `document-fr_light_04.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu ``
- `document-fr_light_05.jpg` · Nom entreprise · attendu `SOCIÉTÉ MÉDITERRANÉENNE DE LOGISTIQUE ET SERVICES` · obtenu `SERVICES`
- `document-fr_light_05.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `Ariana`
- `document-fr_light_07.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1684392M`
- `document-fr_light_07.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `18, rue des Oliviers. Zone Industrielle Charguia ll. 2035 Ariana`

### Prétraitement : robust

**Par langue**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | 21 | 28.6 % | 28.6 % | 23.1 % |
| Français | 21 | 71.4 % | 81.0 % | 4.7 % |
| **Global** | 42 | **50.0 %** | **54.8 %** | **13.9 %** |

**Par langue et type d'image**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe / dégradée | 18 | 27.8 % | 27.8 % | 25.1 % |
| Arabe / propre | 3 | 33.3 % | 33.3 % | 11.2 % |
| Français / dégradée | 18 | 66.7 % | 77.8 % | 5.5 % |
| Français / propre | 3 | 100.0 % | 100.0 % | 0.0 % |
| **Global** | 42 | **50.0 %** | **54.8 %** | **13.9 %** |

**Par champ**

| Langue | Champ | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | Adresse | 0/7 | 0/7 | 34.1 % |
| Arabe | Matricule fiscal | 6/7 | 6/7 | 12.5 % |
| Arabe | Nom entreprise | 0/7 | 0/7 | 22.6 % |
| Français | Adresse | 3/7 | 5/7 | 5.1 % |
| Français | Matricule fiscal | 5/7 | 5/7 | 8.9 % |
| Français | Nom entreprise | 7/7 | 7/7 | 0.0 % |

**Erreurs restantes (exact tolérant) : 19**

- `document-ar.png` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والرزبوت`
- `document-ar.png` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4. 3052 صقاقس`
- `document-ar_light_00.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات الغذائية والزبوت`
- `document-ar_light_00.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كلم 4. 3052 صفاقس`
- `document-ar_light_01.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات العدذاتية والزبوت`
- `document-ar_light_01.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنطقة الصناعية طريق قابس كام 4. 3052 صفاقكس`
- `document-ar_light_02.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التوتسية للصناعات الغذالية والزبوت`
- `document-ar_light_02.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كلم 4, 3052 صفاقفكس`
- `document-ar_light_03.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات العذائية والزبوت`
- `document-ar_light_03.jpg` · Matricule fiscal · attendu `1629485A` · obtenu `5922019J`
- `document-ar_light_03.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_04.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu ``
- `document-ar_light_04.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_05.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية لتصناعات الغذائبة والزبوت`
- `document-ar_light_05.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كذم 4, 3052 صقاقكس`
- `document-fr_light_04.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1684997M`
- `document-fr_light_04.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `15, rue des Otvers Zone indurtrate Charguia 1 2036 Ariana`
- `document-fr_light_05.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `18, rue des Oliviers. Zone Industrielle Charguia II, 2035 are`
- `document-fr_light_07.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1664392M`

## Choix automatique de l'application (pipeline adaptatif)

### Prétraitement : adaptatif

**Par langue**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | 21 | 28.6 % | 28.6 % | 24.2 % |
| Français | 21 | 61.9 % | 71.4 % | 12.3 % |
| **Global** | 42 | **45.2 %** | **50.0 %** | **18.3 %** |

**Par langue et type d'image**

| Groupe | Valeurs | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe / dégradée | 18 | 27.8 % | 27.8 % | 26.4 % |
| Arabe / propre | 3 | 33.3 % | 33.3 % | 11.2 % |
| Français / dégradée | 18 | 55.6 % | 66.7 % | 14.4 % |
| Français / propre | 3 | 100.0 % | 100.0 % | 0.0 % |
| **Global** | 42 | **45.2 %** | **50.0 %** | **18.3 %** |

**Par champ**

| Langue | Champ | Exact strict | Exact tolérant | CER moyen |
|---|---|---|---|---|
| Arabe | Adresse | 0/7 | 0/7 | 35.4 % |
| Arabe | Matricule fiscal | 6/7 | 6/7 | 12.5 % |
| Arabe | Nom entreprise | 0/7 | 0/7 | 24.7 % |
| Français | Adresse | 2/7 | 4/7 | 17.9 % |
| Français | Matricule fiscal | 5/7 | 5/7 | 7.1 % |
| Français | Nom entreprise | 6/7 | 6/7 | 12.0 % |

**Erreurs restantes (exact tolérant) : 21**

- `document-ar.png` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والرزبوت`
- `document-ar.png` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4. 3052 صقاقس`
- `document-ar_light_00.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات الغذائية والزبوت`
- `document-ar_light_00.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كلم 4. 3052 صفاقس`
- `document-ar_light_01.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات والزبوت`
- `document-ar_light_01.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنطقة الصناعية طريق قابس كام 3052 صقائكس`
- `document-ar_light_02.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التوتسية للصناعات الغذالية والزبوت`
- `document-ar_light_02.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المنتطقة الصناعية طريق قابس كلم 4, 3052 صفاقفكس`
- `document-ar_light_03.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية للصناعات العذائية والزبوت`
- `document-ar_light_03.jpg` · Matricule fiscal · attendu `1629485A` · obtenu `5922019J`
- `document-ar_light_03.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_04.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu ``
- `document-ar_light_04.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu ``
- `document-ar_light_05.jpg` · Nom entreprise · attendu `الشركة التونسية للصناعات الغذائية والزيوت` · obtenu `الشركة التونسية لتصناعات الغذائبة والزبوت`
- `document-ar_light_05.jpg` · Adresse · attendu `المنطقة الصناعية طريق قابس كلم 4، 3052 صفاقس` · obtenu `المتطقة الصناعية طريق قابس كذم 4, 3052 صقاقكس`
- `document-fr_light_04.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1684997M`
- `document-fr_light_04.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `15, rue des Otvers Zone indurtrate Charguia 1 2036 Ariana`
- `document-fr_light_05.jpg` · Nom entreprise · attendu `SOCIÉTÉ MÉDITERRANÉENNE DE LOGISTIQUE ET SERVICES` · obtenu `SERVICES`
- `document-fr_light_05.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `Ariana`
- `document-fr_light_07.jpg` · Matricule fiscal · attendu `1584392M` · obtenu `1684392M`
- `document-fr_light_07.jpg` · Adresse · attendu `18, rue des Oliviers, Zone Industrielle Charguia II, 2035 Ariana` · obtenu `18, rue des Oliviers. Zone Industrielle Charguia ll. 2035 Ariana`
