# RV04 — Relecture finale avant le rendu (relecture du 29/11/2026, de 17 h 11 à 17 h 18)

Demande : `docs/consignes/R04_relecture_finale.md`. Clone relu : commit `02c2c17` (GP-06 et la vidéo DO-04 compris), puis **`d8b92df` (C19, arrivé à 17 h 21) pour la question 1**, revérifiée à 17 h 21 (complément en fin de rapport).
Les PDF ont été lus avec `pypdf`, installé hors du dépôt. Aucun appel à l'API, et aucun `.env` dans le clone.

## Résumé

Le fond est prêt :
- les chiffres clés sont identiques dans le rapport, la note, le README, le dossier et les fichiers de résultats ;
- les critères non atteints sont dits dans le rapport ;
- aucun secret n'est suivi par git, `data/raw/` est intact et les messages sont pseudonymisés ;
- les **291 tests** passent, et aucune décision n'est restée « proposée ».

**À corriger avant 17 h 30 :**
- RV04-01 : textes provisoires et renvois cassés dans le **dossier de gestion de projet**, visibles dans le PDF. Toujours présents à 17 h 21.

**Levé à 17 h 21 :** RV04-02. C19 a apporté le support (PDF de 13 pages et PPTX) et le README complet ; les 12 liens locaux existent.

**Constats : 🔴 0 (RV04-02 levé) · 🟠 1 · 🟡 1.**

## Constats

### RV04-01 🟠 Le dossier de gestion de projet (PDF et sources) contient des textes provisoires et 3 renvois vers un fichier inexistant
- Où (sources, puis PDF recompilé `docs/gestion_projet/dossier_gestion_projet.pdf`) :
  - `journal_de_bord.md:7` : « _à compléter par Saliou_ » (13/11) ;
  - `journal_de_bord.md:9`, `:13` et `:18` : « _Cause à préciser par Saliou._ » (17/11, 21/11, 26/11) ;
  - `sprint1_revue_retrospective.md:71` : « (cause à préciser…) » ;
  - `sprint1_revue_retrospective.md:86` : « Autres remarques de l'enseignant : *à compléter par Saliou.* » ;
  - `sprint2_planification.md:3` : bandeau « **Brouillon** rédigé par la session de pilotage le 23/11… à valider par Saliou » ;
  - renvois vers `temps_par_tache_brouillon.md`, **qui n'existe pas** (le fichier s'appelle `temps_par_tache.md`) : `journal_de_bord.md:23`, `sprint1_revue_retrospective.md:28`, `sprint2_revue_retrospective.md:25`.
- Preuve : texte extrait du PDF (26 pages) : « à compléter » 2 fois, « à préciser » 2 fois, « Brouillon rédigé… à valider par Saliou » 1 fois, `temps_par_tache_brouillon.md` 3 fois. Et `ls docs/gestion_projet/temps_par_tache_brouillon.md` → fichier absent.
- Impact : le dossier de gestion de projet est noté (3 points). Un correcteur y lira des passages inachevés et des renvois vers un fichier introuvable.
- Correction proposée (environ 10 min, recompilation comprise ; Saliou fournit les phrases) :
  1. 13/11 : « Aucun travail : projet pas encore démarré. » ;
  2. 17/11, 21/11, 26/11 : remplacer « _Cause à préciser par Saliou._ » par la cause réelle, ou retirer la phrase. Même chose à la ligne 71 de la rétrospective du sprint 1 ;
  3. rétrospective du sprint 1, ligne 86 : les remarques de l'enseignant, ou « Aucune autre remarque. » ;
  4. `sprint2_planification.md:3` : retirer le bandeau « Brouillon… à valider », ou écrire « validé par Saliou le … » ;
  5. remplacer `temps_par_tache_brouillon.md` par `temps_par_tache.md` dans les 3 fichiers ;
  6. recompiler le PDF et contrôler que le texte extrait ne contient plus « à compléter », « à préciser » ni « brouillon.md ».

### RV04-02 ✅ levé à 17 h 21 (était 🔴 conditionnel) Livrable L7 absent et README encore « à venir » à 17 h 16
- Où : `README.md:19` (L5 : « vidéo de démonstration : à venir le 29/11 ») et `README.md:21` (L7 : « à venir le 29/11 ») ; dossier `docs/`.
- Preuve : aucun support PDF ou PPTX dans le dépôt (`ls docs/*.pdf docs/*.pptx` → seulement le rapport, la note et le cahier des charges). La vidéo `docs/video_demo_tableau_de_bord.mp4` (4,0 Mo) est bien arrivée, mais le README ne pointe pas encore vers elle.
- Impact : bloquant si rien n'est poussé avant 18 h, puisqu'un livrable du cahier (§12) manquerait. C'est l'objet de C19, en cours.
- Correction proposée (C19) :
  - pousser le support (PDF ou PPTX, 13 pages prévues) ;
  - dans le README, lier `docs/video_demo_tableau_de_bord.mp4` (L5) et le support (L7) ;
  - vérifier que chaque lien du README pointe vers un fichier existant : aujourd'hui, les 5 liens locaux existent.

### RV04-03 🟡 Le README ne cite pas deux des trois critères non atteints
- Où : `README.md:96` (section « Limites connues »).
- Constat : l'équité non mesurée y figure (ligne 101), mais ni l'équilibre manqué de la photo en semaine 6 (|SMD| maximal 0,124), ni la proportionnalité non vérifiée de l'emploi dans le Cox 2024 (D-64).
- Preuve : aucune occurrence de « semaine 6 », « L = 6 », « équilibre », « Schoenfeld » ou « proportionn » dans le README. Le rapport, lui, les dit (texte extrait : « semaine 6 » 4 fois, « Schoenfeld » 2 fois, « équité » 5 fois).
- Impact : faible, car le rapport est complet. Mais le README est souvent la première chose lue.
- Correction proposée (facultative) : deux puces dans « Limites connues » :
  - photo en semaine 6 : équilibre non atteint (|SMD| maximal 0,124), rapportée telle quelle ;
  - Cox 2024 : proportionnalité non vérifiée pour l'emploi (p = 0,030), non corrigée (D-64).

## Réponses aux questions de R04

1. **Livrables (état à 17 h 16).**
   - Rapport : **19 pages** (15 à 20 demandées).
   - Note : **2 pages**, avec le lien du dépôt en page 1.
   - Dossier de gestion de projet : PDF de **26 pages**, plus l'export du Kanban (`kanban_export.csv`).
   - Vidéo présente.
   - **Support absent** et README pas à jour (RV04-02).
   - Les 5 liens locaux du README existent.
2. **Mêmes chiffres partout.** Tous retrouvés et identiques dans le rapport (texte du PDF) et les fichiers de résultats (`ca_effet_principal.csv`, `ca_sensibilite.csv`, `ml_mesures_rentree.csv`). Valeurs vérifiées :
   - 28,8 % de décrochages ; semaines 4 à 7 et 15-16 ;
   - HR 1,77 et 0,84 ;
   - C-index 0,642, 0,638 et 0,610 ;
   - 19,9 % → 13,0 %, −6,9 points (−9,6 à −4,0) ;
   - variantes de −4,7 à −7,1 (fenêtre 1 à 2 : −4,7 ; support strict : −7,1) ;
   - E-value 2,44 ; 54 fiches ; 291 tests.

   La note reprend les chiffres de l'effet. Le README reprend tout sauf 0,642 et 2,44, qu'il ne cite pas. Aucune contradiction trouvée.
3. **Vocabulaire et honnêteté.**
   - Dans le README, « effet » n'apparaît que pour l'estimation causale.
   - Dans les notebooks 01 à 04 et 06, aucun « cause » ni « réduit » ne parle du décrochage hors du causal : « réduit l'erreur » (notebook 04) parle du Brier score, et les « causes » du notebook 06 sont dans l'avertissement (« pas des causes »).
   - Les trois critères non atteints sont dits dans le rapport ; le README n'en cite qu'un (RV04-03).
4. **Sécurité et données.**
   - Seul `.env.example` est suivi par git ; aucune clé au format `AIza` + 35 caractères dans tout l'historique.
   - `.env*` est ignoré (`.gitignore:155`).
   - `data/raw/` est intact : le test des empreintes fait partie des 291 tests réussis.
   - `data/processed/messages.csv` : 0 e-mail, 0 téléphone, 174 balises de pseudonymisation.
5. **Dossier de gestion de projet.**
   - Les 8 éléments sont présents : backlog, captures (18/11, 19/11, 24/11, 27/11, 29/11), deux burndowns, journal, revues et rétrospectives des deux sprints, registre des risques, temps par tâche, bilan personnel.
   - Les heures concordent : **58 h** au journal comme au tableau, jour par jour.
   - Les captures manquantes du 13/11 et du 17/11 sont expliquées (registre R12, rétrospective du sprint 1).
   - Restent les textes provisoires de RV04-01.
6. **Reproductibilité.** `pytest` : **291 réussis** en 73 s, avec un proxy invalide (aucun accès réseau).
7. **Décisions.** Aucune décision au statut « proposée » sur les 69 décisions. Seul le gabarit D-xx porte « Statut : » sans valeur.

## Questions
- Aucune.

## Vérifié sans problème
- Les chiffres du rapport, de la note, du README, du dossier et des résultats sont cohérents.
- Les 291 tests passent.
- Aucun secret n'est suivi par git, les messages sont pseudonymisés et `data/raw/` est intact.
- Le registre des décisions est sans décision en attente, et les heures concordent.

## Complément : question 1 après C19 (17 h 21, commit `d8b92df`)
- **L1 à L7, tous présents** :
  - rapport : 19 pages ;
  - note : 2 pages, avec le lien du dépôt en page 1 ;
  - support de soutenance : `docs/support_soutenance.pdf` (**13 pages**) et `.pptx` ;
  - dossier de gestion de projet : PDF de 26 pages, plus l'export du Kanban (`kanban_export.csv` et l'export TSV « View 1 ») ;
  - vidéo : `docs/video_demo_tableau_de_bord.mp4`, liée depuis L5.
- **README** : 12 liens locaux, tous vers des fichiers existants ; plus aucun « à venir ».
- RV04-01 est **toujours ouvert** à 17 h 21 : `journal_de_bord.md` contient encore 5 textes à corriger, et `sprint1_revue_retrospective.md` 3.

## Limites de la relecture
- Temps limité : relecture de 17 h 11 à 17 h 22, question 1 revérifiée à 17 h 21 après C19.
- Le contenu du support et de la vidéo n'a pas été regardé. Les PDF ont été lus par extraction de texte, pas visuellement (mise en page non vérifiée).
- `run_all.py` n'a pas été relancé, conformément à R04 (C18 l'a fait sur un clone neuf).
