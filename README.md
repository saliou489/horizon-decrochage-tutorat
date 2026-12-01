# horizon-decrochage-tutorat

Projet individuel — Institut Supérieur Horizon, filière Expert IA & LLM.
**Anticiper le décrochage et mesurer l'effet du tutorat** : nettoyage de données, analyse de survie, inférence causale, assistant LLM.

- Auteur : Saliou (GitHub : saliou489)
- Période : du 16 au 29 novembre 2026 (rendu reporté au dimanche 29/11 à 18 h)
- À lire en premier : la [note de synthèse](docs/note_de_synthese.pdf) (2 pages) et le [rapport technique](docs/rapport_technique.pdf) (19 pages).
- Cahier des charges : `docs/cahier_des_charges.pdf`

## Livrables

| Livrable | Où le trouver |
|---|---|
| L1 — Dépôt GitHub | ce dépôt |
| L2 — Journal de nettoyage | [`docs/journal_nettoyage.md`](docs/journal_nettoyage.md) |
| L3 — Rapport technique | [`docs/rapport_technique.pdf`](docs/rapport_technique.pdf) |
| L4 — Note de synthèse | [`docs/note_de_synthese.pdf`](docs/note_de_synthese.pdf) |
| L5 — Tableau de bord | [`app/app.py`](app/app.py) (voir « Tableau de bord ») ; [vidéo de démonstration](docs/video_demo_tableau_de_bord.mp4) |
| L6 — Dossier de gestion de projet | [`docs/gestion_projet/`](docs/gestion_projet/) ; [dossier](docs/gestion_projet/dossier_gestion_projet.pdf) ; [export du Kanban](docs/gestion_projet/kanban_export.csv) |
| L7 — Support de soutenance | [`docs/support_soutenance.pdf`](docs/support_soutenance.pdf) ; [version PowerPoint](docs/support_soutenance.pptx) |

## Résultats en bref

- En 30 semaines, 28,8 % des étudiants décrochent, surtout aux semaines 4 à 7 et 15-16.
- Les facteurs les plus associés au décrochage sont l'emploi en parallèle des études (HR 1,77) et une note du bac basse (HR 0,84 par point). Pour prédire la cohorte 2025, le Cox (C-index 0,638) fait mieux que le gradient boosting (0,610).
- Effet du tutorat commencé au plus tard en semaine 8 (photo de la semaine 8, pondération par score de propension) : le risque de décrocher d'ici la semaine 30 passe de 19,9 % à 13,0 %, soit −6,9 points (IC à 95 % : −9,6 à −4,0). Le résultat est stable dans les variantes (de −4,7 à −7,1 points), sous les hypothèses de la section 5 du rapport.
- Un LLM rédige 54 fiches d'alerte à partir de chiffres vérifiés automatiquement ; un tableau de bord Streamlit local les présente en 4 pages.

## Structure

| Dossier | Contenu |
|---|---|
| `data/raw/` | Fichiers bruts fournis (non modifiés) |
| `data/processed/` | Tables nettoyées + `base_survie.csv` |
| `src/` | Code Python (audit, nettoyage, base de survie, survie, ML, causal, LLM, tableau de bord) |
| `notebooks/` | `01_nettoyage` … `06_llm` |
| `tests/` | Tests automatiques (pytest) |
| `app/` | Tableau de bord |
| `docs/` | Journal de nettoyage, registre des décisions, rapport et note de synthèse (PDF), consignes, relectures, figures, gestion de projet |

## Installation et exécution

Prérequis : Python 3.12 ou plus (décision D-05). Toutes les commandes se lancent depuis la racine du dépôt.

1. Créer et activer l'environnement virtuel :
   - Windows : `py -m venv .venv` puis `.venv\Scripts\activate`
   - Linux / macOS : `python3 -m venv .venv` puis `source .venv/bin/activate`
2. Installer les dépendances : `pip install -r requirements.txt`
3. Tout relancer (nettoyage des 5 tables, `base_survie.csv` et `base_periode_personne.csv`, modèles de survie, effet du tutorat, entrées des fiches d'alerte) : `python run_all.py` (environ 4 min sur le PC de développement ; sur un clone neuf, le 28/11 : 5 min 22 s sous Windows et 2 min sous Linux ; aucune clé d'API nécessaire)
4. Lancer les tests : `pytest` (291 tests)
5. Exécuter un notebook de haut en bas et l'enregistrer avec ses sorties :
   `jupyter nbconvert --to notebook --execute --inplace notebooks/01_nettoyage.ipynb`
6. Ouvrir le tableau de bord : `streamlit run app/app.py` (voir « Tableau de bord »)

## Données

Les fichiers de `data/raw/` sont un jeu **synthétique** fourni par l'enseignant : aucun étudiant réel. Les messages bruts (`data/raw/messages.csv`) contiennent des noms, e-mails et numéros de téléphone **inventés** (tous les numéros sont de la forme « 7X 000 XX XX »), laissés pour l'exercice de pseudonymisation. Ils sont conservés tels quels, car les fichiers bruts ne doivent pas être modifiés (`data/raw_sha256.txt`). Toutes les tables produites (`data/processed/`) sont pseudonymisées (`[NOM]`, `[TEL]`, `[EMAIL]`, décision D-28) et aucun texte de message n'est envoyé à un service externe.

## Fiches d'alerte (LLM)

**À quoi servent-elles ?** À la semaine 8, le modèle de Cox estime pour chaque étudiant de la cohorte 2025 encore inscrit le risque de décrocher d'ici la semaine 30. Pour les étudiants dont ce risque atteint 40 % (54 étudiants), un LLM (Gemini, API de Google, modèle `gemini-3.5-flash-lite`) **rédige** une fiche courte pour préparer un entretien : situation, points d'attention, 2 ou 3 actions prises dans une liste fermée. Le LLM ne décide de rien : chaque fiche porte un avertissement fixe et reste à vérifier par le conseiller (décisions D-65, D-66, D-67).

**Ce qui est envoyé à Gemini** : une liste fermée de champs : semaine, horizon, risque arrondi et risque moyen de la promotion, au plus 3 facteurs (libellé, valeur arrondie, référence de la promotion, multiplicateur), activité moyenne des semaines 7 et 8 et celle de la promotion, statut de tutorat.
**Ce qui n'est jamais envoyé** : identifiant, nom, contact, texte de message, genre, région. Chaque entrée est contrôlée avant l'envoi (clés autorisées, type et format de chaque valeur, listes fermées, motifs d'identifiant, d'e-mail et de téléphone) ; si le contrôle échoue, rien n'est envoyé. Chaque fiche reçue est contrôlée à son tour (chaque nombre écrit en chiffres doit figurer dans l'entrée, mots interdits, actions de la liste) et redemandée si besoin (3 essais au plus, sinon statut « à revoir »). Ces contrôles ne voient pas tout (nombre calculé qui coïncide avec un nombre de l'entrée, nombre attribué au mauvais champ, ton) : c'est le rôle de la relecture humaine de LL-02.
**Des données pseudonymisées, pas anonymes** (D-67) : aucune donnée directement identifiante n'est envoyée, mais la combinaison des valeurs envoyées est propre à chaque étudiant de la promotion ; les entrées restent donc des données personnelles pseudonymisées. Le jeu étant synthétique, aucun étudiant réel n'est concerné ; un déploiement réel demanderait un LLM local ou une offre sans réutilisation des données, avec un contrat de sous-traitance et l'information des étudiants.

**Obtenir une clé** : se connecter à Google AI Studio, page « API keys », créer une clé ; copier `.env.example` en `.env` à la racine du dépôt (PowerShell : `Copy-Item .env.example .env` ; Linux / macOS : `cp .env.example .env`) et coller la clé après `GEMINI_API_KEY=`. `.env` et toutes ses variantes (`.env.txt`, `.env.local`…) sont ignorés par git, sauf `.env.example` : la clé n'est jamais commitée ni affichée. Vérification : après avoir collé la clé, `git status` ne doit lister aucun fichier `.env`.

**Commandes** (depuis la racine du dépôt) :
- `python -m src.llm --tester` : un seul appel neutre, sans aucune donnée d'étudiant, pour vérifier la clé et le modèle ;
- `python -m src.llm --generer` : génère les fiches manquantes de la version courante du prompt (`VERSION_PROMPT` de `src/config.py` ; cache réutilisé et revérifié ; `--revoir` pour régénérer seulement les fiches « à revoir » ; `--forcer` pour tout régénérer ; `--limite N` pour au plus N fiches nouvelles, par exemple un essai sur 5 fiches ; `--ids-grille` pour seulement les 20 fiches de la grille d'évaluation ; `--modele` pour changer de modèle ; un refus de l'API est affiché avec son code et sa cause, et l'appel est réessayé après 30 s, 60 s, 120 s, 300 s puis 600 s) ;
- `python -m src.llm --verifier` : repasse les contrôles actuels sur les fiches de chaque version présente du prompt, sans appel ; une fiche qui ne les passe plus devient « à revoir » ;
- `python -m src.llm --grille` : écrit la grille d'évaluation de 20 fiches tirées au hasard (`docs/evaluation_fiches_llm_<version>.csv`, une grille par version du prompt).

**Évaluation (LL-02, D-69)** : les fiches de la version 1 du prompt (`src/prompts/fiche_v1.md`) sont gardées ; celles de la version 2 (`fiche_v2.md`), écrites à partir des mêmes entrées avec les mêmes contrôles, sont celles qu'affiche le tableau de bord. Les mêmes 20 fiches sont notées par Saliou dans une grille par version, et le notebook 06 compare les deux versions (indicateurs automatiques et notes humaines).

**Quotas** : le niveau gratuit limite le nombre de requêtes par minute et par jour (page « Rate limit » d'AI Studio) ; le code attend 20 s entre deux appels et, si le quota est atteint, s'arrête avec un simple message (sans trace Python, code de sortie 1), sans perdre les fiches déjà faites : le cache est écrit après chaque fiche, de façon atomique.

**Reproductibilité** : les fiches générées sont enregistrées dans le dépôt (`data/processed/resultats/llm_fiches_semaine8_<version>.json`, un fichier par version du prompt, avec le modèle, la version du prompt et la date). Ni l'enseignant ni `run_all.py` n'ont donc besoin d'une clé : `run_all.py` reconstruit seulement les entrées, sans appeler l'API.

**Cadre** : loi sénégalaise n° 2008-12 du 25 janvier 2008 sur la protection des données à caractère personnel ; RGPD pour comparaison (finalité, minimisation, sécurité). Au niveau gratuit, Google peut utiliser les requêtes pour améliorer ses produits : c'est acceptable ici seulement parce que le jeu est synthétique.

## Tableau de bord

Commande (depuis la racine du dépôt, après `python run_all.py`) : `streamlit run app/app.py`, puis ouvrir l'adresse affichée (par défaut http://localhost:8501). Aucune clé d'API n'est nécessaire : le tableau de bord relit les fichiers de `data/processed/` et le cache des fiches, sans recalculer de modèle ni appeler le LLM (décision D-68). Données synthétiques ; identifiants pseudonymisés.

Dans la barre latérale : la semaine L (1 à 29, 8 par défaut) et le seuil de risque (5 à 80 %, 40 % par défaut), communs aux 4 pages :
1. **Étudiants à risque** : étudiants de la cohorte 2025 encore suivis après la semaine L, classés par risque de décrocher d'ici la semaine 30 (Cox), avec le risque de la semaine suivante (gradient boosting), les facteurs associés, le tutorat et le statut de la fiche LLM ;
2. **Fiche étudiant** : risques, profil de rentrée (ni genre ni région), facteurs, activité des deux dernières semaines, courbe de survie individuelle et fiche LLM (semaine 8), avec son avertissement ;
3. **Effet du tutorat** : estimation de CA-04 (risques, différence, rapport, RMST, HR, E-value), courbes pondérées, variantes de CA-05 et hypothèses ;
4. **À propos** : données, validation des modèles 2024 → 2025, fiches LLM, limites.

Captures : `docs/figures/db_page1_risque.png` à `db_page4_apropos.png`.

## Évolutions après le rendu (branche `v2-tableau-de-bord`)

La version rendue et notée est l'étiquette Git [`rendu-final`](https://github.com/saliou489/horizon-decrochage-tutorat/tree/rendu-final) (état du dépôt au 29/11/2026 à 17 h 24). La branche `v2-tableau-de-bord` fait évoluer le tableau de bord, sans nouveau modèle ni nouveau calcul statistique : il relit toujours les résultats de `run_all.py` (décision D-70). Ce premier lot (DB-02) ajoute :
1. un **filtre par filière** dans la barre latérale : un filtre d'affichage, qui ne change aucun risque, appliqué à la vue d'ensemble, à la liste des étudiants à risque et au menu de la fiche étudiant, mais pas à l'effet du tutorat (estimé sur toute la promotion) ;
2. une page **Vue d'ensemble**, ouverte par défaut : chiffres clés, part des étudiants signalés par filière, les 10 étudiants les plus à risque et un rappel de l'effet du tutorat ;
3. un **export CSV** de la liste affichée des étudiants à risque (séparateur « ; », virgule décimale, UTF-8 avec BOM pour Excel en français ; ni genre ni région) ;
4. la **courbe moyenne de la filière** de l'étudiant dans sa fiche, à côté de celle de la promotion ;
5. une **recherche par identifiant** dans la fiche étudiant, avec un message clair si l'étudiant est de la cohorte 2024, n'est plus suivi ou est inconnu.

Le tableau de bord compte désormais **5 pages** : Vue d'ensemble, Étudiants à risque, Fiche étudiant, Effet du tutorat, À propos.

Le deuxième lot (DB-03, décisions D-71 et D-72) ajoute :
1. un **nouveau design**, repris du support de soutenance : bleu nuit, fond crème, bleu pour les éléments principaux et orange pour les alertes (paire lisible par les daltoniens, toujours doublée d'un style de trait ou d'une étiquette), polices Space Grotesk et Inter, thème dans `.streamlit/config.toml`, menu avec icônes, cartes de chiffres clés, barre de risque et étiquette de tutorat dans le tableau des plus à risque, badge « Données synthétiques » ;
2. des **vagues de risque au fil de l'année** sur la vue d'ensemble : pour chaque semaine, le risque moyen de décrocher la semaine suivante des étudiants encore suivis, avec les semaines critiques surlignées (pic de 2,75 % en semaine 16). Le nombre de signalés n'est pas tracé : il baisse mécaniquement au fil de l'année ;
3. une page **Effet du tutorat en deux niveaux** : en haut, la réponse pour tous (−6,9 points, environ 14 étudiants à tutorer pour éviter un décrochage, courbes pondérées, « Est-ce fiable ? », « Que faire ? ») ; dans un volet « Détails techniques », toutes les mesures, les variantes et les hypothèses.

## Limites connues

- Seules les dépendances directes sont figées dans `requirements.txt` ; leurs dépendances indirectes ne le sont pas (décision D-44 : un verrouillage complet fait sous Windows ne s'installerait pas sous Linux).
- Testé sur un clone neuf sous Linux (Python 3.13, le 28/11) et sous Windows (Python 3.14.3, le 28/11).
- Limites des résultats (données synthétiques, hypothèses causales, prédiction modeste) : section 7 du rapport technique.
- L'équité du score entre groupes (tâche SV-05, priorité Could) n'a pas été mesurée : la tâche a été abandonnée au gel du 25/11.

## Déclaration d'usage d'assistants IA

Conformément au cahier des charges (§6.2), l'usage d'assistants IA est déclaré :

| Outil | Usage |
|---|---|
| Claude Code (Anthropic) | Écriture du code, des tests et de la documentation technique, à partir de consignes écrites et versionnées dans `docs/consignes/`. Cadre de travail : `CLAUDE.md`. |
| Claude, en conversation (Anthropic) | Rédaction et test des consignes, vérification des résultats, explication du code et des méthodes à l'étudiant, brouillons des documents (rapport technique, note de synthèse, journal de bord, registre des risques, temps par tâche, support de soutenance, dossier de gestion de projet), relus, corrigés et validés par l'étudiant. |
| Claude Code, session de relecture (Anthropic) | Relecture indépendante des consignes, du code, des tests et de la sécurité ; rapports dans `docs/revues/`. |
| Gemini, API de Google (**composant du produit**) | Rédaction des fiches d'alerte destinées aux conseillers, à partir d'une liste fermée de champs sans donnée directement identifiante (entrées pseudonymisées, D-67 ; `src/llm.py`, `src/prompts/`) ; chaque fiche est contrôlée automatiquement et reste à vérifier par le conseiller. |

Les règles de nettoyage et les choix de méthode sont décidés par l'étudiant et tracés dans `docs/decisions.md`.
Tout le code est relu par l'étudiant et doit pouvoir être expliqué en soutenance.
