# Consigne C21 — DB-03 : nouveau design du tableau de bord, page « Effet du tutorat » en deux niveaux, vagues de risque

## Emplacement du projet
- Dossier du dépôt : `C:\Users\SERIGNE SALIOU SEYE\Projets\horizon-decrochage-tutorat` (chemin entre guillemets).
- Branche **`v2-tableau-de-bord` uniquement** (CLAUDE.md §0) :
  ```
  git switch v2-tableau-de-bord
  git pull --rebase origin v2-tableau-de-bord
  ```
  Vérifie `git branch --show-current` avant chaque commit. Aucun commit ni push sur `main`.
- Durée visée : 1 h 30 à 2 h.

## Contexte
- Lot 2 des évolutions personnelles (D-70). Saliou a validé une **maquette** de deux écrans, la vue d'ensemble et l'effet du tutorat (D-71, D-72). Elle est privée, mais tout ce qu'il faut est décrit ci-dessous. Saliou peut aussi te coller une capture.
- Le but est d'**approcher la maquette au plus près avec Streamlit**, sans viser le pixel près. Si un détail est impossible ou coûteux, fais le plus proche et note-le dans les écarts.
- **Rien n'est recalculé** : l'application relit toujours les résultats de `run_all.py`. Chaque chiffre affiché est lu dans un fichier de résultats ou calculé à partir d'eux par une fonction testée, **jamais écrit à la main** dans le code.

## Règles à respecter
- La logique va dans `src/tableau_de_bord.py`, avec des fonctions testées. `app/app.py` fait l'affichage.
- Les couleurs, les tailles et les libellés fixes vont dans `src/config.py`.
- **Pas de nouvelle bibliothèque** : Streamlit 1.67 et matplotlib suffisent.
- Le **thème** passe par `.streamlit/config.toml`. Vérifie les clés disponibles dans la documentation officielle de Streamlit 1.67 (page « Theming »). N'ajoute du CSS que pour ce que le thème ne sait pas faire, et garde-le court et commenté.
- Si tu écris du HTML (`st.markdown(..., unsafe_allow_html=True)`) :
  - passe chaque valeur par `html.escape` ;
  - n'y mets **jamais** de texte tapé par l'utilisateur, comme le champ de recherche.
- Ni genre ni région affichés (D-68). Vocabulaire : « associé à » partout ; « effet » seulement sur la page du tutorat.
- Couleurs : celles du tableau ci-dessous. La paire bleu / orange est vérifiée pour les daltoniens. Garde en plus une seconde différence (style de trait, étiquette), pour que la couleur ne soit jamais le seul repère.

| Rôle | Couleur |
|---|---|
| Bleu nuit : texte principal, barre latérale | `#14213D` |
| Fond de page, crème | `#F7F6F1` |
| Cartes | `#FFFFFF`, bordure `#E6E2D8`, coins arrondis de 14 px environ |
| Bleu principal : boutons, barres, tutorés | `#1F5FAE` ; fond clair `#E6EEF8` |
| Orange alerte : risque, non-tutorés | `#C2410C` ; fond clair `#FBEAE0`, texte sur ce fond `#8A3A12` |
| Texte secondaire | `#5B6170` ; texte de la barre latérale `#E9ECF2` et `#B8C0D0` |
| Étiquette neutre | fond `#EEECE6`, texte `#3E4452` |

- Polices : **Space Grotesk** pour les titres et **Inter** pour le texte, si le thème de Streamlit 1.67 permet de les charger. Sinon, la police sans empattement du système. Dans matplotlib, la police par défaut suffit.

## Étape 1 — Thème et style commun
1. Crée `.streamlit/config.toml` :
   - `primaryColor` bleu `#1F5FAE` (fini le rouge), fond `#F7F6F1`, texte `#14213D` ;
   - barre latérale en bleu nuit `#14213D` avec un texte clair, si la version le permet ;
   - coins arrondis et bordures comme dans le tableau ;
   - polices (voir plus haut) ;
   - masque le bouton « Deploy » (option de la barre d'outils, par exemple `client.toolbarMode`).
2. Écris une fonction de style matplotlib commune à toutes les figures :
   - pas de cadre en haut ni à droite ;
   - une grille claire (`#ECE8DF`) ;
   - des graduations en `#5B6170` ;
   - un texte d'au moins 11 points ;
   - les couleurs prises dans `config`.
3. Mets le badge « Données synthétiques » (fond `#FBEAE0`, texte `#8A3A12`) en haut à droite du titre de chaque page.

## Étape 2 — Barre latérale et menu
1. En haut : « Horizon », puis « Décrochage et tutorat · cohorte 2025 ».
2. Le menu, avec des icônes Material :
   - `:material/space_dashboard:` Vue d'ensemble ;
   - `:material/warning:` Étudiants à risque ;
   - `:material/person:` Fiche étudiant ;
   - `:material/trending_up:` Effet du tutorat ;
   - `:material/info:` À propos.

   Fais au plus simple : des icônes dans les libellés du menu actuel. Passe à `st.navigation` seulement si c'est plus simple et que le test des 5 pages reste vert.
3. Une section « Réglages » regroupe la semaine L, le seuil et les filières. En bas : « Données synthétiques · identifiants pseudonymisés ».

## Étape 3 — Page « Vue d'ensemble » (comme la maquette)
1. **En-tête** : le titre, une ligne de rappel (« Semaine 8 · seuil de 40 % · toutes les filières », ou les filières actives) et le badge.
2. **4 cartes de chiffres clés** (`st.metric(..., border=True)` ou cartes HTML), chacune avec une ligne d'explication dessous :

| Carte | Valeur (semaine 8, 40 %) | Ligne dessous |
|---|---|---|
| Encore suivis après la semaine L | 2 177 | étudiants de la cohorte 2025 |
| Signalés (risque ≥ S %), avec un point orange | 54 | 2,5 % des suivis |
| Risque moyen | 17,8 % | de décrocher d'ici la semaine 30 |
| Signalés sans tutorat | 37 | sur 54 signalés |

3. **Deux cartes côte à côte** :
   - **« Part des signalés par filière »** :
     - les barres actuelles, restylées en bleu, avec les étiquettes directes (« 3,9 % (24 / 616) ») et triées ;
     - un « ⓘ Comment lire » en infobulle, qui dit : les petits groupes donnent des pourcentages fragiles, et la filière est associée au risque, ce n'est pas une cause.
   - **« Vagues de risque au fil de l'année »** (nouveau, D-72) :
     - **la donnée** : pour chaque semaine prédite (L + 1, de 2 à 30), la moyenne du « risque de la semaine suivante » des étudiants encore suivis. Le graphique respecte le filtre de filière ;
     - **la ligne** : bleue, de 2 px ;
     - **les semaines critiques** : surlignées en `#FBEAE0`, avec la légende « semaines critiques ». Elles sont calculées par la règle D-47 sur les 5 000 étudiants, avec `survie.risque_hebdomadaire(base)` puis `survie.marquer_semaines_critiques`, comme dans le rapport. Tu dois retrouver les semaines 4, 5, 6, 7, 15 et 16, vérifiées par le pilotage ;
     - **la semaine L** : un trait pointillé vertical, avec « photo : semaine L » ;
     - **le pic** : marqué d'un point et de son étiquette, calculée et non écrite (« 2,7 % · semaine 16 ») ;
     - **l'axe** : en pourcentage ;
     - **une infobulle « ⓘ Comment lire »**.

     **Ne trace pas** le nombre de signalés semaine par semaine : il baisse tout seul au fil de l'année (D-72).

     Dans `src/`, écris une fonction `vagues_de_risque(donnees, filieres)` qui renvoie la semaine prédite et le risque moyen en %. Les 29 semaines se calculent une fois, puis restent en cache. Valeurs attendues pour toutes les filières : semaine 6 → 2,49 % ; semaine 9 → 1,10 % ; semaine 16 → 2,75 % (le pic) ; semaine 30 → 0,27 %.
4. **Carte « Les 10 étudiants les plus à risque »**, en tableau HTML comme dans la maquette :
   - **colonnes** : Étudiant, Filière, Risque d'ici la semaine 30, Semaine suivante, Tutorat ;
   - **le risque** : une barre orange `#C2410C` sur un fond `#F6E6DC`, avec la valeur écrite à droite, en bleu nuit ;
   - **le tutorat** : une étiquette « aucun » (neutre) ou « en cours · semaine X » (bleu) ;
   - **deux boutons** :
     - « Télécharger (CSV) » : le même export que la page « Étudiants à risque », pour toute la liste filtrée ;
     - « Voir toute la liste → » : il mène à la page « Étudiants à risque ».
5. **Carte de l'effet**, sur fond bleu nuit :
   - en gros, « −6,9 points » ;
   - dessous, « Effet du tutorat commencé avant la fin de la semaine 8 » ;
   - en petit, « sur le risque de décrocher à 30 semaines · IC à 95 % [−9,6 ; −4,0] · estimé sur toute la promotion » ;
   - un bouton clair « Voir le détail → » qui mène à la page « Effet du tutorat ».

   Les chiffres viennent de `resume_effet`.

## Étape 4 — Page « Effet du tutorat » en deux niveaux
**Niveau 1 : pour tout le monde, en haut.**
1. Titre : « Le tutorat fonctionne-t-il ? ». Dessous : « Étudiants encore inscrits à la fin de la semaine 8 · toute la promotion 2025 ». Garde la phrase du lot 1 sur le filtre de filière, en une ligne discrète.
2. **Grande carte, sur fond bleu nuit.**
   - **Une petite ligne de réponse**, calculée à partir de l'IC :
     - si tout l'intervalle est sous 0 : « Oui, d'après nos données » ;
     - sinon, une formule prudente, par exemple « Pas d'effet démontré ».
   - **En gros : « −6,9 points ».**
   - **Une phrase** : « Commencer le tutorat avant la fin de la semaine 8 fait passer le risque de décrocher d'ici la semaine 30 de 19,9 % à 13,0 %. »
   - **« Marge d'incertitude : entre −4,0 et −9,6 points (IC à 95 %) ».**
   - **À droite, deux mini-cartes :**
     - « ≈ 14 » avec « étudiants à tutorer pour éviter un décrochage ». C'est l'arrondi de 1 ÷ |différence de risque|, calculé par une fonction de `src/`, testée ;
     - « +1,2 sem. » avec « de présence en moyenne, des semaines 9 à 30 ». C'est la différence de RMST.
3. **Deux colonnes.**
   - **À gauche, « Encore inscrits après la semaine 8 »** : les courbes pondérées (`ca_courbes_ponderees.csv`).
     - Tutorés en bleu, non-tutorés en orange, avec une légende au-dessus.
     - Les valeurs de la semaine 30 sont écrites au bout des courbes (87,0 % et 80,1 %).
     - L'axe vertical part de 70 %, et c'est dit sous la figure : « Courbes pondérées : on compare des étudiants qui se ressemblent. L'axe commence à 70 %. »
   - **À droite, la carte « Est-ce fiable ? »**, en 3 lignes avec des icônes. Tous les chiffres sont lus dans les résultats :
     - ✅ **les groupes comparés se ressemblent** : toutes les caractéristiques mesurées sont équilibrées après pondération (plus grand écart 0,060, seuil 0,1). Ces valeurs viennent de la ligne principale de `ca_sensibilite.csv`. N'écris pas « 24 » s'il n'est dans aucun fichier ;
     - ✅ **le résultat tient** dans les 6 variantes testées, entre −4,7 et −7,1 points. Si les variantes ne vont pas toutes dans le même sens, écris-le à la place ;
     - ⚠️ **une hypothèse** : aucun facteur caché, comme la motivation, ne fausse la comparaison. Pour annuler l'effet, il devrait peser plus que l'emploi. Donne les chiffres : l'E-value de 2,44 contre le HR de l'emploi, 1,72, lu dans `ml_hr_cox_2024.csv`.
   - **Sous cette carte, l'encadré « Que faire ? »**, sur fond `#E6EEF8` : « Proposer le tutorat tôt, avant la fin de la semaine 8. Le score aide à choisir qui contacter ; le conseiller décide. »

**Niveau 2 : pour les spécialistes.**

4. Un `st.expander("Détails techniques", expanded=False)` contient tout le contenu technique actuel :
   - les 4 mesures avec leurs IC (rapport des risques, hazard ratio, gain de RMST, E-value et sa borne) ;
   - le tableau des variantes ;
   - les 3 hypothèses complètes ;
   - la règle de la photo et le bootstrap.

   Rien ne disparaît : tout est rangé.

## Étape 5 — Fiche étudiant et corrections du lot 1
1. **Ligne en double** : n'affiche plus « Tutorat : … » sous les chiffres quand le texte complet est le même que le texte court.
2. **Courbe de survie** :
   - l'étudiant en orange `#C2410C` en trait plein ;
   - la promotion en bleu `#1F5FAE` en tirets ;
   - la filière en gris `#5B6170` en tirets et points ;
   - une légende d'au moins 11 points, sous la figure.
3. **Fiche du LLM** :
   - l'avertissement officiel reste **mot pour mot** (`fiche["avertissement"]`), mais en style compact : une petite ligne grise avec une icône ⚠ ;
   - la ligne « Modèle · prompt · date » passe dans une infobulle sur le titre « Fiche d'entretien rédigée par le LLM » (paramètre `help`).
4. **Intervalles** : utilise des espaces insécables dans `intervalle()` et dans les textes, pour que « [−9,6 ; −4,0] » ne soit jamais coupé en fin de ligne.
5. **Pages « Étudiants à risque » et « À propos »** : applique le thème.
   - Dans le tableau, la colonne du risque peut devenir une `ProgressColumn` (de 0 à 100) si elle reste lisible. Mets-la en orange si la version le permet, sinon garde la couleur principale.
   - L'export CSV ne change pas.

## Étape 6 — Tests et vérifications
1. Un test unitaire par nouvelle fonction de `src/` : `vagues_de_risque`, le nombre à tutorer, la petite ligne de réponse calculée à partir de l'IC, et toute autre fonction ajoutée.
2. Tests sur les vraies données, ignorés si `data/processed/` manque :
   - le pic des vagues en semaine 16 à 2,75 % ;
   - les semaines critiques 4 à 7 et 15-16 ;
   - le nombre à tutorer égal à 14 ;
   - les valeurs des cartes de la vue d'ensemble, inchangées depuis le lot 1.
3. `AppTest` : les 5 pages s'ouvrent sans exception, et la page de l'effet contient le volet « Détails techniques ».
4. Lance `pytest` : les 307 anciens tests et les nouveaux passent. Aucun test existant n'est modifié pour passer, sauf s'il vérifie un texte d'affichage que cette consigne change. Dans ce cas, dis lequel et pourquoi.
5. Lance l'application et ouvre chaque page, sur grand écran puis dans une fenêtre d'environ 1 000 px.

## Étape 7 — Documentation
- Dans la section « Évolutions après le rendu » du README, ajoute le lot 2 : le nouveau design, les vagues de risque, et la page de l'effet en deux niveaux.
- Écris « DB-03 » dans l'en-tête des modules modifiés.
- Ne touche ni aux livrables du rendu ni à `docs/gestion_projet/`.

## Commits
Fais de petits commits `DB-03 : …` sur `v2-tableau-de-bord`, par exemple :
- `DB-03 : thème et style commun des figures`
- `DB-03 : barre latérale et menu avec icônes`
- `DB-03 : vue d'ensemble au nouveau design, vagues de risque`
- `DB-03 : page Effet du tutorat en deux niveaux`
- `DB-03 : fiche étudiant, corrections du lot 1`
- `DB-03 : README`

Puis `git pull --rebase origin v2-tableau-de-bord` et push.

## Hors périmètre
- La page sur l'équité et la mise en ligne (lot 3).
- Tout changement des modèles, des fichiers de résultats ou de `run_all.py`.

## Compte rendu
Au format du §10 de `CLAUDE.md`. Dans « Écarts », liste ce qui diffère de la maquette et pourquoi. Donne aussi le temps passé.
