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

## 👨‍💻 Auteurs & Contexte Académique

* **Développé par :** [Souhil Gherbi](https://github.com/souhilgh) et **Adel Chahboune**

* **Formation :** Master 2 Bioinformatique — **USTHB**

* **Module :** BSD — *Bioinformatics & Data Security*