# 🛡️ BioShield — CryptoBox Desktop

### *Suite complète de cryptographie classique et de cryptanalyse fréquentielle en Python pur*

[Aperçu visuel](#-aperçu-de-linterface) •
[Architecture & Algorithmes](#-fonctionnalités--fondements-mathématiques) •
[Installation](#-installation-et-lancement) •
[Guide d'utilisation](#-guide-dutilisation-rapide) •
[Structure](#-structure-du-projet)

## 📋 Présentation du Projet

**BioShield (CryptoBox)** est une application de bureau autonome développée dans le cadre du module **BSD (Bioinformatics & Data Security)** en Master 2 Bioinformatique à l'USTHB.

Conçue **sans aucune bibliothèque de cryptographie externe** (ni `cryptography`, ni `pycryptodome`), cette application implémente de A à Z les fondements mathématiques de la **cryptographie symétrique classique** (Brique 1) ainsi que des **attaques par analyse fréquentielle automatisée** (TP2 — Vigenère). Elle repose sur une interface graphique moderne à thème sombre construite avec `Tkinter`.

### 🎯 Objectifs techniques & pédagogiques

* **Maîtrise algorithmique :** Implémentation rigoureuse de l'arithmétique modulaire ($\mathbb{Z}/26\mathbb{Z}$), des permutations bijectives et des matrices de transposition.

* **Cryptanalyse automatisée :** Conception d'heuristiques statistiques (test du $\chi^2$, score de bigrammes français, dictionnaire lexical et attaque par fréquence de la lettre `E`) pour casser des messages chiffrés sans connaître la clé.

* **Ergonomie logicielle (UX/UI) :** Conception d'une application bureau réactive avec barre de navigation latérale, défilement fluide, validation des entrées et copie instantanée des résultats.

## 📸 Aperçu de l'interface

> 💡 *Pour afficher vos captures d'écran sur GitHub, créez un dossier `assets/` à la racine du dépôt et enregistrez-y vos images aux noms indiqués ci-dessous.*

| 🏠 Écran d'accueil & Navigation | 🔐 Module 1 — César & Force Brute |
| :---: | :---: |
| ![Écran d'accueil](assets/01_accueil.png) | ![Module César](assets/02_cesar.png) |
| *Page d'introduction avec accès direct aux 4 modules* | *Attaque exhaustive des 25 clés et classement linguistique* |

| 🔑 Module 2 — Substitution Monoalphabétique | 🔀 Module 3 — Transposition par Colonnes |
| :---: | :---: |
| ![Module Substitution](assets/03_substitution.png) | ![Module Transposition](assets/04_transposition.png) |
| *Génération aléatoire d'alphabet de 26 lettres et validation bijective* | *Visualisation dynamique de la grille et de l'ordre des colonnes* |

| 🧠 Module 4 — Casseur de Vigenère (TP2) |
| :---: |
| ![Module Vigenère](assets/05_vigenere.png) |
| *Analyse fréquentielle par colonne et balayage automatique $L \in [2, 10]$* |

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

* Applique l'hypothèse fréquentielle de la langue française (la lettre la plus fréquente dans un texte suffisamment long correspond au **`E`**, soit l'indice `4`) :

  $$
  k_j = (\text{Indice}(C_{\max, j}) - \text{Indice}(\text{'E'})) \bmod 26
  $$

* Affiche un **rapport détaillé colonne par colonne** (lettre majoritaire détectée, nombre d'occurrences et caractère de clé déduit).

#### 🔹 Bonus — Détection automatique de la longueur de clé ($L$ inconnue)

* Teste automatiquement toutes les longueurs de clé $L \in \{2, 3, \dots, 10\}$.

* Calcule pour chaque hypothèse le **ratio de bigrammes français courants** (`ES`, `LE`, `DE`, `EN`, `RE`, `NT`, `ON`, etc.).

* Sélectionne automatiquement la **plus petite longueur** $L$ dépassant le seuil de lisibilité ($0.45$), évitant ainsi le piège des multiples de clé ($2L, 3L\dots$).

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
   python projet_2.py
   ```

   *(Sur macOS ou Linux, utilisez `python3 projet_2.py` — ou `projet.py` selon le nom de votre fichier principal).*

## 🧪 Guide d'utilisation rapide (Exemples de test)

| Module | Entrée de test | Clé / Paramètre | Résultat attendu |
| :--- | :--- | :--- | :--- |
| **César (Chiffrement)** | `RENDEZ VOUS A MINUIT` | `k = 3` | `UHQGHCHYRXVDPLQXLW` *(sans espaces)* |
| **César (Force brute)** | `UHQGHCHYRXVDPLQXLW` | *Force brute* | Détecte automatiquement **`k = 3`** (`RENDEZVOUSAMINUIT`) |
| **Substitution** | `BONJOUR` | *Bouton Générer (26 lettres)* | Alphabet permuté unique + message chiffré réversible |
| **Vigenère (Partie A)** | `ATTAQUE A L'AUBE` | `CLE` | `CEVCEWG E N'EWNIG` |
| **Vigenère (Casseur)** | *Paragraphe français chiffré (> 150 lettres)* | `Essayer L = 2 à 10` | Retrouve automatiquement la longueur $L$, la clé et le texte clair |

## 📂 Structure du projet

```text
bio-data-security/
│
├── projet_2.py              # Application complète (Moteur cryptographique + Interface Desktop Tkinter)
├── assets/                  # Captures d'écran illustrant les différents modules
│   ├── 01_accueil.png       # Vue d'accueil
│   ├── 02_cesar.png         # Module César & Force brute
│   ├── 03_substitution.png  # Module Substitution monoalphabétique
│   ├── 04_transposition.png # Module Transposition & Grille
│   └── 05_vigenere.png      # Module Vigenère & Casseur TP2
└── README.md                # Documentation complète du projet
```

## 👨‍💻 Auteur & Contexte Académique

* **Développé par :** [Souhil Gherbi](https://github.com/souhilgh)

* **Formation :** Master 2 Bioinformatique — Faculté des Sciences Biologiques (FSB), **USTHB**

* **Module :** BSD — *Bioinformatics & Data Security*