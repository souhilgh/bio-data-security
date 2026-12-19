#!/usr/bin/env python3
"""
TP4 - L'interro a fuité  (BioShield / CryptoBox, brique 4)

1. compare la trace avec chaque empreinte (score du sujet : rotation -60..+60 + matchTemplate)
2. affiche le tableau de TOUS les scores et applique le seuil 0,60
3. si un score > 0,60 : sa clé = clé de Vigenère -> déchiffre le message -> extrait le code
   sinon : réponse INCONNU
4. bonus : dessine sur l'empreinte du coupable l'endroit où la trace a été prise

Installation :  pip install opencv-python numpy

Organisation des fichiers (nommer chaque empreinte  NOMTEAM_CLE.png) :
    enquete/
      trace.png
      empreintes/
        team5_MENTHE.png
        team4_OLIVIER.png
        team36_SAPIN.png
        team24_NOYER.png
        team43_ACACIA.png
        team12_HETRE.png        <- une empreinte reçue des autres teams
      message.txt               <- le texte chiffré (copié-collé de l'énoncé)

Lancer :  python enquete.py --trace trace.png --dossier empreintes --message message.txt
"""
import argparse
import re
import sys
from pathlib import Path

import cv2

SEUIL = 0.60
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ----------------------------------------------------------------------
# 1. Score de ressemblance (le programme du sujet, + position et angle
#    du meilleur appariement pour le bonus)
# ----------------------------------------------------------------------
def score(trace, empreinte, detail=False):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur, best_angle, best_loc = -1, 0, (0, 0)
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > meilleur:
            meilleur, best_angle, best_loc = mx, angle, loc
    if not detail:
        return meilleur
    ch, cw = h // 2, w // 2          # taille du morceau comparé (échelle 0,5)
    return meilleur, best_angle, best_loc, (cw, ch)


# ----------------------------------------------------------------------
# 2. Vigenère (l'indice de clé n'avance que sur les lettres A-Z)
# ----------------------------------------------------------------------
def vigenere_dechiffre(texte, cle):
    cle = cle.upper()
    sortie, i = [], 0
    for c in texte.upper():
        if c in ALPHA:
            sortie.append(ALPHA[(ALPHA.index(c) - ALPHA.index(cle[i % len(cle)])) % 26])
            i += 1
        else:
            sortie.append(c)
    return "".join(sortie)


def extraire_code(texte_clair):
    m = re.search(r"LE CODE EST\s+([A-Z0-9]+)", texte_clair)
    return m.group(1) if m else None


# ----------------------------------------------------------------------
# 3. Vérification indépendante : attaque par "mot probable"
#    On sait que le texte se termine par « LE CODE EST <code> ».
#    Les 9 lettres de « LECODEEST » donnent 9 lettres de la clé ;
#    on cherche la période (longueur de clé) et on reconstruit la clé.
# ----------------------------------------------------------------------
def cle_par_mot_probable(chiffre, longueur_code_max=15):
    lettres = [c for c in chiffre.upper() if c in ALPHA]
    n, crib = len(lettres), "LECODEEST"
    candidats = []
    for lc in range(1, longueur_code_max + 1):
        debut = n - lc - len(crib)
        if debut < 0:
            continue
        ks = [(ALPHA.index(lettres[debut + i]) - ALPHA.index(crib[i])) % 26 for i in range(9)]
        for p in range(2, 8):
            if all(ks[i] == ks[i + p] for i in range(9 - p)) and 9 - p >= 3:
                cle = [None] * p
                for i, k in enumerate(ks):
                    cle[(debut + i) % p] = ALPHA[k]
                if None not in cle:
                    candidats.append(("".join(cle), lc))
                break
    return candidats


# ----------------------------------------------------------------------
def charger_empreintes(dossier):
    suspects = []
    for f in sorted(Path(dossier).iterdir()):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp"):
            continue
        img = cv2.imread(str(f), 0)
        if img is None:
            continue
        nom, _, cle = f.stem.rpartition("_")
        suspects.append({"fichier": f, "nom": nom or f.stem, "cle": cle.upper(), "img": img})
    return suspects


def annoter(suspect, trace, details, sortie):
    """Bonus : encadre sur l'empreinte du coupable l'endroit où la trace a été prise."""
    _, angle, (x, y), (cw, ch) = details
    img = cv2.cvtColor(suspect["img"], cv2.COLOR_GRAY2BGR)
    x1, y1, x2, y2 = x * 2, y * 2, (x + cw) * 2, (y + ch) * 2   # retour à l'échelle 1
    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 3)
    txt = f"trace ({angle:+d} deg)"
    cv2.putText(img, txt, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.imwrite(str(sortie), img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", required=True)
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--message", required=True, help="fichier texte contenant le message chiffré")
    a = ap.parse_args()

    trace = cv2.imread(a.trace, 0)
    if trace is None:
        sys.exit("Trace introuvable : " + a.trace)
    suspects = charger_empreintes(a.dossier)
    if not suspects:
        sys.exit("Aucune empreinte dans " + a.dossier)
    message = Path(a.message).read_text(encoding="utf-8")

    # ---- scores ----
    for s in suspects:
        s["detail"] = score(trace, s["img"], detail=True)
        s["score"] = s["detail"][0]
    suspects.sort(key=lambda s: s["score"], reverse=True)

    print(f"\n{'Suspect':<22}{'Clé':<12}{'Score':>7}   Verdict")
    print("-" * 56)
    md = ["| Suspect | Clé | Score | Verdict |", "|---|---|---|---|"]
    for s in suspects:
        v = "AU-DESSUS du seuil" if s["score"] > SEUIL else "rejeté"
        print(f"{s['nom']:<22}{s['cle']:<12}{s['score']:>7.2f}   {v}")
        md.append(f"| {s['nom']} | {s['cle']} | {s['score']:.2f} | {v} |")
    print(f"\nSeuil utilisé : {SEUIL}")
    Path("scores.md").write_text("\n".join(md) + f"\n\nSeuil : {SEUIL}\n", encoding="utf-8")

    # ---- décision ----
    meilleur = suspects[0]
    if meilleur["score"] <= SEUIL:
        print(f"\nAucun score > {SEUIL} : personne n'a ce doigt (faux doigt).")
        print("Réponse à saisir :  INCONNU")
        return
    if len(suspects) > 1 and meilleur["score"] - suspects[1]["score"] < 0.25:
        print(f"\nAttention : faux jumeau possible ({suspects[1]['nom']} : "
              f"{suspects[1]['score']:.2f}, proche mais plus bas). On garde le plus haut.")
    print(f"\nCoupable : {meilleur['nom']}  (score {meilleur['score']:.2f}, clé {meilleur['cle']})")

    clair = vigenere_dechiffre(message, meilleur["cle"])
    print("\nTexte déchiffré :\n" + clair)
    code = extraire_code(clair)
    if code:
        print(f"\nCODE : {code}      (à saisir : {code}   ou   BSD{{{code}}})")
    else:
        print("\nTexte illisible : mauvaise clé, vérifiez le suspect.")

    annoter(meilleur, trace, meilleur["detail"], "coupable_annote.png")
    print("Bonus : coupable_annote.png créé (rectangle rouge = zone de la trace).")

    # ---- vérification indépendante ----
    cands = cle_par_mot_probable(message)
    if cands:
        print("\nVérification (attaque par mot probable « LE CODE EST ») : clé probable =",
              ", ".join(sorted({c for c, _ in cands})))


if __name__ == "__main__":
    main()