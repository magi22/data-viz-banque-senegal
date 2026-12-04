# Notes projet — data-viz-banque-senegal

## Ce qui a été fait

### Structure
- Projet Flask + Dash multi-secteurs (bancaire, énergie placeholder, assurance placeholder)
- Fichiers à la racine (pas de dossier scripts/ ni tests/) pour garder simple
- Déploiement configuré sur Render (Procfile, render.yaml, runtime.txt)

### Fichiers créés / modifiés
| Fichier | Rôle |
|---|---|
| `app.py` | Point d'entrée Flask, orchestre les 3 dashboards |
| `dashboard.py` | Dashboard Dash bancaire complet |
| `scraping_bceao.py` | Télécharge 1 seul PDF BCEAO → `rapport_bceao_2022.pdf` |
| `ocr_pdf.py` | Extraction pdfplumber + OCR pytesseract en fallback |
| `nettoyage.py` | Fusion BASE_SENEGAL2 + BCEAO, ratios, score |
| `mongodb_loader.py` | Charge banques_clean.csv dans MongoDB |
| `test_donnees.py` | Tests pytest simples |
| `Procfile` | Commande gunicorn pour Render |
| `render.yaml` | Config service Render |
| `runtime.txt` | Force Python 3.11.0 |
| `.gitignore` | Exclut data/, Excel, PDF, CSV |

---

## Ce qui a été corrigé

| Fichier | Bug corrigé |
|---|---|
| `nettoyage.py` | `NTERETS.ET.CHARGES` → `INTERETS.ET.CHARGES` (I manquant) |
| `nettoyage.py` | Supprimé renommage inutile `pnb_bceao` / `resultat_net_bceao` |
| `nettoyage.py` | Ajout fallback `total_actif` → `bilan` |
| `ocr_pdf.py` | `pnb_ocr` → `pnb` pour harmoniser |
| `ocr_pdf.py` | Ajout 3 indicateurs OCR : `resultat_net`, `charges_exploit`, `total_actif` |
| `ocr_pdf.py` | Travaille sur 1 seul PDF fixe au lieu de boucler sur tout data/ |
| `dashboard.py` | Fallback Excel sécurisé (ne crashe plus si fichier absent) |
| `dashboard.py` | Supprimé `from flask import send_file` (inutile) |
| `dashboard.py` | Ratios protégés contre division par zéro et valeurs aberrantes |
| `dashboard.py` | Camembert fixé sur `bilan` uniquement (les ratios ne se somment pas) |
| `app.py` | Supprimé `redirect` inutile |
| `app.py` | `debug=False` en production, bind sur `0.0.0.0` |
| `scraping_bceao.py` | Filtre `.pdf` strict + déduplication des liens |
| `scraping_bceao.py` | Télécharge seulement le 1er PDF, nom fixe |
| `mongodb_loader.py` | Contrôle CSV vide avant insertion |
| `test_donnees.py` | Supprimé `import numpy as np` inutile |
| `requirements.txt` | Ajout `pytest==8.3.2` + `dnspython==2.6.1` |
| `runtime.txt` | Format corrigé : `3.11.0` au lieu de `python-3.11.0` |

---

## Problèmes rencontrés et solutions

| Problème | Cause | Solution |
|---|---|---|
| Build Render échoue | Render utilisait Python 3.14 par défaut, pandas pas compatible | `runtime.txt` → `3.11.0` |
| `metadata-generation-failed` sur pandas | Compilation source sur Python 3.14 impossible | Idem |
| Crash si pas de fichier Excel | Fallback sans vérification `os.path.exists` | Ajout du check |

---

## À faire (si besoin)

- Charger les données dans MongoDB Atlas depuis local avec `mongodb_loader.py`
- Vérifier que `MONGO_URI` est bien renseigné sur Render (format : `mongodb+srv://user:mdp@cluster/banques_senegal`)
- Une fois déployé, tester `/bancaire/` et `/`

---

## Ce qui n'est PAS déployé sur Render (normal)

- `data/` (Excel, PDF, CSV) — traitement local uniquement
- `scraping_bceao.py`, `ocr_pdf.py`, `nettoyage.py`, `mongodb_loader.py` — pipeline local
- `test_donnees.py` — tests locaux

---

## Architecture pipeline

```
[Local]
BASE_SENEGAL2.xlsx ──┐
                      ├→ nettoyage.py → banques_clean.csv → mongodb_loader.py → MongoDB Atlas
rapport_bceao_2022.pdf → ocr_pdf.py ──┘

[Render]
MongoDB Atlas → dashboard.py → app.py → gunicorn → web
```
