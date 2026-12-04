# -*- coding: utf-8 -*-
import PyPDF2, re, pandas as pd, os

PDF = "Bilans et comptes de résultat des banques, établissements financiers et compagnies financières de l'UMOA 2022.pdf"

def get_nums(text):
    return [int(n.replace('\xa0','')) for n in re.findall(r'\d{1,3}(?:\xa0\d{3})+', text)]

def find_total_actif(nums):
    for i in range(len(nums)-2):
        for j in range(i+3, len(nums)-2):
            if nums[i]==nums[j] and nums[i+1]==nums[j+1] and nums[i+2]==nums[j+2] and nums[i]>30000:
                return nums[i], nums[i+1], nums[i+2], i, j
    return None

def find_pnb(c_nums, bilan_2020, rn):
    mn = bilan_2020 * 0.015
    mx = bilan_2020 * 0.25
    for i in range(0, len(c_nums)-5):
        p = c_nums[i]
        if mn < p < mx and p > max(rn) * 1.2:
            if 0.6 < c_nums[i+1]/p < 1.6 and 0.6 < c_nums[i+2]/p < 1.6:
                if i+5 < len(c_nums):
                    ch = c_nums[i+3]
                    if 0.35 < ch/p < 0.98 and 0.6 < c_nums[i+4]/ch < 1.6:
                        return (c_nums[i],c_nums[i+1],c_nums[i+2]), (c_nums[i+3],c_nums[i+4],c_nums[i+5])
    return None, None

def parse_bank(bt, ct):
    b = get_nums(bt)
    c = get_nums(ct)
    res = {}
    ta = find_total_actif(b)
    if ta:
        res['bilan']        = (ta[0], ta[1], ta[2])
        passif = b[ta[3]+3:ta[4]]
        if len(passif) >= 6:
            res['ressources']   = (passif[3], passif[4], passif[5])
        if len(passif) >= 3:
            res['resultat_net'] = (passif[-3], passif[-2], passif[-1])
    if len(c) >= 3:
        res['rn_cr'] = (c[-3], c[-2], c[-1])
        bilan_2020 = res.get('bilan',(0,0,0))[0]
        rn = res.get('resultat_net',(0,0,0))
        pnb, ch = find_pnb(c, bilan_2020, rn)
        if pnb:
            res['pnb']            = pnb
            res['charges_exploit']= ch
    return res

BANKS = [
    (266,267,'SGBS','Internationaux'),
    (268,269,'BICIS','Internationaux'),
    (270,271,'CBAO','Continentaux'),
    (272,273,'CDS','Continentaux'),
    (274,275,'BHS','Locaux'),
    (276,277,'CITIBANK','Internationaux'),
    (278,279,'LBA','Locaux'),
    (280,281,'BIS','Locaux'),
    (282,283,'ECOBANK','Continentaux'),
    (284,285,'ORABANK','Continentaux'),
    (286,287,'BOA','Continentaux'),
    (288,289,'BSIC','Continentaux'),
    (290,291,'BIMAO','Locaux'),
    (292,293,'BAS','Continentaux'),
    (294,295,'BRM','Locaux'),
    (296,297,'UBA','Internationaux'),
    (298,299,'FBNBANK','Internationaux'),
    (300,301,'CI','Locaux'),
    (302,303,'BNDE','Locaux'),
    (304,305,'NSIA','Continentaux'),
    (306,307,'BDK','Locaux'),
    (308,309,'BGFI','Continentaux'),
    (312,313,'LBO','Locaux'),
    (314,315,'CBI','Regionaux'),
]

with open(PDF,'rb') as f:
    r = PyPDF2.PdfReader(f)
    rows = []
    print("Validation:")
    print(f"{'':2s} {'Banque':8s} | {'bilan 2020':>12s} | {'RN 2020':>9s} | {'PNB 2020':>9s} | {'Cross':5s}")
    print("-"*60)
    for bi,ci,sigle,groupe in BANKS:
        d = parse_bank(r.pages[bi].extract_text() or '', r.pages[ci].extract_text() or '')
        for yr_idx, annee in enumerate([2020,2021,2022]):
            row = {'sigle':sigle,'groupe':groupe,'annee':annee,'source':'BCEAO_2022'}
            for col in ['bilan','ressources','resultat_net','pnb','charges_exploit']:
                if col in d and yr_idx < len(d[col]):
                    row[col] = d[col][yr_idx]
            rows.append(row)
        b   = d.get('bilan')
        rn  = d.get('resultat_net')
        pnb = d.get('pnb')
        ok  = 'OK' if b else 'FAIL'
        # Cross-validate: resultat_net from bilan == last CR number
        cross = 'OK' if rn and d.get('rn_cr') and abs(rn[2]-d['rn_cr'][2]) < 10 else 'DIFF'
        b0  = f"{b[0]:>12,}"  if b  else f"{'?':>12s}"
        rn0 = f"{rn[0]:>9,}" if rn else f"{'?':>9s}"
        p0  = f"{pnb[0]:>9,}"if pnb else f"{'N/A':>9s}"
        print(f"{ok:4s} {sigle:8s} | {b0} | {rn0} | {p0} | {cross}")

    df = pd.DataFrame(rows)

    # Garder seulement 2021 et 2022 (2020 est deja dans le CSV)
    df_new = df[df['annee'].isin([2021, 2022])].copy()

    # Calculer ROA si possible
    mask = df_new['resultat_net'].notna() & df_new['bilan'].notna() & (df_new['bilan'] > 0)
    df_new.loc[mask, 'roa'] = (df_new.loc[mask,'resultat_net'] / df_new.loc[mask,'bilan'] * 100).round(2)

    print(f"\nLignes 2021-2022 extraites: {len(df_new)}")
    print(df_new[['sigle','annee','bilan','ressources','resultat_net','pnb','roa']].to_string())

    # Sauvegarder
    out = "data/bceao_2021_2022.csv"
    df_new.to_csv(out, index=False)
    print(f"\nSauvegarde: {out}")
