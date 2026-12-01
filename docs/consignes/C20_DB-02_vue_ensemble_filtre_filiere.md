# Consigne C20 — DB-02 : vue d'ensemble, filtre par filière, export, courbe de filière, recherche

## Emplacement du projet
- Dossier du dépôt : `C:\Users\SERIGNE SALIOU SEYE\Projets\horizon-decrochage-tutorat` (chemin entre guillemets).
- **Nouvelle règle de branche (CLAUDE.md §0, décision D-70)** : la version rendue reste gelée sur `main`. Tu travailles **uniquement** sur la branche `v2-tableau-de-bord` :
  ```
  git fetch origin
  git switch v2-tableau-de-bord
  git pull --rebase origin v2-tableau-de-bord
  ```
  Vérifie `git branch --show-current` avant chaque commit. **Aucun commit ni push sur `main`.**
- Durée visée : 1 h à 1 h 30.

## Étape 0 — Étiquette de la version rendue
La session de pilotage n'a pas pu pousser l'étiquette (refus du serveur). Fais-le depuis le PC de Saliou :
```
git tag -a rendu-final 2fc649f -m "Version rendue et notée du Projet-3 Horizon : état du dépôt au 29/11/2026 à 17 h 24"
git push origin rendu-final
```
- Si l'étiquette existe déjà sur `origin`, ne la recrée pas.
- Contrôle : `git ls-remote --tags origin rendu-final`. La ligne `refs/tags/rendu-final^{}` doit pointer vers le commit `2fc649f…`.
- L'étiquette ne modifie ni `main` ni l'historique : elle marque seulement la version notée.

## Contexte
- Évolutions personnelles du tableau de bord, pour le portfolio de Saliou (D-70). Ce lot ajoute 5 choses : un filtre par filière, une page « Vue d'ensemble », un export CSV, la courbe moyenne de la filière dans la fiche étudiant et une recherche par identifiant.
- **Rien n'est recalculé** : l'application continue de relire les résultats de `run_all.py`. Aucun nouveau modèle, aucun nouveau calcul statistique, aucun appel à l'API.
- **Le design ne change pas dans ce lot.** Garde les couleurs et le style actuels : le nouveau design est le lot 2 (D-71), après une maquette validée par Saliou.
- Chiffres de référence, pour la semaine 8, le seuil de 40 % et toutes les filières (calculés par le pilotage avec `tableau_de_bord.table_a_risque`) :

| | Valeur |
|---|---|
| Étudiants encore suivis après la semaine 8 | 2 177 |
| Étudiants signalés (risque Cox ≥ 40 %) | 54 |
| Risque Cox moyen | 17,8 % |
| Signalés sans tutorat | 37 |
| Le plus à risque | HZ26904, 71,0 % |

| Filière | Suivis | Signalés |
|---|---:|---:|
| Informatique | 616 | 24 |
| Droit | 363 | 11 |
| Génie civil | 302 | 7 |
| Gestion | 568 | 10 |
| Communication | 328 | 2 |

## Règles à respecter
- Les calculs vont dans `src/tableau_de_bord.py` : fonctions courtes, docstring en français, chacune testée. `app/app.py` ne fait que l'affichage.
- Les constantes vont dans `src/config.py` : nom de la page, taille du top, ordre des filières, format du CSV. Aucun nombre magique ailleurs.
- Le genre et la région ne sont **jamais** affichés ni exportés (D-68). Seuls les identifiants pseudonymisés apparaissent.
- Pas de nouvelle bibliothèque : Streamlit 1.67, pandas et matplotlib suffisent.
- Réutilise les fonctions de format français déjà présentes (`nombre`, `pct`, `entier`).
- Vocabulaire : « associé à » partout ; le mot « effet » seulement pour le tutorat, comme aujourd'hui.

## Étape 1 — Filtre par filière
1. Barre latérale, sous le seuil : `st.sidebar.multiselect("Filières", …)`.
   - Les 5 filières, dans un ordre fixe défini dans `config` : Informatique, Gestion, Droit, Génie civil, Communication.
   - Par défaut, toutes sont choisies. Si la sélection est vide, traite-la comme « toutes » et affiche un court message.
2. Dans `src/tableau_de_bord.py`, ajoute :
   - une fonction qui ajoute la filière à la table de la semaine, à partir de `donnees["base"]` ;
   - une fonction qui garde les filières choisies.
   Une filière absente devient « non renseignée ». Il n'y en a aucune aujourd'hui, mais le code doit le gérer.
3. Le filtre s'applique à trois pages : « Vue d'ensemble », « Étudiants à risque » et le menu de la « Fiche étudiant ».
4. Il **ne s'applique pas** à « Effet du tutorat » (D-70, point 3). Ajoute sur cette page la phrase : « Le filtre par filière ne s'applique pas ici : l'effet est estimé sur toute la promotion (photo de la semaine 8). » Il ne s'applique pas non plus à « À propos ».
5. Quand toutes les filières ne sont pas choisies, rappelle les filières actives sous le titre de chaque page filtrée (par exemple « Filières : Informatique, Droit »).
6. Le filtre ne change aucun chiffre d'un étudiant. Son risque reste celui du modèle : le filtre choisit seulement les lignes affichées.

## Étape 2 — Page « Vue d'ensemble »
1. C'est une nouvelle page, **la première** du menu, ouverte par défaut. Son nom va dans `config` : « Vue d'ensemble ».
2. **Chiffres clés** : 4 `st.metric`, pour la semaine L, le seuil et les filières choisis :
   - les étudiants encore suivis ;
   - les signalés, avec leur part ;
   - le risque Cox moyen ;
   - les signalés sans tutorat.
3. **Graphique « Part des étudiants signalés par filière »** (matplotlib) :
   - des barres horizontales, d'une seule couleur, puisque c'est une grandeur et pas une identité ;
   - triées de la plus haute à la plus basse ;
   - chaque barre porte son étiquette, par exemple « 3,9 % (24 / 616) » ;
   - l'axe est en pourcentage.

   Sous le graphique, ajoute deux phrases :
   - « Les petits groupes donnent des pourcentages fragiles : lire aussi les effectifs. »
   - « La filière est associée au risque ; ce n'est pas une cause. »
4. **Tableau « Les 10 étudiants les plus à risque »** (la taille du top va dans `config`) :
   - colonnes : Identifiant, Filière, Risque Cox, Risque sem. suivante, Tutorat ;
   - même format que la page « Étudiants à risque » ;
   - légende : « Détail et fiche d'entretien : page Fiche étudiant. »
5. **Encadré de rappel de l'effet du tutorat.** Les chiffres sont lus par `resume_effet`, jamais écrits à la main : « Commencer le tutorat avant la fin de la semaine 8 : −6,9 points de risque de décrochage à 30 semaines (IC à 95 % : [−9,6 ; −4,0]). Estimation sur toute la promotion ; détail sur la page Effet du tutorat. »
6. Dans `src/tableau_de_bord.py`, ajoute une fonction par bloc. Noms indicatifs :
   - `resume_vue_ensemble(table, seuil)` ;
   - `signales_par_filiere(table, seuil)` ;
   - `plus_a_risque(table, n)`.

## Étape 3 — Export CSV (page « Étudiants à risque »)
1. Sous le tableau, ajoute un `st.download_button` « Télécharger la liste (CSV) ». Il exporte exactement les lignes affichées, en tenant compte du seuil, de la case « toute la population » et du filtre de filière.
2. Colonnes : identifiant, filière, risque Cox (%), risque de la semaine suivante (%), facteurs associés, tutorat, fiche LLM. Ni genre ni région.
3. Le format doit s'ouvrir correctement dans Excel en français :
   - séparateur « ; » ;
   - virgule décimale ;
   - encodage `utf-8-sig`, c'est-à-dire de l'UTF-8 avec BOM, pour que les accents s'affichent.

   Ces réglages vont dans `config`. Nom du fichier : `horizon_etudiants_a_risque_semaine{L}_seuil{S}.csv`.
4. La fonction de `src/` renvoie les octets du fichier. Les tests vérifient :
   - le séparateur et le BOM ;
   - les colonnes, sans genre ni région ;
   - le nombre de lignes.

## Étape 4 — Courbe de la filière dans la fiche étudiant
1. Ajoute à `figure_survie` une troisième courbe, « moyenne de sa filière (cohorte 2025) ». Elle se calcule exactement comme la courbe de la promotion : c'est la moyenne des courbes Cox (`predictions["survie_cox"]`) des étudiants de la cohorte 2025 de la même filière.
2. Dans `src/`, ajoute une fonction ou une colonne `survie_moyenne_filiere`. Les tests vérifient trois choses :
   - sur un petit exemple, la courbe est égale à la moyenne calculée à la main ;
   - ses valeurs restent entre 0 et 1 ;
   - elle ne monte jamais.
3. Donne-lui un style de trait distinct, par exemple en pointillés, et le nom de la filière dans la légende. Garde les couleurs des deux autres courbes, et place la légende sans qu'elle chevauche les courbes.
4. Ajoute une légende sous la figure : « Courbes du modèle de Cox (moyennes de courbes prédites), pas des proportions observées. »

## Étape 5 — Recherche par identifiant (page « Fiche étudiant »)
1. Ajoute un champ `st.text_input` « Rechercher un identifiant (ex. HZ26904) » au-dessus du menu. La saisie est normalisée : espaces retirés, majuscules.
2. La recherche porte sur **tous** les étudiants de la cohorte 2025 encore suivis après la semaine L, quels que soient le seuil et le filtre de filière : on cherche un étudiant précis.
   - Si l'étudiant est trouvé, sa fiche s'affiche à la place de celle du menu.
   - S'il est sous le seuil ou hors du filtre, dis-le en une ligne.
3. S'il n'est pas trouvé, le message dépend du cas :
   - **cohorte 2024** : « HZ15685 appartient à la cohorte 2024, qui sert à apprendre les modèles : il n'est pas dans le tableau de bord. » ;
   - **cohorte 2025, sorti avant la fin de la semaine L** : « HZ48273 n'est plus suivi après la semaine 8 (décrochage, transfert ou fin de suivi plus tôt). » ;
   - **identifiant inconnu** : « Identifiant inconnu. »
4. La fonction de `src/` renvoie un statut (trouvé, cohorte 2024, sorti, inconnu) et la ligne de l'étudiant.
   - Tests unitaires : les 4 cas, sur de petits tableaux.
   - Test sur les vraies données, en semaine 8 : HZ26904 est trouvé, HZ15685 est en cohorte 2024, HZ48273 est sorti.

## Étape 6 — Tests et vérifications
1. Un test unitaire par nouvelle fonction de `src/`, sur un petit tableau construit dans le test.
2. Des tests invariants sur les vraies données, ignorés proprement si `data/processed/` manque. En semaine 8, avec le seuil de 40 % et toutes les filières, tu dois retrouver les chiffres de référence du contexte :
   - 2 177 suivis, 54 signalés, un risque moyen de 17,8 %, 37 signalés sans tutorat ;
   - par filière : 24, 11, 10, 7 et 2 signalés, soit 54 au total ;
   - le premier du top : HZ26904.
3. Fais un test de fumée de l'application avec `streamlit.testing.v1.AppTest`, déjà inclus dans Streamlit, sans nouvelle bibliothèque : chacune des 5 pages s'ouvre sans exception avec les réglages par défaut. Si `AppTest` ne permet pas de changer de page, dis-le dans le compte rendu au lieu de bricoler.
4. Lance `pytest` : tous les tests passent, les 291 anciens et les nouveaux. Aucun test existant n'est modifié pour passer.
5. Lance l'application (`streamlit run app/app.py`) et ouvre chaque page, avec deux ou trois combinaisons de filières.

## Étape 7 — Documentation
1. Dans `README.md`, sur la branche, ajoute une section « Évolutions après le rendu (branche `v2-tableau-de-bord`) ». Elle dit :
   - que la version notée est l'étiquette `rendu-final` ;
   - quelles sont les 5 nouveautés de ce lot ;
   - que le tableau de bord compte désormais 5 pages.

   Ne modifie pas le tableau « Livrables ».
2. Dans l'en-tête des modules modifiés, écris « Tâches couvertes : DB-01, DB-02 ».
3. Sur la page « À propos », ajoute une ligne sur le filtre par filière : c'est un filtre d'affichage, et l'effet du tutorat n'est pas filtré.
4. Ne touche ni au rapport, ni à la note, ni au dossier de gestion de projet, ni au support, ni à la vidéo, ni à `docs/gestion_projet/`.

## Commits
Fais de petits commits, sur la branche `v2-tableau-de-bord`, par exemple :
- `DB-02 : filtre par filière dans le tableau de bord`
- `DB-02 : page Vue d'ensemble`
- `DB-02 : export CSV de la liste des étudiants à risque`
- `DB-02 : courbe moyenne de la filière dans la fiche étudiant`
- `DB-02 : recherche par identifiant`
- `DB-02 : README, évolutions après le rendu`

Puis `git pull --rebase origin v2-tableau-de-bord` et push sur `origin v2-tableau-de-bord`. Jamais sur `main`.

## Hors périmètre
- Le design (lot 2, D-71), l'évolution des signalements semaine par semaine, une page sur l'équité, la mise en ligne.
- Tout changement des modèles, des seuils, des fichiers de résultats ou de `run_all.py`.

## Compte rendu
Au format du §10 de `CLAUDE.md`. Dans « Résultats clés », donne :
- les chiffres de référence retrouvés ;
- le nombre de tests ;
- le temps passé, approximatif.

Indique aussi si l'étiquette `rendu-final` a bien été poussée.
