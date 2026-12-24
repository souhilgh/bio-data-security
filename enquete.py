#!/usr/bin/env python3
"""
TP4 - L'interro a fuité  (BioShield / CryptoBox, brique 4)

1. compare la trace avec chaque empreinte (score du sujet : rotation -60..+60 + matchTemplate)
2. affiche le tableau de TOUS les scores et applique le seuil 0,60
3. si un score > 0,60 : sa clé = clé de Vigenère -> déchiffre le message -> extrait le code
   sinon : réponse INCONNU
4. bonus : image détaillée de l'empreinte du coupable avec la zone exacte de la trace

Installation :  pip install opencv-python numpy

Nom des empreintes : CLE.png  (ex. HETRE.png)  ou  NOMTEAM_CLE.png  (ex. team12_HETRE.png)
La clé est le texte situé après le dernier "_" (ou le nom entier s'il n'y a pas de "_").

Lancer :  python enquete.py --trace tp4/trace.png --dossier tp4/empreintes --message tp4/message.txt
"""
import argparse
import re
import sys
from pathlib import Path

import cv2
import numpy as np

SEUIL = 0.60
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ----------------------------------------------------------------------
# 1. Score de ressemblance (le programme du sujet + infos sur le meilleur
#    appariement : angle, position et morceau de trace comparé)
# ----------------------------------------------------------------------
def score(trace, empreinte, detail=False):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur, best_angle, best_loc, best_tpl = -1, 0, (0, 0), None
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > meilleur:
            meilleur, best_angle, best_loc, best_tpl = mx, angle, loc, centre
    if not detail:
        return meilleur
    return meilleur, best_angle, best_loc, best_tpl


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
def charger_empreintes(dossier):
    suspects = []
    for f in sorted(Path(dossier).iterdir()):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp"):
            continue
        img = cv2.imread(str(f), 0)
        if img is None:
            continue
        cle = f.stem.rpartition("_")[2]          # "team12_HETRE" -> HETRE ; "HETRE" -> HETRE
        suspects.append({"fichier": f.name, "cle": cle.upper(), "img": img})
    return suspects


# ----------------------------------------------------------------------
# 3. Bonus : image détaillée de la zone où la trace a été prise
# ----------------------------------------------------------------------
def _titre(img, texte, hauteur=30):
    """Ajoute une barre de titre au-dessus d'une image (BGR)."""
    barre = np.full((hauteur, img.shape[1], 3), (60, 45, 30), np.uint8)
    cv2.putText(barre, texte, (8, hauteur - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    return np.vstack([barre, img])


def _largeur(img, largeur):
    h, w = img.shape[:2]
    return cv2.resize(img, (largeur, max(1, int(h * largeur / w))), interpolation=cv2.INTER_CUBIC)


def annoter(suspect, details, sortie, sc):
    _, angle, (x, y), tpl = details
    th, tw = tpl.shape
    full = suspect["img"]
    H, W = full.shape
    x1, y1, x2, y2 = x * 2, y * 2, (x + tw) * 2, (y + th) * 2        # retour à l'échelle 1

    # --- panneau gauche : empreinte entière, hors zone assombri, zone entourée ---
    base = cv2.cvtColor(full, cv2.COLOR_GRAY2BGR)
    sombre = (base * 0.30).astype(np.uint8)
    sombre[y1:y2, x1:x2] = base[y1:y2, x1:x2]
    cv2.rectangle(sombre, (x1, y1), (x2, y2), (0, 0, 255), 3)
    L = max(18, (x2 - x1) // 6)
    for (cx, cy, dx, dy) in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
        cv2.line(sombre, (cx, cy), (cx + dx * L, cy), (0, 255, 255), 5)
        cv2.line(sombre, (cx, cy), (cx, cy + dy * L), (0, 255, 255), 5)
    ctr = ((x1 + x2) // 2, (y1 + y2) // 2)
    cv2.drawMarker(sombre, ctr, (0, 255, 255), cv2.MARKER_CROSS, 24, 2)
    cv2.putText(sombre, "ZONE DE LA TRACE", (x1, max(22, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 0, 255), 2, cv2.LINE_AA)
    gauche = _titre(sombre, "Empreinte du coupable (zone de la trace en clair)")

    # --- panneaux de droite : trace tournée / zone de l'empreinte / superposition ---
    trace_t = cv2.resize(tpl, (x2 - x1, y2 - y1), interpolation=cv2.INTER_CUBIC)
    zone = full[y1:y2, x1:x2]
    trace_t = cv2.resize(trace_t, (zone.shape[1], zone.shape[0]))
    p_trace = cv2.cvtColor(trace_t, cv2.COLOR_GRAY2BGR)
    p_zone = cv2.cvtColor(zone, cv2.COLOR_GRAY2BGR)
    # superposition : trace en rouge, empreinte en cyan -> gris là où elles coïncident
    sup = np.dstack([zone, zone, trace_t])
    lw = 330
    droite = [_titre(_largeur(p, lw), t) for p, t in (
        (p_trace, f"Trace (centre) tournee de {angle:+d} deg"),
        (p_zone, "Zone correspondante de l'empreinte"),
        (sup, "Superposition (gris = coincide)"))]
    droite = np.vstack([np.pad(d, ((0, 8), (0, 0), (0, 0)), constant_values=20) for d in droite])

    # --- assemblage + bandeau d'infos ---
    hauteur = max(gauche.shape[0], droite.shape[0])
    def pad(a):
        return np.pad(a, ((0, hauteur - a.shape[0]), (0, 10), (0, 0)), constant_values=20)
    corps = np.hstack([pad(gauche), pad(droite)])
    bandeau = np.full((62, corps.shape[1], 3), (40, 28, 18), np.uint8)
    l1 = f"Coupable : cle {suspect['cle']}   |   score {sc:.2f} (seuil {SEUIL:.2f})   |   rotation de la trace : {angle:+d} deg"
    l2 = f"Zone de la trace sur l'empreinte : x de {x1} a {x2}, y de {y1} a {y2} (pixels)"
    cv2.putText(bandeau, l1, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(bandeau, l2, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)
    cv2.imwrite(str(sortie), np.vstack([bandeau, corps]))


# ----------------------------------------------------------------------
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

    print(f"\n{'Fichier':<26}{'Clé':<12}{'Score':>7}   Verdict")
    print("-" * 60)
    md = ["| Fichier | Clé | Score | Verdict |", "|---|---|---|---|"]
    for s in suspects:
        v = "AU-DESSUS du seuil" if s["score"] > SEUIL else "rejeté"
        print(f"{s['fichier']:<26}{s['cle']:<12}{s['score']:>7.2f}   {v}")
        md.append(f"| {s['fichier']} | {s['cle']} | {s['score']:.2f} | {v} |")
    print(f"\nSeuil utilisé : {SEUIL}")
    Path("scores.md").write_text("\n".join(md) + f"\n\nSeuil : {SEUIL}\n", encoding="utf-8")

    # ---- décision ----
    meilleur = suspects[0]
    if meilleur["score"] <= SEUIL:
        print(f"\nAucun score > {SEUIL} : personne n'a ce doigt (faux doigt).")
        print("Réponse à saisir :  INCONNU")
        return
    if len(suspects) > 1 and meilleur["score"] - suspects[1]["score"] < 0.25:
        print(f"\nAttention : faux jumeau possible ({suspects[1]['fichier']} : "
              f"{suspects[1]['score']:.2f}, proche mais plus bas). On garde le plus haut.")
    print(f"\nCoupable : {meilleur['fichier']}  (score {meilleur['score']:.2f}, clé {meilleur['cle']})")

    clair = vigenere_dechiffre(message, meilleur["cle"])
    print("\nTexte déchiffré :\n" + clair)
    code = extraire_code(clair)
    if code:
        print(f"\nCODE : {code}      (à saisir : {code}   ou   BSD{{{code}}})")
    else:
        print("\nTexte illisible : mauvaise clé, vérifiez le suspect.")

    annoter(meilleur, meilleur["detail"], "coupable_annote.png", meilleur["score"])
    print("Bonus : coupable_annote.png créé (zone de la trace détaillée).")


if __name__ == "__main__":
    main()