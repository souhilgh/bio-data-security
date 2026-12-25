# 🛡️ BioShield — CryptoBox Desktop

### *Suite complète de cryptographie classique, asymétrique (RSA), hachage (SHA-256) et cryptanalyse en Python pur*

[Aperçu visuel](#-aperçu-de-linterface) •
[Architecture & Algorithmes](#-fonctionnalités--fondements-mathématiques) •
[Installation](#-installation-et-lancement) •
[Guide d'utilisation](#-guide-dutilisation-rapide) •
[Structure](#-structure-du-projet)

## 📋 Présentation du Projet

**BioShield (CryptoBox)** est une application de bureau autonome développée dans le cadre du module **BSD (Bioinformatics & Data Security)** en Master 2 Bioinformatique à l'USTHB.

Conçue **sans aucune bibliothèque de cryptographie externe** (ni `cryptography`, ni `pycryptodome`), cette application implémente de A à Z les fondements mathématiques de la **cryptographie symétrique classique** (Brique 1), de la **cryptanalyse fréquentielle automatisée** (TP2 — Vigenère), ainsi que de la **cryptographie asymétrique et des fonctions de hachage** (TP3 — RSA jouet & SHA-256). Elle repose sur une interface graphique moderne à thème sombre construite avec `Tkinter`.

### 🎯 Objectifs techniques & pédagogiques

* **Maîtrise algorithmique :** Implémentation rigoureuse de l'arithmétique modulaire ($\mathbb{Z}/26\mathbb{Z}$ et $\mathbb{Z}/n\mathbb{Z}$), de l'exponentiation modulaire sans `pow()`, des permutations bijectives et des matrices de transposition.

* **Cryptanalyse & Attaques :** Conception d'heuristiques statistiques (test du $\chi^2$, score de bigrammes français, dictionnaire lexical), factorisation d'entiers semi-premiers ($n = p \times q$) et attaque par recherche exhaustive (*brute-force*) sur SHA-256.

* **Intégrité des données :** Calcul et vérification d'empreintes numériques SHA-256 sur chaînes de caractères et fichiers binaires.

* **Ergonomie logicielle (UX/UI) :** Conception d'une application bureau réactive avec barre de navigation latérale, défilement fluide, validation des entrées et copie instantanée des résultats.

## 📸 Aperçu de l'interface

| 🏠 Écran d'accueil & Navigation | 🔐 Module 1 — César & Force Brute | 
| :---: | :---: | 
| ![Écran d'accueil](assets/01_accueil.png) | ![Module César](assets/02_cesar.png) | 
| *Page d'introduction avec accès direct aux 5 modules* | *Attaque exhaustive des 25 clés et classement linguistique* | 

| 🔑 Module 2 — Substitution Monoalphabétique | 🔀 Module 3 — Transposition par Colonnes | 
| :---: | :---: | 
| ![Module Substitution](assets/03_substitution.png) | ![Module Transposition](assets/04_transposition.png) | 
| *Génération aléatoire d'alphabet de 26 lettres et validation bijective* | *Visualisation dynamique de la grille et de l'ordre des colonnes* | 

| 🧠 Module 4 — Casseur de Vigenère (TP2) | 🗝️ Module 5 (Partie A) — RSA Jouet & Casseur | 
| :---: | :---: | 
| ![Module Vigenère](assets/05_vigenere.png) | ![Module TP3 RSA](assets/06_tp3_rsa.png) | 
| *Analyse fréquentielle par colonne ($\chi^2$) et balayage $L \in [2, 10]$* | *Génération de clés $(n, \varphi, d)$, chiffrement et factorisation de $n$* | 

| 🧬 Module 5 (Partie B) — Empreintes SHA-256 |
| :---: |
| ![Module TP3 SHA-256](assets/07_tp3_sha256.png) |
| *Hachage de texte/fichiers, vérification d'intégrité et cassage de mot de passe* |

## ⚙️ Fonctionnalités & Fondements Mathématiques

L'application normalise automatiquement les entrées via Unicode (`unicodedata.normalize("NFD")`) afin de supprimer les diacritiques (accents) et convertir les caractères en majuscules `A–Z`.

### 1️⃣ Chiffrement de César & Cryptanalyse par Force Brute

* **Modèle mathématique :** Chaque lettre $M \in \{0, \dots, 25\}$ est décalée d'une clé $k \in [0, 25]$ :

  $$
  E_k(M) = (M + k) \bmod 26 \qquad \text{et} \qquad D_k(C) = (C - k) \bmod 26
  $$

* **Attaque par force brute intelligente :**

  * Génère simultanément les **25 candidats possibles** dans un tableau interactif (`Treeview`).

  * Évalue chaque candidat grâce à une fonction de score linguistique combinant 4 métriques :

    $$
    \text{Score}(T) = 3 \cdot \text{CouvertureLexicale}(T) + 6 \cdot \text{Bigrammes}(T) - 0.25 \cdot \chi^2(T) - 4 \cdot \vert{}V(T) - 0.45\vert{}
    $$

  * Met automatiquement en évidence en vert la **clé la plus probable** ainsi que le Top 3 des meilleurs candidats.

### 2️⃣ Substitution Monoalphabétique

* **Modèle mathématique :** Application d'une permutation bijective $\sigma : \Sigma \to \Sigma$ sur l'alphabet $\Sigma = \{A, B, \dots, Z\}$ ($26! \approx 4 \times 10^{26}$ clés possibles).

* **Fonctionnalités :**

  * Générateur aléatoire de clé valide (`26` lettres uniques) avec bouton de copie rapide.

  * Contrôle strict de bijectivité avant tout déchiffrement (rejet des doublons ou clés incomplètes).

### 3️⃣ Transposition par Colonnes

* **Principe algorithmique :**

  1. Le message nettoyé est écrit ligne par ligne dans une matrice de largeur $n = \vert{}\text{mot-clé}\vert{}$.

  2. Les cases vides de la dernière ligne sont complétées par le caractère de bourrage `X` (*padding*).

  3. Les colonnes sont lues selon l'ordre lexicographique des lettres du mot-clé (en conservant l'ordre d'apparition en cas de lettres identiques).

* **Aide visuelle intégrée :** L'interface affiche directement la **grille de transposition** générée avec la numérotation exacte de l'ordre de lecture des colonnes.

### 4️⃣ Chiffrement de Vigenère & Casseur Automatique (TP2)

#### 🔹 Partie A — Chiffrement & Déchiffrement Polyalphabétique

* Utilise un mot-clé $K = (k_0, k_1, \dots, k_{L-1})$ appliqué cycliquement sur les lettres du message :

  $$
  C_i = (M_i + k_{i \bmod L}) \bmod 26
  $$

* **Préservation du format :** Les espaces, chiffres et signes de ponctuation sont conservés intacts dans le texte de sortie ; l'index de la clé n'avance que lorsque le caractère traité appartient à `A–Z`.

#### 🔹 Partie B — Casseur de Vigenère ($L$ connue)

* Découpe le cryptogramme en $L$ sous-séquences (colonnes) correspondant chacune à un chiffrement de César indépendant.

* Teste les 26 décalages possibles sur chaque colonne et retient celui qui minimise la distance du $\chi^2$ par rapport aux fréquences théoriques de la langue française.

* Affiche un **rapport détaillé colonne par colonne** (lettre majoritaire détectée, nombre d'occurrences et caractère de clé déduit).

#### 🔹 Bonus — Détection automatique de la longueur de clé ($L$ inconnue)

* Teste automatiquement toutes les longueurs de clé $L \in \{2, 3, \dots, 10\}$.

* Calcule pour chaque hypothèse le **ratio de bigrammes français courants** (`ES`, `LE`, `DE`, `EN`, `RE`, `NT`, `ON`, etc.).

* Sélectionne automatiquement la **plus petite longueur** $L$ dépassant le seuil de lisibilité ($0.45$), évitant ainsi le piège des multiples de clé ($2L, 3L\dots$).

### 5️⃣ Cryptographie Asymétrique (RSA Jouet) & Empreintes SHA-256 (TP3)

#### 🔹 Partie A — RSA Jouet & Cryptanalyse par Factorisation

* **Génération des clés :** À partir de deux nombres premiers $p$ et $q$ et d'un exposant public $e$ premier avec $\varphi(n) = (p - 1)(q - 1)$, calcule le module $n = p \times q$ et l'exposant privé $d$ tel que :

  $$
  (e \times d) \bmod \varphi(n) = 1
  $$

* **Exponentiation modulaire maison (`puissance_mod`) :** Calcule $c = m^e \bmod n$ et $m = c^d \bmod n$ par multiplications modulaires successives sans utiliser la fonction native `pow()`.

* **Chiffrement / Déchiffrement de nombres et de mots :** Encode chaque lettre individuellement ($A = 0, \dots, Z = 25$) pour tout module $n > 25$, et permet le déchiffrement direct à partir d'une clé privée $(n, d)$.

* **Casseur de clé publique $(n, e)$ :** Factorise le module $n$ par recherche de diviseurs premiers ($k = 2, 3, \dots, \sqrt{n}$) afin de reconstruire $\varphi(n)$, retrouver la clé privée $d$ et déchiffrer automatiquement le message intercepté.

#### 🔹 Partie B — Empreintes Numériques SHA-256 & Vérification d'Intégrité

* **Hachage de texte et de fichiers :** Calcule l'empreinte hexadécimale de 256 bits (`64` caractères) via `hashlib.sha256` sur n'importe quel texte UTF-8 ou fichier local (lecture par blocs de `64 Ko`).

* **Comparateur d'intégrité :** Compare deux fichiers bit à bit via leurs empreintes SHA-256 pour détecter instantanément toute altération ou corruption.

* **Bonus — Cassage d'empreinte par force brute :** Retrouve un mot de passe majuscule de 4 lettres (`AAAA` à `ZZZZ`, soit $26^4 = 456\,976$ combinaisons) à partir de son empreinte SHA-256 cible.

## 🚀 Installation et Lancement

### Prérequis

* **Python 3.8 ou supérieur** installé sur votre système.

* **Aucune installation `pip` nécessaire** : le projet utilise exclusivement les modules natifs de Python.

> **Note pour Linux (Ubuntu / Debian) :** Si `tkinter` n'est pas inclus dans votre installation Python par défaut, installez-le via :
>
> ```bash
> sudo apt update && sudo apt install python3-tk
> ```

### Exécution en 2 étapes

1. **Cloner le dépôt GitHub :**

   ```bash
   git clone https://github.com/souhilgh/bio-data-security.git
   cd bio-data-security
   ```

2. **Lancer l'application :**

   ```bash
   python projet_3.py
   ```

   *(Sur macOS ou Linux, utilisez `python3 projet_3.py` — ou le nom de votre fichier principal).*

## 🧪 Guide d'utilisation rapide (Exemples de test)

| Module | Entrée de test | Clé / Paramètre | Résultat attendu | 
| :--- | :--- | :--- | :--- | 
| **César (Chiffrement)** | `RENDEZ VOUS A MINUIT` | `k = 3` | `UHQGHCHYRXVDPLQXLW` *(sans espaces)* | 
| **César (Force brute)** | `UHQGHCHYRXVDPLQXLW` | *Force brute* | Détecte automatiquement **`k = 3`** (`RENDEZVOUSAMINUIT`) | 
| **Substitution** | `BONJOUR` | *Bouton Générer (26 lettres)* | Alphabet permuté unique + message chiffré réversible | 
| **Vigenère (Partie A)** | `ATTAQUE A L'AUBE` | `CLE` | `CEVCEWG E N'EWNIG` | 
| **Vigenère (Casseur)** | *Paragraphe français chiffré (> 150 lettres)* | `Essayer L = 2 à 10` | Retrouve automatiquement la longueur $L$, la clé et le texte clair | 
| **RSA Jouet (Clés)** | `p = 61`, `q = 53`, `e = 17` | *Fabriquer les clés* | Génère **`n = 3233`**, **`φ = 3120`**, **`d = 2753`** | 
| **RSA (Casseur)** | `n = 23711`, `e = 11` | *Factoriser n & déchiffrer* | Factorise $n = 137 \times 173$, déduit $d$ et déchiffre le mot | 
| **SHA-256 (Texte)** | `BSD` | *Calculer SHA-256* | Empreinte hexadécimale de 64 caractères | 

## 📂 Structure du projet

```text
bio-data-security/
│
├── projet_3.py                # Application complète (Moteur cryptographique + Interface Desktop Tkinter)
├── assets/                    # Captures d'écran illustrant les différents modules
│   ├── 01_accueil.png         # Vue d'accueil
│   ├── 02_cesar.png           # Module César & Force brute
│   ├── 03_substitution.png    # Module Substitution monoalphabétique
│   ├── 04_transposition.png   # Module Transposition & Grille
│   ├── 05_vigenere.png        # Module Vigenère & Casseur TP2
│   ├── 06_tp3_rsa.png         # Module TP3 (Partie A : RSA jouet & Factorisation)
│   └── 07_tp3_sha256.png      # Module TP3 (Partie B : Empreintes SHA-256 & Comparateur)
└── README.md                  # Documentation complète du projet
```

## 🕵️ TP4 — « L'interro a fuité » : Biométrie & Enquête (Team 36)

> **🔎 Verdict de l'enquête :** la trace relevée sur la clé USB appartient à la **Team 47**, détentrice de la clé de Vigenère **`HETRE`**. Une fois le message déchiffré avec cette clé, le code est **`PISTACHE`**.

### 📋 Contexte du TP

Séance 4 du module BSD (*Biométrie : quand la clé, c'est vous*). Le sujet de l'examen a fuité : la police scientifique a retrouvé une clé USB portant une **trace de doigt** (un morceau d'empreinte, tourné, flou, avec des trous). Notre énoncé contient un message chiffré en **Vigenère** dont la clé est celle du coupable. Il faut donc :

1. **identifier le propriétaire de la trace** en la comparant à une liste de suspects ;
2. **déchiffrer le message** avec la clé de ce suspect ;
3. **saisir le code** caché dans la phrase déchiffrée.

Le coupable n'est **jamais** dans le carnet de départ : il faut échanger avec les autres teams (Discord) ou attendre le fichier de police, publié 24 h avant la fin de l'enquête et contenant toutes les empreintes de la promo.

### 🧭 Démarche suivie

```mermaid
flowchart LR
    A["Trace + empreintes des suspects"] --> B["Score de ressemblance pour chaque suspect"]
    B --> C{"Meilleur score > 0,60 ?"}
    C -- "Oui" --> D["Clé du coupable = clé de Vigenère"]
    C -- "Non" --> G["Réponse : INCONNU"]
    D --> E["Déchiffrement du message"]
    E --> F["Phrase finale : LE CODE EST ..."]
```

### 🧮 Le score de ressemblance (programme fourni par le sujet)

Le score compare le **centre de la trace** à chaque empreinte (le fond gris de la clé USB fausserait la comparaison) :

1. Les deux images sont chargées en niveaux de gris et **réduites de moitié** (calcul plus rapide).
2. La trace est **tournée** de −60° à +60° par pas de 3° (**41 angles testés**), car elle a été relevée dans une orientation quelconque.
3. Pour chaque angle, on découpe le **centre** de la trace (de $h/4$ à $3h/4$ et de $w/4$ à $3w/4$).
4. On fait glisser ce morceau sur toute l'empreinte (`cv2.matchTemplate`, méthode `TM_CCOEFF_NORMED`), qui calcule une corrélation normalisée :

$$
R(x, y) = \frac{\sum_{x', y'} T'(x', y') \cdot I'(x + x', y + y')}{\sqrt{\sum_{x', y'} T'(x', y')^2 \cdot \sum_{x', y'} I'(x + x', y + y')^2}}
$$

où $T'$ et $I'$ sont le morceau de trace et la zone de l'empreinte, centrés sur leur moyenne.

5. Le **score final** est la valeur maximale de $R$ sur tous les angles et toutes les positions. Il est compris entre $-1$ et $1$ : plus il est proche de $1$, plus les deux images se superposent.

**Règle de décision :** si un score dépasse **0,60**, l'empreinte est celle du coupable ; sinon personne de la promo n'a ce doigt et la réponse est `INCONNU`.

> Dans notre programme `enquete.py`, la fonction `score()` reprend exactement cet algorithme. Elle retourne en plus l'angle, la position et le morceau de trace du meilleur appariement, ce qui sert à produire l'image annotée du bonus.

### 🗂️ Notre carnet de départ (Team 36)

| Team | Clé |
| :---: | :---: |
| Team 5 | `MENTHE` |
| Team 4 | `OLIVIER` |
| **Team 36 (nous)** | `SAPIN` |
| Team 24 | `NOYER` |
| Team 43 | `ACACIA` |

Ces cinq empreintes, auxquelles s'ajoutent celles obtenues auprès des autres teams et dans le **fichier de police**, forment notre **liste de suspects** (dossier `tp4/empreintes/`, un fichier par clé : `HETRE.png`, `MENTHE.png`, etc.).

### 📊 Tableau de tous les scores

**Seuil utilisé : `0,60`**

### 📊 Tableau complet des scores (49 empreintes testées)

**Seuil utilisé : `0.60`** (`0,60`) — Résultats exportés depuis `scores.md` :

| Fichier | Clé | Score | Verdict |
|---|---|---|---|
| HETRE.png | HETRE | 0.78 | AU-DESSUS du seuil |
| TULIPE.png | TULIPE | 0.41 | rejeté |
| CHENE.png | CHENE | 0.40 | rejeté |
| ACACIA.png | ACACIA | 0.38 | rejeté |
| SEQUOIA.png | SEQUOIA | 0.38 | rejeté |
| SAFRAN.png | SAFRAN | 0.36 | rejeté |
| MIMOSA.png | MIMOSA | 0.36 | rejeté |
| PIMENT.png | PIMENT | 0.36 | rejeté |
| CYPRES.png | CYPRES | 0.35 | rejeté |
| ROMARIN.png | ROMARIN | 0.35 | rejeté |
| ERABLE.png | ERABLE | 0.35 | rejeté |
| NOYER.png | NOYER | 0.34 | rejeté |
| TILLEUL.png | TILLEUL | 0.34 | rejeté |
| COTON.png | COTON | 0.34 | rejeté |
| EBENE.png | EBENE | 0.33 | rejeté |
| VANILLE.png | VANILLE | 0.33 | rejeté |
| CORIANDRE.png | CORIANDRE | 0.33 | rejeté |
| POIVRIER.png | POIVRIER | 0.33 | rejeté |
| ORCHIDEE.png | ORCHIDEE | 0.33 | rejeté |
| MELEZE.png | MELEZE | 0.32 | rejeté |
| LAVANDE.png | LAVANDE | 0.32 | rejeté |
| ORANGER.png | ORANGER | 0.32 | rejeté |
| PECHER.png | PECHER | 0.32 | rejeté |
| AMANDE.png | AMANDE | 0.32 | rejeté |
| MUSCADE.png | MUSCADE | 0.32 | rejeté |
| OLIVIER.png | OLIVIER | 0.31 | rejeté |
| ANIS.png | ANIS | 0.31 | rejeté |
| FIGUIER.png | FIGUIER | 0.31 | rejeté |
| CITRON.png | CITRON | 0.31 | rejeté |
| SAPIN.png | SAPIN | 0.31 | rejeté |
| PIVOINE.png | PIVOINE | 0.31 | rejeté |
| MENTHE.png | MENTHE | 0.31 | rejeté |
| CUMIN.png | CUMIN | 0.31 | rejeté |
| MYRTILLE.png | MYRTILLE | 0.31 | rejeté |
| BASILIC.png | BASILIC | 0.31 | rejeté |
| BOULEAU.png | BOULEAU | 0.30 | rejeté |
| FUSAIN.png | FUSAIN | 0.30 | rejeté |
| CERISIER.png | CERISIER | 0.30 | rejeté |
| BAMBOU.png | BAMBOU | 0.30 | rejeté |
| LILAS.png | LILAS | 0.30 | rejeté |
| PEUPLIER.png | PEUPLIER | 0.29 | rejeté |
| FRAMBOISE.png | FRAMBOISE | 0.28 | rejeté |
| GINGEMBRE.png | GINGEMBRE | 0.28 | rejeté |
| JASMIN.png | JASMIN | 0.27 | rejeté |
| PLATANE.png | PLATANE | 0.27 | rejeté |
| NOISETTE.png | NOISETTE | 0.27 | rejeté |
| CANNELLE.png | CANNELLE | 0.27 | rejeté |
| GLYCINE.png | GLYCINE | 0.26 | rejeté |
| TAMARIN.png | TAMARIN | 0.24 | rejeté |

* **Seuil appliqué :** `0.60` (`1` empreinte au-dessus du seuil, `48` empreintes rejetées entre `0.24` et `0.41`, moyenne des rejetées : `0.32`).
### 🎯 Le coupable : Team 47

* **Clé identifiée :** `HETRE` (5 lettres, comme tous les noms d'arbres du TP)
* **Score de la meilleure correspondance :** **X.XX** (bien au-dessus du seuil de 0,60)
* **Rotation de la trace retrouvée :** **±XX°** par rapport à l'empreinte de référence
* **Propriétaire :** **Team 47**, dont le nom est visible sous l'empreinte dans le fichier de police

### 🔓 Déchiffrement du message (Vigenère)

La clé `HETRE` est appliquée cycliquement sur les seules lettres `A–Z` du message (les espaces, la ponctuation et les retours à la ligne sont ignorés) :

$$
M_i = (C_i - k_{i \bmod 5}) \bmod 26 \qquad \text{avec } K = (H, E, T, R, E)
$$

Détail sur les sept premières lettres :

| Position $i$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Chiffré $C_i$ | `L` | `R` | `J` | `L` | `I` | `A` | `I` |
| Clé $k_{i \bmod 5}$ | `H` | `E` | `T` | `R` | `E` | `H` | `E` |
| Clair $M_i$ | `E` | `N` | `Q` | `U` | `E` | `T` | `E` |

**Message chiffré :**

```text
LRJLIAI MVVTMGVI : SI VFYWEUCI LXTZX BR
XEWLMZEEUX YRVJINI, IA PX JYQIM VWA IG
JIJYKZXL. PX TSKI XJX WMLKEJLX.
```

**Message déchiffré :**

```text
ENQUETE TERMINEE : LE COUPABLE ETAIT UN
ENSEIGNANT FARCEUR, ET LE SUJET EST EN
SECURITE. LE CODE EST PISTACHE.
```

La phrase déchiffrée est entièrement lisible en français, ce qui confirme que `HETRE` est bien la bonne clé (une mauvaise clé ne produit que du charabia).

> ✅ **Code saisi sur la plateforme (« Enquête ; Le code ») : `PISTACHE`** *(ou `BSD{PISTACHE}`)*

### ⚠️ Les pièges du TP : lesquels avons-nous rencontrés ?

Le sujet prévoyait deux pièges. **Dans notre cas, nous n'en avons rencontré aucun** : une seule empreinte dépasse le seuil de 0,60 (celle de la clé `HETRE`), les autres restent en dessous, et le message déchiffré avec la clé du coupable est parfaitement lisible. Notre trace ne correspond donc ni à un *faux jumeau* ni à un *faux doigt*. Notre programme est toutefois conçu pour les traiter :

| Piège | Symptôme dans les scores | Comment `enquete.py` réagit |
| :--- | :--- | :--- |
| 👯 **Le faux jumeau** : empreinte très ressemblante à celle du coupable, mais avec un score plus bas | Deux empreintes ont des scores élevés et proches | Le programme retient **le score le plus haut** et affiche un avertissement quand l'écart avec le deuxième est inférieur à 0,25. Le déchiffrement confirme le choix : avec la clé du jumeau, le texte reste illisible. |
| 🫥 **Le faux doigt** : la trace n'appartient à personne de la promo | **Aucun** score ne dépasse 0,60 | Le programme affiche que personne n'a ce doigt et indique la réponse **`INCONNU`**, sans rien déchiffrer. |

**Pourquoi le seuil de 0,60 compte :** c'est le compromis classique de la biométrie. Un seuil trop bas accepte à tort des personnes qui ne sont pas le bon suspect (*fausses acceptations*, comme avec un faux jumeau), tandis qu'un seuil trop haut rejette le vrai coupable à cause du flou ou des trous de la trace (*faux rejets*).

### 🖼️ Bonus : l'empreinte du coupable annotée

![Empreinte du coupable annotée](coupable_annote.png)

L'image est produite automatiquement par `enquete.py` et contient :

* **à gauche :** l'empreinte entière de la Team 47, avec tout ce qui est hors de la zone assombri et la **zone de la trace** entourée en rouge (coins jaunes, croix au centre) ;
* **à droite, en haut :** le centre de la trace, **remis dans le bon sens** (rotation trouvée par le programme) ;
* **à droite, au milieu :** la **zone correspondante** découpée dans l'empreinte du coupable ;
* **à droite, en bas :** la **superposition** des deux (trace en rouge, empreinte en cyan) : plus le résultat est gris, mieux les deux images coïncident ;
* **en haut :** un bandeau avec la clé, le score, l'angle de rotation et les coordonnées de la zone en pixels.

**Où la trace a été prise :** sur la **[zone à compléter en regardant l'image : par exemple « partie centrale haute », « bord gauche », « zone proche du centre du doigt »]** de l'empreinte de la Team 47, avec une rotation d'environ **±XX°**.

### 💻 Utilisation du programme du TP4

> ⚠️ Contrairement à l'application principale (Python pur), `enquete.py` utilise **OpenCV** pour le traitement d'images, comme l'impose le sujet.

```bash
pip install opencv-python numpy
python enquete.py --trace tp4/trace.png --dossier tp4/empreintes --message tp4/message.txt
```

| Paramètre | Rôle |
| :--- | :--- |
| `--trace` | Image de la trace relevée sur la clé USB |
| `--dossier` | Dossier des empreintes des suspects, nommées `CLE.png` ou `NOMTEAM_CLE.png` (la clé est lue dans le nom du fichier) |
| `--message` | Fichier texte contenant le message chiffré |

**Fichiers produits :**

* `scores.md` : tableau de tous les scores et seuil utilisé ;
* `coupable_annote.png` : image détaillée du bonus (créée uniquement si un coupable est trouvé) ;
* dans le terminal : le classement, le coupable, le texte déchiffré et le code à saisir.

### 📂 Structure des fichiers du TP4

```text
bio-data-security/
│
├── enquete.py                 # Programme du TP4 : scores, coupable, déchiffrement Vigenère, image annotée
└── tp4/
    ├── trace.png              # Trace relevée sur la clé USB
    ├── message.txt            # Message chiffré (Vigenère) de l'énoncé
    ├── empreintes/            # Empreintes des suspects (CLE.png)
    ├── scores.md              # Tableau des scores généré par le programme
    └── coupable_annote.png    # Empreinte du coupable annotée (bonus)
```

### 🧠 Ce que ce TP nous a appris

* Une empreinte n'est pas comparée « pixel pour pixel » mais avec un **score de similarité** et un **seuil de décision** : la biométrie est probabiliste, jamais exacte à 100 %.
* La **rotation** et le **recadrage sur le centre** de la trace sont indispensables pour comparer une trace partielle et mal orientée.
* Contrairement à un mot de passe, une empreinte ne peut pas être changée en cas de fuite, d'où l'importance de la protéger.
* La biométrie et la cryptographie se combinent ici : le résultat de la comparaison fournit la **clé** qui permet de lire le message.


## 👨‍💻 Auteurs & Contexte Académique

* **Développé par :** [Souhil Gherbi](https://github.com/souhilgh) et **Adel Chahboune**

* **Formation :** Master 2 Bioinformatique — **USTHB**

* **Module :** BSD 