# Positionnement des banques au Sénégal

Tableau de bord interactif (Flask + Dash) qui compare les banques sénégalaises à partir des rapports de la BCEAO.

![Vue d'ensemble du tableau de bord : indicateurs clés et classement des banques](docs/vue-ensemble.png)

![Analyse approfondie : ROA contre coefficient d'exploitation et répartition du bilan](docs/analyse.png)

![Page d'accueil de la plateforme](docs/accueil.png)

## Ce que fait le projet

- **Rassemble** les données financières des banques du Sénégal (bilan, produit net bancaire, résultat net, fonds propres, effectif, agences…) dans un seul fichier propre, `data/banques_clean.csv` (180 lignes, 8 exercices, de 2015 à 2022).
- **Calcule des ratios** : rendement des actifs (ROA), coefficient d'exploitation, taux de transformation, solvabilité, liquidité.
- **Classe les banques** grâce à un score global de positionnement, construit à partir de quatre critères normalisés : bilan, produit net bancaire, ROA et solvabilité.
- **Affiche un tableau de bord** à trois onglets : « Vue d'ensemble » (classement, parts de marché par groupe, évolution dans le temps, distribution du ROA), « Analyse approfondie » (nuage ROA / coefficient d'exploitation, treemap du bilan, carte des établissements dans le Grand Dakar, score global) et « Rapport & Données » (tableau des indicateurs).
- **Filtre** par année, par banque, par groupe (Internationaux, Continentaux, Régionaux, Locaux) et par indicateur ; calcule des indicateurs clés avec variation d'une année sur l'autre.
- **Exporte** un rapport PDF par banque et accepte l'import d'un fichier `.xlsx` ou `.csv` directement dans l'interface.

## Données

- **BASE_SENEGAL2.xlsx** : base de départ, 2015 à 2020, banques sénégalaises (fichier non versionné dans ce dépôt).
- **Rapport BCEAO « Bilans et comptes de résultat des banques, établissements financiers et compagnies financières de l'UMOA 2022 »**, publié sur [bceao.int](https://www.bceao.int/fr/publications/bilans-et-comptes-de-resultat-des-banques-etablissements-financiers-et-compagnies) : sert à ajouter les exercices 2021 et 2022 (46 lignes du fichier final portent la source `BCEAO_2022`).
- **Résultat versionné** : `data/banques_clean.csv`, qui suffit pour lancer le tableau de bord.

Le tableau de bord lit d'abord MongoDB (collection `indicateurs`), puis se rabat sur `data/banques_clean.csv` si la base n'est pas joignable.

Certains indicateurs (produit net bancaire, résultat net, ROA…) ne sont pas renseignés pour toutes les banques et tous les exercices ; les graphiques concernés peuvent alors rester vides pour l'année choisie.

## Outils

- **Application** : Flask, Dash, Dash Bootstrap Components, Plotly
- **Données** : pandas, openpyxl, MongoDB (pymongo), ReportLab pour le PDF
- **Pipeline local** : requests et BeautifulSoup (téléchargement), pdfplumber, PyPDF2, pytesseract et pdf2image (extraction du PDF), pytest (tests)
- **Déploiement** : gunicorn, configuration Render (`Procfile`, `render.yaml`)

## Lancer le projet

Le tableau de bord démarre avec le fichier `data/banques_clean.csv` du dépôt ; MongoDB n'est pas obligatoire.

```bash
pip install -r requirements.txt
python app.py
```

Puis ouvrir <http://localhost:5000> (page d'accueil) ou <http://localhost:5000/bancaire/> (tableau de bord).

La chaîne, en un coup d'œil :

```
scraping_bceao.py → rapport BCEAO 2022 (PDF) → ocr_pdf.py ─┐
BASE_SENEGAL2.xlsx (2015–2020) ────────────────────────────┴→ nettoyage.py → data/banques_clean.csv
data/banques_clean.csv → mongodb_loader.py → MongoDB (facultatif)
tableau de bord (dashboard.py, servi par app.py) : lit MongoDB, sinon data/banques_clean.csv
```

Pour rejouer toute la chaîne de traitement (il faut aussi installer Tesseract OCR) :

```bash
pip install -r requirements_local.txt

python scraping_bceao.py   # 1 - télécharger le rapport PDF de la BCEAO
python ocr_pdf.py          # 2 - extraire les tableaux du PDF
python nettoyage.py        # 3 - nettoyer, fusionner, calculer ratios et score
python mongodb_loader.py   # 4 - (facultatif) charger dans MongoDB
python app.py              # 5 - lancer l'application
```

Pour utiliser MongoDB Atlas, renseigner la variable d'environnement `MONGO_URI`. Tests : `python -m pytest test_donnees.py -v`.

## Structure

```
├── app.py                # Flask : page d'accueil, /health, assemble les tableaux de bord
├── dashboard.py          # Tableau de bord Dash du secteur bancaire (/bancaire/)
├── scraping_bceao.py     # Téléchargement du rapport PDF de la BCEAO
├── ocr_pdf.py            # Extraction des tableaux du PDF (pdfplumber + OCR)
├── extract_bceao.py      # Extraction complémentaire des données du rapport
├── merge_bceao.py        # Fusion des données 2021-2022 avec le fichier existant
├── nettoyage.py          # Nettoyage, fusion, ratios et score de positionnement
├── mongodb_loader.py     # Chargement du CSV dans MongoDB
├── test_donnees.py       # Tests de cohérence des données
├── notebook_analyse.ipynb
├── data/banques_clean.csv
├── docs/                 # Captures d'écran
├── Procfile, render.yaml, runtime.txt   # Déploiement sur Render
└── requirements.txt, requirements_local.txt
```

Les secteurs « Énergétique » et « Assurance » sont des pages d'attente (« en cours de développement »).

---

Projet de Mario-Giovani ADUAYI-AKUE (Phlorisse) — [GitHub](https://github.com/magi22) · [LinkedIn](https://www.linkedin.com/in/phlorisse)

<details>
<summary>English</summary>

**Banking positioning in Senegal** is an interactive dashboard (Flask, Dash, Plotly) built on BCEAO reports.

A small pipeline downloads the BCEAO report (PDF), extracts its tables (pdfplumber, PyPDF2, OCR), merges them with a 2015–2020 base file, cleans the data and computes ratios (ROA, cost-to-income, loan-to-deposit, solvency) and a global positioning score. The result, `data/banques_clean.csv`, covers 180 bank-year rows from 2015 to 2022. The dashboard reads MongoDB first and falls back to this CSV.

Three tabs: overview (ranking, market share by group, trends, ROA distribution), in-depth analysis (ROA vs cost-to-income scatter, balance-sheet treemap, map of Greater Dakar branches, global score) and a data table. It also exports a PDF report per bank and accepts `.xlsx`/`.csv` uploads.

Run: `pip install -r requirements.txt && python app.py`, then open `http://localhost:5000/bancaire/`. No database is required.

</details>
