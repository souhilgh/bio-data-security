#!/usr/bin/env python3
"""
BioShield - CryptoBox (Brique 1 + TP2 Vigenère)
César, Substitution, Transposition par colonnes, Vigenère + Casseur de Vigenère
(L connue, ou L inconnue avec balayage automatique L = 2..10)
Sans bibliothèque de cryptographie. Interface : Tkinter.   Lancer :  python app_final.py
"""
from collections import Counter
import random
import string
import sys
import unicodedata
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

ALPHA = string.ascii_uppercase


# ======================================================================
#  LOGIQUE CRYPTO - BRIQUE 1
# ======================================================================
def strip_accents_upper(text: str) -> str:
    """Met en majuscules et retire les accents (garde espaces/ponctuation/chiffres)."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text.upper()


def clean(text: str) -> str:
    """Majuscules A-Z uniquement : sans espaces, accents ni ponctuation."""
    return "".join(c for c in strip_accents_upper(text) if c in ALPHA)


# ---------- César : C = (M + k) mod 26 ----------
def caesar_encrypt(msg: str, k: int) -> str:
    return "".join(ALPHA[(ALPHA.index(c) + k) % 26] for c in clean(msg))


def caesar_decrypt(msg: str, k: int) -> str:
    return caesar_encrypt(msg, -k)


# ---------- Détection du texte "qui a du sens" ----------
FR_FREQ = dict(zip(ALPHA, [
    7.64, 0.90, 3.26, 3.67, 14.72, 1.07, 0.87, 0.74, 7.53, 0.55, 0.05, 5.46, 2.97,
    7.10, 5.80, 2.52, 1.36, 6.69, 7.95, 7.24, 6.31, 1.84, 0.05, 0.43, 0.13, 0.33]))
FR_WORDS = set("""
DE LA LE LES UN UNE DES DU ET EN AU AUX EST SONT ETE ETRE AVOIR A AI AS ONT AVEC SANS SOUS SUR DANS PAR POUR
CE CET CETTE CES SE SA SON SES MON MA MES TON TA TES NOTRE NOS VOTRE VOS LEUR LEURS JE TU IL ELLE ON NOUS VOUS ILS ELLES
ME TE LUI Y NE PAS PLUS RIEN JAMAIS TOUT TOUS TOUTE TOUTES TRES BIEN MAL MAIS OU DONC OR NI CAR SI QUE QUI QUOI DONT QUAND COMME
COMMENT POURQUOI PUIS ALORS AUSSI ENCORE DEJA TOUJOURS ICI LA LAS BAS HAUT PEU BEAUCOUP ASSEZ TROP MOINS FAIRE FAIT FAIS FONT
DIRE DIT VOIR VU ALLER VA VONT VENIR VIENT POUVOIR PEUT VEUT VOULOIR DOIT DEVOIR SAVOIR SAIT FAUT PRENDRE PREND METTRE MET
DONNER DONNE TROUVER PARLER ARRIVER PASSER RESTER TENIR TIENT CROIRE
BONJOUR BONSOIR SALUT MERCI AMI AMIS AMIE AMIES MESSAGE MESSAGES SECRET SECRETS CLE CLES CODE CODES MOT MOTS TEXTE LETTRE LETTRES
CHIFFRE CHIFFREMENT CRYPTO CRYPTAGE CESAR ORDRE ORDRES ATTAQUE ATTAQUER DEFENSE ENNEMI ENNEMIS ARMEE TROUPES SOLDAT SOLDATS
CHATEAU PONT PORTE PORTES MUR MURS TOUR TOURS VILLE VILLAGE ROUTE CHEMIN FORET RIVIERE MONTAGNE MER OCEAN ILE PLAGE
RENDEZ RENDEZVOUS MIDI MINUIT MATIN SOIR NUIT JOUR JOURS HEURE HEURES DEMAIN HIER AUJOURDHUI SEMAINE MOIS ANNEE LUNDI MARDI MERCREDI
JEUDI VENDREDI SAMEDI DIMANCHE
PREMIER PREMIERE DEUX TROIS QUATRE CINQ SIX SEPT HUIT NEUF DIX VINGT CENT MILLE
GRAND GRANDE PETIT PETITE BON BONNE NOUVEAU NOUVELLE VIEUX VIEILLE AUTRE AUTRES MEME MEMES SEUL SEULE VRAI VRAIE FAUX
HOMME HOMMES FEMME FEMMES ENFANT ENFANTS PERE MERE FRERE SOEUR FILS FILLE ROI REINE CHEF MAITRE MONDE VIE MORT TEMPS CHOSE CHOSES
MAISON MAISONS ECOLE CLASSE COURS EXAMEN TRAVAIL PROJET OUTIL OUTILS GROUPE EQUIPE BINOME DEPOT SUJET REPONSE QUESTION
LIRE ECRIRE TROUVE TROUVEZ LISEZ BRAVO FELICITATIONS VICTOIRE GAGNE REUSSI DECHIFFRE DECHIFFREMENT
ENVOYER ENVOYE ENVOYEZ APPORTER APPORTEZ ATTENDRE ATTENDEZ PARTIR PARTEZ ARRIVEZ VENEZ ALLEZ SUIVRE SUIVEZ CACHER CACHE CACHEZ
OR ARGENT TRESOR CARTE CARTES PLAN PLANS PLACE PLACES LIEU NORD SUD EST OUEST GAUCHE DROITE DEVANT DERRIERE
AVANT APRES PENDANT DEPUIS JUSQUE VERS CHEZ ENTRE CONTRE SELON SAUF
EAU FEU TERRE AIR SOLEIL LUNE ETOILE CIEL
""".split())
BIGRAMS = set("ES LE DE EN RE NT ON ER TE EL AN SE ET LA AI IT ME OU EM IE UR TI EU QU IS NE ND OR NS EC AR UN RA TA LL DA SS TR PA PO CE CO OM US RI IN AL RO MA LI EX UE IL".split())
MAX_WORD = max(len(w) for w in FR_WORDS)


def word_coverage(text: str) -> float:
    n = len(text)
    if n == 0:
        return 0.0
    best = [0] * (n + 1)
    for i in range(1, n + 1):
        best[i] = best[i - 1]
        for length in range(2, min(MAX_WORD, i) + 1):
            if text[i - length:i] in FR_WORDS:
                weight = length * length if length >= 3 else 2
                best[i] = max(best[i], best[i - length] + weight)
    return best[n] / n


def french_score(text: str) -> float:
    n = len(text)
    if n < 2:
        return -1e9
    chi2 = sum((text.count(l) - p * n / 100) ** 2 / (p * n / 100) for l, p in FR_FREQ.items()) / n
    bigrams = sum(text[i:i + 2] in BIGRAMS for i in range(n - 1)) / (n - 1)
    vowels = sum(text.count(v) for v in "AEIOUY") / n
    return 3 * word_coverage(text) + 6 * bigrams - 0.25 * chi2 - 4 * abs(vowels - 0.45)


def bigram_ratio(text: str) -> float:
    """Part des paires de lettres consécutives qui sont des bigrammes français courants."""
    t = clean(text)
    if len(t) < 2:
        return 0.0
    return sum(t[i:i + 2] in BIGRAMS for i in range(len(t) - 1)) / (len(t) - 1)


def caesar_bruteforce(msg: str):
    msg = clean(msg)
    results = [(k, caesar_decrypt(msg, k)) for k in range(1, 26)]
    ranked = sorted(results, key=lambda r: french_score(r[1]), reverse=True)
    return results, ranked[0], ranked[:3]


# ---------- Substitution ----------
def valid_sub_key(key: str) -> bool:
    return len(key) == 26 and set(key) == set(ALPHA)


def random_sub_key() -> str:
    letters = list(ALPHA)
    random.shuffle(letters)
    return "".join(letters)


def sub_encrypt(msg: str, key: str) -> str:
    return "".join(key[ALPHA.index(c)] for c in clean(msg))


def sub_decrypt(msg: str, key: str) -> str:
    return "".join(ALPHA[key.index(c)] for c in clean(msg))


# ---------- Transposition par colonnes ----------
def column_order(keyword: str):
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def trans_encrypt(msg: str, keyword: str) -> str:
    msg, n = clean(msg), len(keyword)
    msg += "X" * (-len(msg) % n)
    rows = [msg[i:i + n] for i in range(0, len(msg), n)]
    return "".join("".join(r[c] for r in rows) for c in column_order(keyword))


def trans_decrypt(msg: str, keyword: str) -> str:
    msg, n = clean(msg), len(keyword)
    if len(msg) % n:
        raise ValueError("La longueur du message doit être un multiple de la longueur du mot-clé.")
    nrows = len(msg) // n
    cols = {c: msg[pos * nrows:(pos + 1) * nrows] for pos, c in enumerate(column_order(keyword))}
    return "".join(cols[c][r] for r in range(nrows) for c in range(n))


# ======================================================================
#  LOGIQUE CRYPTO - TP2 VIGENÈRE (PARTIE A, PARTIE B, BONUS)
# ======================================================================
def vigenere_transform(text: str, key: str, decrypt: bool = False) -> str:
    """
    Partie A :
    - Tout en majuscules, accents retirés.
    - Espaces, chiffres et ponctuation recopiés tels quels.
    - La clé n'avance que sur les lettres A-Z.
    """
    clean_key = clean(key)
    if not clean_key:
        raise ValueError("La clé Vigenère doit contenir au moins une lettre (A-Z).")

    prepared = strip_accents_upper(text)
    out = []
    key_idx = 0
    for ch in prepared:
        if ch in ALPHA:
            shift = ALPHA.index(clean_key[key_idx % len(clean_key)])
            if decrypt:
                shift = -shift
            out.append(ALPHA[(ALPHA.index(ch) + shift) % 26])
            key_idx += 1
        else:
            out.append(ch)
    return "".join(out)


def vigenere_encrypt(text: str, key: str) -> str:
    return vigenere_transform(text, key, decrypt=False)


def vigenere_decrypt(text: str, key: str) -> str:
    return vigenere_transform(text, key, decrypt=True)


def vigenere_break(ciphertext: str, key_len: int):
    """
    Partie B : casseur par fréquence de 'E' dans L colonnes.
    Retourne (key, details, plaintext).
    """
    if key_len < 1:
        raise ValueError("La longueur L de la clé doit être supérieure ou égale à 1.")
    letters = clean(ciphertext)
    if not letters:
        raise ValueError("Le texte chiffré ne contient aucune lettre A-Z.")

    key_chars = []
    details = []

    for col in range(key_len):
        col_letters = letters[col::key_len]
        if not col_letters:
            key_chars.append("A")
            details.append((col + 1, "-", 0, "A"))
            continue
        counts = Counter(col_letters)
        # Lettre la plus fréquente (en cas d'égalité, ordre alphabétique)
        most_common_char, freq = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0]

        # Sujet TP2 : la lettre la plus fréquente est supposée être
        # un E chiffré. Décalage = lettre fréquente - E (modulo 26).
        shift = (
            ALPHA.index(most_common_char)
            - ALPHA.index("E")
        ) % 26
        k_char = ALPHA[shift]
        key_chars.append(k_char)
        details.append((col + 1, most_common_char, freq, k_char))

    found_key = "".join(key_chars)
    plaintext = vigenere_decrypt(ciphertext, found_key)
    return found_key, details, plaintext


READABLE_THRESHOLD = 0.45  # part de bigrammes français courants au-delà de laquelle on juge le texte lisible


def vigenere_scan(ciphertext: str, lmin: int = 2, lmax: int = 10):
    """
    Bonus : longueur inconnue. Essaie L = lmin..lmax avec le casseur.
    Un texte est jugé lisible si bigram_ratio >= READABLE_THRESHOLD.
    La bonne longueur est la PLUS PETITE qui donne un texte lisible
    (les multiples de la vraie longueur donnent aussi un texte lisible).
    Si aucune ne dépasse le seuil, on retient celle au meilleur score.
    Retourne (liste de (L, clé, score, texte), L_retenue).
    """
    if not clean(ciphertext):
        raise ValueError("Le texte chiffré ne contient aucune lettre A-Z.")
    rows = []
    for L in range(lmin, lmax + 1):
        key, _, plain = vigenere_break(ciphertext, L)
        rows.append((L, key, bigram_ratio(plain), plain))
    readable = [r for r in rows if r[2] >= READABLE_THRESHOLD]
    chosen = readable[0][0] if readable else max(rows, key=lambda r: r[2])[0]
    return rows, chosen


# ======================================================================
#  INTERFACE DESKTOP (SIDEBAR + CARTES MODERNES)
# ======================================================================
BG = "#090d16"
SIDEBAR_BG = "#0d1322"
SURFACE = "#10182b"
CARD = "#131c31"
INPUT = "#0b1120"
BORDER = "#22304f"
FG = "#edf2ff"
MUTED = "#8d9bb8"
ACCENT = "#4f46e5"
ACCENT_H = "#6366f1"
GHOST = "#1d2842"
GHOST_H = "#28375a"
OK = "#34d399"
BADGE_BG = "#1a2540"

UI = "TkDefaultFont"
MONO = "TkFixedFont"


def pick_fonts():
    global UI, MONO
    fams = set(tkfont.families())
    for f in ("Segoe UI", "SF Pro Text", "Inter", "Helvetica Neue", "Ubuntu", "Noto Sans", "DejaVu Sans"):
        if f in fams:
            UI = f
            break
    for f in ("Cascadia Mono", "Consolas", "SF Mono", "Menlo", "JetBrains Mono", "DejaVu Sans Mono"):
        if f in fams:
            MONO = f
            break


def copy_text(widget, text, btn=None):
    widget.clipboard_clear()
    widget.clipboard_append(text)
    widget.update()
    if btn is not None:
        btn.flash("Copié ✓")


class Btn(tk.Canvas):
    """Bouton desktop arrondi avec effet de survol."""

    def __init__(self, parent, text, command, kind="primary", bg=CARD, padx=16, height=34):
        self._font = tkfont.Font(family=UI, size=10, weight="bold")
        self._padx, self._h = padx, height
        self.base_text = self.text = text
        self.command = command
        self.colors = (ACCENT, ACCENT_H) if kind == "primary" else (GHOST, GHOST_H)
        self.current = self.colors[0]
        super().__init__(parent, width=self._font.measure(text) + 2 * padx, height=height,
                         bg=bg, highlightthickness=0, cursor="hand2")
        self._draw()
        self.bind("<Enter>", lambda e: self._paint(self.colors[1]))
        self.bind("<Leave>", lambda e: self._paint(self.colors[0]))
        self.bind("<ButtonRelease-1>", lambda e: self.command() if self.command else None)

    def _draw(self):
        self.delete("all")
        w, h, r = int(self["width"]), self._h, 8
        pts = [r, 0, w - r, 0, w, 0, w, r, w, h - r, w, h, w - r, h, r, h, 0, h, 0, h - r, 0, r, 0, 0]
        self.create_polygon(pts, smooth=True, fill=self.current, outline=self.current)
        self.create_text(w / 2, h / 2, text=self.text, fill="white", font=self._font)

    def _paint(self, color):
        self.current = color
        self._draw()

    def set_text(self, text):
        self.base_text = self.text = text
        self.configure(width=self._font.measure(text) + 2 * self._padx)
        self._draw()

    def flash(self, text, ms=1200):
        self.text = text
        self._draw()
        self.after(ms, self._restore)

    def _restore(self):
        self.text = self.base_text
        self._draw()


def make_readonly(t: tk.Text):
    def on_key(e):
        if e.state & 0x4 and e.keysym.lower() == "c":
            return None
        if e.keysym in ("Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next"):
            return None
        return "break"

    def select_all(_):
        t.tag_add("sel", "1.0", "end-1c")
        return "break"

    t.bind("<Key>", on_key)
    t.bind("<Control-a>", select_all)
    t.bind("<Control-A>", select_all)
    t.bind("<Button-1>", lambda e: t.focus_set())


def label(parent, text, size=10, bold=False, color=FG, bg=CARD, **kw):
    return tk.Label(parent, text=text, font=(UI, size, "bold" if bold else "normal"),
                    fg=color, bg=bg, **kw)


def entry(parent, var, width=24, mono=True, **kw):
    return tk.Entry(parent, textvariable=var, width=width, font=(MONO if mono else UI, 11),
                    bg=INPUT, fg=FG, insertbackground=FG, relief="flat", highlightthickness=1,
                    highlightbackground=BORDER, highlightcolor=ACCENT_H, **kw)


def spin(parent, var, from_=0, to=25, width=5):
    return tk.Spinbox(parent, from_=from_, to=to, width=width, textvariable=var, font=(MONO, 11, "bold"),
                      bg=INPUT, fg=FG, insertbackground=FG, relief="flat", justify="center",
                      buttonbackground=GHOST, highlightthickness=1, highlightbackground=BORDER,
                      highlightcolor=ACCENT_H, wrap=True)


class TextArea(tk.Frame):
    def __init__(self, parent, title, height=3, readonly=False):
        super().__init__(parent, bg=CARD)
        head = tk.Frame(self, bg=CARD)
        head.pack(fill="x", pady=(0, 5))
        label(head, title, 9, True, MUTED).pack(side="left")
        self.readonly = readonly
        self.text = tk.Text(self, height=height, wrap="word", font=(MONO, 11), bg=INPUT,
                            fg=OK if readonly else FG, insertbackground=FG, relief="flat",
                            padx=10, pady=8, highlightthickness=1, highlightbackground=BORDER,
                            highlightcolor=ACCENT_H, selectbackground=ACCENT, selectforeground="white")
        self.text.pack(fill="x")
        if readonly:
            make_readonly(self.text)
            self.btn = Btn(head, "Copier", lambda: copy_text(self, self.get(), self.btn),
                           kind="ghost", height=25, padx=12)
            self.btn.pack(side="right")

    def get(self):
        return self.text.get("1.0", "end").rstrip("\n")

    def set(self, value):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", value)


def card(parent, title, subtitle=""):
    outer = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
    outer.pack(fill="x", padx=6, pady=8)
    inner = tk.Frame(outer, bg=CARD)
    inner.pack(fill="x", padx=20, pady=16)
    label(inner, title, 13, True).pack(anchor="w")
    if subtitle:
        label(inner, subtitle, 9, False, MUTED).pack(anchor="w", pady=(2, 0))
    tk.Frame(inner, bg=CARD, height=10).pack()
    return inner


def row(parent, pady=(12, 0)):
    r = tk.Frame(parent, bg=CARD)
    r.pack(fill="x", pady=pady)
    return r


class ScrollFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.win, width=e.width))
        self.bind("<Enter>", lambda e: self._bind_wheel())
        self.bind("<Leave>", lambda e: self._unbind_wheel())

    def _bind_wheel(self):
        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", self._wheel)
        self.bind_all("<Button-5>", self._wheel)

    def _unbind_wheel(self):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.unbind_all(ev)

    def _wheel(self, e):
        if isinstance(e.widget, ttk.Treeview):
            return
        if self.inner.winfo_height() <= self.canvas.winfo_height():
            return
        if e.num == 4:
            step = -2
        elif e.num == 5:
            step = 2
        else:
            step = int(-e.delta / 120) * 2 if abs(e.delta) >= 120 else (-2 if e.delta > 0 else 2)
        self.canvas.yview_scroll(step, "units")


# ======================================================================
#  ONGLETS BRIQUE 1
# ======================================================================
class CaesarTab(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)
        c = card(self, "Chiffrement César", "C = (M + k) mod 26 — choisissez la clé k")
        self.enc_in = TextArea(c, "MESSAGE CLAIR", 2)
        self.enc_in.pack(fill="x")
        r = row(c)
        label(r, "Clé k").pack(side="left")
        self.enc_k = tk.StringVar(value="3")
        spin(r, self.enc_k).pack(side="left", padx=10)
        Btn(r, "Chiffrer", self.encrypt).pack(side="left")
        self.enc_out = TextArea(c, "MESSAGE CHIFFRÉ", 2, readonly=True)
        self.enc_out.pack(fill="x", pady=(14, 0))

        d = card(self, "Déchiffrement César", "Avec la clé connue, ou en testant les 25 clés (force brute)")
        self.dec_in = TextArea(d, "MESSAGE CHIFFRÉ", 2)
        self.dec_in.pack(fill="x")
        self.mode = tk.StringVar(value="key")
        r = row(d)
        for text, val in (("Avec la clé k", "key"), ("Force brute (25 clés)", "brute")):
            tk.Radiobutton(r, text=text, variable=self.mode, value=val, command=self._mode_changed,
                           font=(UI, 10), fg=FG, bg=CARD, selectcolor=INPUT, activebackground=CARD,
                           activeforeground=ACCENT_H, highlightthickness=0, bd=0,
                           cursor="hand2").pack(side="left", padx=(0, 18))

        self.key_zone = tk.Frame(d, bg=CARD)
        r = row(self.key_zone)
        label(r, "Clé k").pack(side="left")
        self.dec_k = tk.StringVar(value="3")
        spin(r, self.dec_k).pack(side="left", padx=10)
        Btn(r, "Déchiffrer", self.decrypt).pack(side="left")
        self.dec_out = TextArea(self.key_zone, "MESSAGE CLAIR", 2, readonly=True)
        self.dec_out.pack(fill="x", pady=(14, 0))

        self.brute_zone = tk.Frame(d, bg=CARD)
        r = row(self.brute_zone)
        Btn(r, "Lancer la force brute", self.brute).pack(side="left")
        self.toggle_btn = Btn(r, "Masquer les résultats", self.toggle, kind="ghost")
        self.toggle_btn.pack(side="left", padx=10)

        self.list_zone = tk.Frame(self.brute_zone, bg=CARD)
        self.list_zone.pack(fill="x", pady=(12, 0))
        wrap = tk.Frame(self.list_zone, bg=CARD)
        wrap.pack(fill="x")
        self.tree = ttk.Treeview(wrap, columns=("k", "txt"), show="headings", height=10,
                                 selectmode="browse")
        self.tree.heading("k", text="CLÉ k")
        self.tree.heading("txt", text="TEXTE OBTENU")
        self.tree.column("k", width=70, anchor="center", stretch=False)
        self.tree.column("txt", width=560)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="x", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("best", foreground=OK)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self.copy_selected())
        self.tree.bind("<Control-c>", lambda e: self.copy_selected())
        self.sel_area = TextArea(self.list_zone, "LIGNE SÉLECTIONNÉE (cliquez sur une ligne du tableau)",
                                 2, readonly=True)
        self.sel_area.pack(fill="x", pady=(12, 0))

        self.best_zone = tk.Frame(self.brute_zone, bg=CARD)
        self.best_title = label(self.best_zone, "", 12, True, OK)
        self.best_title.pack(anchor="w", pady=(4, 8))
        self.best_area = TextArea(self.best_zone, "MESSAGE LISIBLE TROUVÉ", 2, readonly=True)
        self.best_area.pack(fill="x")
        self.others = label(self.best_zone, "", 9, False, MUTED, justify="left", anchor="w")
        self.others.pack(anchor="w", pady=(10, 0))

        self.results, self.best, self.top3, self.hidden = [], None, [], False
        self._mode_changed()

    def _mode_changed(self):
        self.key_zone.pack_forget()
        self.brute_zone.pack_forget()
        if self.mode.get() == "key":
            self.key_zone.pack(fill="x")
        else:
            self.brute_zone.pack(fill="x")

    def _k(self, var):
        try:
            return int(var.get()) % 26
        except ValueError:
            messagebox.showerror("Clé invalide", "La clé k doit être un entier entre 0 et 25.")
            return None

    def encrypt(self):
        k = self._k(self.enc_k)
        if k is not None:
            self.enc_out.set(caesar_encrypt(self.enc_in.get(), k))

    def decrypt(self):
        k = self._k(self.dec_k)
        if k is not None:
            self.dec_out.set(caesar_decrypt(self.dec_in.get(), k))

    def brute(self):
        msg = clean(self.dec_in.get())
        if not msg:
            messagebox.showinfo("BioShield", "Entrez d'abord un message chiffré.")
            return
        self.results, self.best, self.top3 = caesar_bruteforce(msg)
        self.tree.delete(*self.tree.get_children())
        for k, txt in self.results:
            self.tree.insert("", "end", iid=str(k), values=(k, txt),
                             tags=("best",) if k == self.best[0] else ())
        self.tree.selection_set(str(self.best[0]))
        self.tree.see(str(self.best[0]))
        self.hidden = True
        self.toggle()

    def _selected(self):
        sel = self.tree.selection()
        return self.tree.item(sel[0], "values") if sel else None

    def _on_select(self, _e=None):
        v = self._selected()
        if v:
            self.sel_area.set(str(v[1]))

    def copy_selected(self):
        v = self._selected()
        if v:
            copy_text(self, str(v[1]))
            self.sel_area.btn.flash("Copié ✓")

    def toggle(self):
        if not self.results:
            return
        self.hidden = not self.hidden
        if self.hidden:
            self.list_zone.pack_forget()
            k, txt = self.best
            self.best_title.config(text=f"✔ Clé la plus probable : k = {k}")
            self.best_area.set(txt)
            others = [f"k = {kk} → {t}" for kk, t in self.top3[1:]]
            self.others.config(text="Autres candidats : " + "   |   ".join(others) if others else "")
            self.best_zone.pack(fill="x", pady=(12, 0))
            self.toggle_btn.set_text("Afficher tous les résultats")
        else:
            self.best_zone.pack_forget()
            self.list_zone.pack(fill="x", pady=(12, 0))
            self.toggle_btn.set_text("Masquer les résultats")


class SubstitutionTab(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)
        c = card(self, "Chiffrement par substitution", "La clé est un alphabet de 26 lettres, généré aléatoirement")
        self.enc_in = TextArea(c, "MESSAGE CLAIR", 2)
        self.enc_in.pack(fill="x")
        r = row(c)
        label(r, "Clé").pack(side="left")
        self.enc_key = tk.StringVar()
        entry(r, self.enc_key, 30, state="readonly", readonlybackground=INPUT).pack(side="left", padx=10, ipady=4)
        Btn(r, "Générer", self.generate, kind="ghost").pack(side="left")
        self.copy_key_btn = Btn(r, "Copier la clé", lambda: copy_text(self, self.enc_key.get(), self.copy_key_btn),
                                kind="ghost")
        self.copy_key_btn.pack(side="left", padx=8)
        Btn(r, "Chiffrer", self.encrypt).pack(side="left")
        self.enc_out = TextArea(c, "MESSAGE CHIFFRÉ", 2, readonly=True)
        self.enc_out.pack(fill="x", pady=(14, 0))

        d = card(self, "Déchiffrement par substitution", "Saisissez la clé de 26 lettres")
        self.dec_in = TextArea(d, "MESSAGE CHIFFRÉ", 2)
        self.dec_in.pack(fill="x")
        r = row(d)
        label(r, "Clé").pack(side="left")
        self.dec_key = tk.StringVar()
        entry(r, self.dec_key, 30).pack(side="left", padx=10, ipady=4)
        Btn(r, "Déchiffrer", self.decrypt).pack(side="left")
        self.dec_out = TextArea(d, "MESSAGE CLAIR", 2, readonly=True)
        self.dec_out.pack(fill="x", pady=(14, 0))

    def generate(self):
        self.enc_key.set(random_sub_key())

    def encrypt(self):
        if not self.enc_key.get():
            self.generate()
        self.enc_out.set(sub_encrypt(self.enc_in.get(), self.enc_key.get()))

    def decrypt(self):
        key = clean(self.dec_key.get())
        if not valid_sub_key(key):
            messagebox.showerror("Clé invalide",
                                 "La clé doit contenir exactement 26 lettres, toutes différentes (A-Z).")
            return
        self.dec_out.set(sub_decrypt(self.dec_in.get(), key))


class TranspositionTab(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)
        c = card(self, "Chiffrement par transposition", "Écriture en lignes sous le mot-clé, lecture par colonnes (ordre alphabétique)")
        self.enc_in = TextArea(c, "MESSAGE CLAIR", 2)
        self.enc_in.pack(fill="x")
        r = row(c)
        label(r, "Mot-clé").pack(side="left")
        self.enc_key = tk.StringVar()
        entry(r, self.enc_key, 22).pack(side="left", padx=10, ipady=4)
        Btn(r, "Chiffrer", self.encrypt).pack(side="left")
        self.enc_out = TextArea(c, "MESSAGE CHIFFRÉ", 2, readonly=True)
        self.enc_out.pack(fill="x", pady=(14, 0))
        label(c, "GRILLE UTILISÉE", 9, True, MUTED).pack(anchor="w", pady=(14, 4))
        self.grid_view = tk.Label(c, text="—", font=(MONO, 11), bg=INPUT, fg=MUTED, justify="left",
                                  anchor="w", padx=12, pady=10)
        self.grid_view.pack(fill="x")

        d = card(self, "Déchiffrement par transposition", "Saisissez le mot-clé")
        self.dec_in = TextArea(d, "MESSAGE CHIFFRÉ", 2)
        self.dec_in.pack(fill="x")
        r = row(d)
        label(r, "Mot-clé").pack(side="left")
        self.dec_key = tk.StringVar()
        entry(r, self.dec_key, 22).pack(side="left", padx=10, ipady=4)
        Btn(r, "Déchiffrer", self.decrypt).pack(side="left")
        self.dec_out = TextArea(d, "MESSAGE CLAIR", 2, readonly=True)
        self.dec_out.pack(fill="x", pady=(14, 0))

    def _keyword(self, var):
        kw = clean(var.get())
        if not kw:
            messagebox.showerror("Mot-clé invalide", "Entrez un mot-clé (lettres A-Z).")
            return None
        return kw

    def encrypt(self):
        kw = self._keyword(self.enc_key)
        if not kw:
            return
        msg = clean(self.enc_in.get())
        self.enc_out.set(trans_encrypt(msg, kw))
        n = len(kw)
        padded = msg + "X" * (-len(msg) % n)
        nums = [0] * n
        for pos, c in enumerate(column_order(kw)):
            nums[c] = pos + 1
        fmt = lambda items: " ".join(f"{x:^3}" for x in items)
        lines = [fmt(kw), fmt(nums), "─" * (4 * n - 1)]
        lines += [fmt(padded[i:i + n]) for i in range(0, len(padded), n)]
        self.grid_view.config(text="\n".join(lines), fg=FG)

    def decrypt(self):
        kw = self._keyword(self.dec_key)
        if not kw:
            return
        try:
            self.dec_out.set(trans_decrypt(self.dec_in.get(), kw))
        except ValueError as e:
            messagebox.showerror("Message invalide", str(e))


# ======================================================================
#  ONGLET TP2 - VIGENÈRE (PARTIE A + PARTIE B + BONUS)
# ======================================================================
class VigenereTab(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)

        # ---- Partie A ----
        a = card(
            self,
            "TP2 · Partie A — Chiffrer et déchiffrer avec Vigenère",
            "Majuscules sans accents · espaces, chiffres et ponctuation conservés · clé avancée uniquement sur les lettres",
        )
        self.va_in = TextArea(a, "TEXTE D'ENTRÉE (CLAIR OU CHIFFRÉ)", 3)
        self.va_in.pack(fill="x")

        r = row(a)
        label(r, "Clé Vigenère").pack(side="left")
        self.va_key = tk.StringVar(value="CLE")
        entry(r, self.va_key, 24).pack(side="left", padx=10, ipady=4)
        Btn(r, "Chiffrer", self.do_encrypt).pack(side="left")
        Btn(r, "Déchiffrer", self.do_decrypt, kind="ghost").pack(side="left", padx=8)
        Btn(r, "Exemple TP", self.load_sample_a, kind="ghost").pack(side="left")

        self.va_out = TextArea(a, "RÉSULTAT VIGENÈRE", 3, readonly=True)
        self.va_out.pack(fill="x", pady=(14, 0))

        # ---- Partie B + Bonus (texte partagé) ----
        b = card(
            self,
            "TP2 · Partie B — Casseur de Vigenère",
            "L connue : découpe en L colonnes · lettre la plus fréquente = E chiffré · décalage = lettre − E (mod 26)",
        )
        self.vb_in = TextArea(b, "TEXTE CHIFFRÉ (EN FRANÇAIS, ASSEZ LONG)", 4)
        self.vb_in.pack(fill="x")

        rb = row(b)
        label(rb, "Longueur de clé L").pack(side="left")
        self.vb_len = tk.StringVar(value="6")
        spin(rb, self.vb_len, from_=1, to=30, width=5).pack(side="left", padx=10)
        Btn(rb, "Retrouver la clé & déchiffrer", self.do_break).pack(side="left")

        rs = row(b)
        label(rs, "Bonus · L inconnue :", 10, True, MUTED).pack(side="left")
        Btn(rs, "Essayer L = 2 à 10", self.do_scan, kind="ghost").pack(side="left", padx=10)

        self.key_banner = label(b, "Clé retrouvée : —", 12, True, OK)
        self.key_banner.pack(anchor="w", pady=(14, 6))

        self.cols_view = tk.Label(
            b,
            text="Détail : aucune analyse effectuée.",
            font=(MONO, 10), bg=INPUT, fg=MUTED, justify="left", anchor="w", padx=12, pady=10,
        )
        self.cols_view.pack(fill="x")

        self.vb_out = TextArea(b, "TEXTE DÉCHIFFRÉ", 4, readonly=True)
        self.vb_out.pack(fill="x", pady=(14, 0))

    def load_sample_a(self):
        self.va_key.set("CLE")
        self.va_in.set("ATTAQUE A L'AUBE")
        self.do_encrypt()

    def _get_key(self):
        kw = clean(self.va_key.get())
        if not kw:
            messagebox.showerror("Clé invalide", "Entrez une clé contenant au moins une lettre A-Z.")
            return None
        return kw

    def do_encrypt(self):
        kw = self._get_key()
        if not kw:
            return
        try:
            self.va_out.set(vigenere_encrypt(self.va_in.get(), kw))
        except ValueError as e:
            messagebox.showerror("Erreur Vigenère", str(e))

    def do_decrypt(self):
        kw = self._get_key()
        if not kw:
            return
        try:
            self.va_out.set(vigenere_decrypt(self.va_in.get(), kw))
        except ValueError as e:
            messagebox.showerror("Erreur Vigenère", str(e))

    def do_break(self):
        cipher = self.vb_in.get()
        if not clean(cipher):
            messagebox.showinfo("BioShield", "Collez d'abord un texte chiffré pour lancer le casseur.")
            return
        try:
            L = int(self.vb_len.get())
            key, details, plain = vigenere_break(cipher, L)
        except ValueError as e:
            messagebox.showerror("Paramètre invalide", str(e))
            return

        self.key_banner.config(text=f"Clé retrouvée (L = {L}) : {key}")
        lines = [
            f"Colonne {col:02d} : max = '{ch}' ({freq}x)  ->  décalage ({ch} - E) mod 26  ->  lettre '{k_ch}'"
            for col, ch, freq, k_ch in details
        ]
        self.cols_view.config(text="\n".join(lines), fg=FG)
        self.vb_out.set(plain)

    def do_scan(self):
        cipher = self.vb_in.get()
        if not clean(cipher):
            messagebox.showinfo("BioShield", "Collez d'abord un texte chiffré pour lancer le balayage.")
            return
        try:
            rows, chosen = vigenere_scan(cipher, 2, 10)
        except ValueError as e:
            messagebox.showerror("Paramètre invalide", str(e))
            return

        lines = []
        for L, key, score, plain in rows:
            mark = "✔" if L == chosen else " "
            ok = "lisible" if score >= READABLE_THRESHOLD else "illisible"
            lines.append(f"{mark} L = {L:2d} | clé {key:<10} | score {score:.2f} ({ok}) | {plain[:38].replace(chr(10), ' ')}")
        self.cols_view.config(text="\n".join(lines), fg=FG)

        best = next(r for r in rows if r[0] == chosen)
        self.vb_len.set(str(chosen))
        self.key_banner.config(text=f"Longueur retenue : L = {chosen}  ·  Clé : {best[1]}")
        self.vb_out.set(best[3])


# ======================================================================
#  APPLICATION DESKTOP PRINCIPALE (SIDEBAR GAUCHE + ZONE CONTENU)
# ======================================================================
class BioShieldApp(tk.Tk):
    def __init__(self):
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
        super().__init__()
        pick_fonts()
        self.title("BioShield — CryptoBox Desktop")
        self.geometry("1120x820")
        self.minsize(920, 640)
        self.configure(bg=BG)
        self._style()

        self.welcome = self._build_welcome()
        self.main = self._build_main()
        self.welcome.pack(fill="both", expand=True)

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", background=INPUT, fieldbackground=INPUT, foreground=FG,
                    rowheight=30, font=(MONO, 11), borderwidth=0, relief="flat")
        s.configure("Treeview.Heading", background=GHOST, foreground=MUTED, font=(UI, 9, "bold"),
                    relief="flat", padding=(8, 7))
        s.map("Treeview.Heading", background=[("active", GHOST_H)])
        s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        s.configure("Vertical.TScrollbar", background=GHOST, troughcolor=SURFACE, bordercolor=SURFACE,
                    arrowcolor=MUTED, lightcolor=GHOST, darkcolor=GHOST, relief="flat")
        s.map("Vertical.TScrollbar", background=[("active", GHOST_H)])

    def _build_welcome(self):
        f = tk.Frame(self, bg=BG)
        box = tk.Frame(f, bg=BG)
        box.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(box, text="🛡", font=("Segoe UI Emoji", 68), bg=BG, fg=ACCENT_H).pack()
        tk.Label(box, text="BioShield", font=(UI, 38, "bold"), bg=BG, fg=FG).pack(pady=(4, 0))
        tk.Label(box, text="CryptoBox · Brique 1 + TP2 Vigenère", font=(UI, 14), bg=BG, fg=MUTED).pack(pady=(4, 20))

        chips = tk.Frame(box, bg=BG)
        chips.pack(pady=(0, 28))
        for t in ("César", "Substitution", "Transposition", "Vigenère", "Casseur L", "Bonus L inconnue"):
            tk.Label(chips, text=t, font=(UI, 10, "bold"), bg=BADGE_BG, fg=FG,
                     padx=13, pady=6).pack(side="left", padx=4)

        Btn(box, "Ouvrir l'application  →", self._go_main, bg=BG, padx=36, height=46).pack()
        tk.Label(box, text="Application bureau autonome — aucune dépendance externe.",
                 font=(UI, 10), bg=BG, fg=MUTED).pack(pady=(24, 0))
        return f

    def _go_main(self):
        self.welcome.pack_forget()
        self.main.pack(fill="both", expand=True)

    def _build_main(self):
        root = tk.Frame(self, bg=BG)

        sidebar = tk.Frame(root, bg=SIDEBAR_BG, width=230, highlightbackground=BORDER, highlightthickness=1)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=SIDEBAR_BG)
        brand.pack(fill="x", padx=18, pady=(22, 16))
        tk.Label(brand, text="🛡 BioShield", font=(UI, 16, "bold"), bg=SIDEBAR_BG, fg=FG).pack(anchor="w")
        tk.Label(brand, text="CryptoBox · Desktop", font=(UI, 9), bg=SIDEBAR_BG, fg=MUTED).pack(anchor="w", pady=(2, 0))

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=14, pady=(0, 12))
        tk.Label(sidebar, text="MODULES", font=(UI, 8, "bold"), bg=SIDEBAR_BG, fg=MUTED).pack(anchor="w", padx=18, pady=(0, 6))

        right = tk.Frame(root, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        top = tk.Frame(right, bg=SURFACE, height=54, highlightbackground=BORDER, highlightthickness=1)
        top.pack(fill="x")
        top.pack_propagate(False)
        self.header_title = tk.Label(top, text="", font=(UI, 13, "bold"), bg=SURFACE, fg=FG)
        self.header_title.pack(side="left", padx=22)
        tk.Label(top, text="Sans bibliothèque crypto · Python Tkinter", font=(UI, 9), bg=SURFACE, fg=MUTED).pack(side="right", padx=22)

        body = tk.Frame(right, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        modules = [
            ("1 · César", "Chiffrement César & Force Brute", CaesarTab),
            ("2 · Substitution", "Substitution Monoalphabétique", SubstitutionTab),
            ("3 · Transposition", "Transposition par Colonnes", TranspositionTab),
            ("4 · Vigenère (TP2)", "Vigenère, Casseur L connue & L inconnue", VigenereTab),
        ]

        self.pages, self.nav_items = {}, {}
        for short_name, full_title, cls in modules:
            sf = ScrollFrame(body)
            cls(sf.inner).pack(fill="x")
            self.pages[short_name] = (sf, full_title)

            item = tk.Frame(sidebar, bg=SIDEBAR_BG, cursor="hand2")
            item.pack(fill="x", padx=10, pady=3)
            indicator = tk.Frame(item, bg=SIDEBAR_BG, width=4, height=34)
            indicator.pack(side="left")
            lbl = tk.Label(item, text=short_name, font=(UI, 10, "bold"), bg=SIDEBAR_BG, fg=MUTED,
                           anchor="w", padx=10, pady=8, cursor="hand2")
            lbl.pack(side="left", fill="x", expand=True)

            for w in (item, indicator, lbl):
                w.bind("<Button-1>", lambda e, n=short_name: self.show_tab(n))
            self.nav_items[short_name] = (item, indicator, lbl)

        self.show_tab("1 · César")
        return root

    def show_tab(self, name):
        for n, (page, _) in self.pages.items():
            page.pack_forget()
            item, indicator, lbl = self.nav_items[n]
            item.config(bg=SIDEBAR_BG)
            indicator.config(bg=SIDEBAR_BG)
            lbl.config(bg=SIDEBAR_BG, fg=MUTED)

        page, full_title = self.pages[name]
        page.pack(fill="both", expand=True)
        self.header_title.config(text=full_title)

        item, indicator, lbl = self.nav_items[name]
        item.config(bg=GHOST)
        indicator.config(bg=ACCENT_H)
        lbl.config(bg=GHOST, fg=FG)


if __name__ == "__main__":
    BioShieldApp().mainloop()