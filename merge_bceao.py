# -*- coding: utf-8 -*-
"""Fusionne les données BCEAO 2021-2022 avec le CSV existant."""
import pandas as pd, numpy as np

NEW  = "data/bceao_2021_2022.csv"
BASE = "data/banques_clean.csv"
OUT  = "data/banques_clean.csv"

df_new  = pd.read_csv(NEW)
df_base = pd.read_csv(BASE)

# --- Harmoniser les noms de banques ---
df_new['sigle'] = df_new['sigle'].replace({'NSIA': 'NSIA BANQUE'})

# --- Validation : supprimer résultats aberrants ---
# ROA > 15% impossible pour une banque → données mal extraites
mask_roa_ok = df_new['roa'].isna() | (df_new['roa'].abs() <= 15)
bad_roa = df_new[~mask_roa_ok][['sigle','annee','roa']]
if not bad_roa.empty:
    print("ROA aberrants supprimés:")
    print(bad_roa.to_string())
df_new.loc[~mask_roa_ok, ['resultat_net', 'roa']] = np.nan

# Supprimer CI (cross-validation échouée, données incorrectes)
ci_rows = df_new[df_new['sigle'] == 'CI']
if not ci_rows.empty:
    print("\nCI: cross-validation échouée → resultat_net mis à NaN")
    df_new.loc[df_new['sigle'] == 'CI', ['resultat_net', 'roa']] = np.nan

# Supprimer LBO (extraction échouée)
lbo_rows = df_new[df_new['sigle'] == 'LBO']
if not lbo_rows.empty:
    all_nan = lbo_rows[['bilan','ressources','resultat_net']].isna().all().all()
    if all_nan:
        print("\nLBO: extraction échouée → lignes supprimées")
        df_new = df_new[df_new['sigle'] != 'LBO']

# BIMAO pas dans la base existante, on garde quand même (nouvelles banques OK)

# --- Vérifier pas de doublons avec base existante ---
existing_keys = set(zip(df_base['sigle'], df_base['annee']))
new_keys = [(r['sigle'], r['annee']) for _, r in df_new.iterrows()]
dupes = [(s,a) for s,a in new_keys if (s,a) in existing_keys]
if dupes:
    print(f"\nATTENTION: {len(dupes)} doublons détectés → supprimés des nouvelles données")
    df_new = df_new[~df_new.apply(lambda r: (r['sigle'], r['annee']) in set(dupes), axis=1)]

# --- Fusionner ---
df_merged = pd.concat([df_base, df_new], ignore_index=True, sort=False)
df_merged = df_merged.sort_values(['annee','sigle']).reset_index(drop=True)

# --- Recalculer ROA cohérent ---
mask = df_merged['resultat_net'].notna() & df_merged['bilan'].notna() & (df_merged['bilan'] > 0)
df_merged.loc[mask, 'roa'] = (df_merged.loc[mask,'resultat_net'] / df_merged.loc[mask,'bilan'] * 100).round(2)
df_merged.loc[~mask, 'roa'] = np.nan

# Filtrer ROA aberrants dans tout le dataset
roa_mask = df_merged['roa'].notna() & (df_merged['roa'].abs() > 25)
df_merged.loc[roa_mask, 'roa'] = np.nan

print(f"\nRésultat final:")
print(f"  Lignes       : {len(df_merged)}")
print(f"  Banques      : {df_merged['sigle'].nunique()}")
print(f"  Années       : {sorted(df_merged['annee'].dropna().unique().tolist())}")
print(f"  2021 lignes  : {(df_merged['annee']==2021).sum()}")
print(f"  2022 lignes  : {(df_merged['annee']==2022).sum()}")

print("\nAperçu 2022:")
print(df_merged[df_merged['annee']==2022][['sigle','bilan','ressources','resultat_net','pnb','roa']].to_string())

df_merged.to_csv(OUT, index=False)
print(f"\nSauvegarde: {OUT}")
