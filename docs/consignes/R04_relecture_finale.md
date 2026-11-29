# R04 — Relecture finale avant le rendu (dimanche 29/11)

Suis `docs/consignes/R00_mission_relecteur.md`. Prérequis : le commit `GP-06 : dossier de gestion de projet compilé en PDF…` est sur `main`.

**Mis à jour le 29/11 à 16 h 10 (session de pilotage)** : pour gagner du temps, tu peux démarrer pendant que la session d'exécution fait C19. Traite d'abord les questions 2 à 7, puis la question 1 en dernier, après un `git pull --rebase origin main`, quand le commit C19 (`DO-01 : README complet pour le rendu…`) est arrivé. S'il n'est pas arrivé à la fin de ton temps, écris-le dans le rapport.

**Cadre propre à cette relecture**
- **Temps limité** : 45 minutes au plus. Le rendu est à 18 h et les corrections doivent être poussées avant 17 h 30.
- **Priorités** : d'abord ce qui coûterait des points ou serait faux, ensuite le reste.
- **Rien n'est modifié** : tu écris seulement ton rapport. Aucun appel à l'API ; si ton clone contient un `.env`, ne l'ouvre pas.

## Périmètre
L'état du dépôt après le commit GP-06, puis après C19 pour la question 1 :
- `README.md` ;
- `docs/` : rapport, note, support, dossier de gestion de projet, journal de nettoyage, décisions, revues ;
- `tests/`, `run_all.py`, `data/raw_sha256.txt`.

Référentiel : cahier des charges (§12 livrables, §12.1 dossier de gestion de projet, §13 grille) et `CLAUDE.md`.

## Questions à traiter, dans l'ordre
1. **Livrables L1 à L7** : chacun est présent et conforme au cahier.
   - Rapport : 15 à 20 pages.
   - Note : 2 pages au plus, avec le lien du dépôt en page 1.
   - Support : PDF ou PPTX.
   - Dossier de gestion de projet : PDF plus export du Kanban.
   - Vidéo, ou lien vers la vidéo.

   Chaque lien du README pointe vers un fichier existant. Pour compter les pages, compte les correspondances de `rb"/Type\s*/Page(?![s\w])"`.
2. **Mêmes chiffres partout.** Compare les chiffres clés entre le rapport, la note, le README, le support et les résultats de `data/processed/resultats/` :
   - 28,8 % de décrochages ;
   - semaines 4 à 7 et 15-16 ;
   - HR 1,77 et 0,84 ;
   - C-index 0,642 (Cox sur les 5 000), 0,638 et 0,610 (2025) ;
   - 19,9 % → 13,0 %, −6,9 points (−9,6 à −4,0), variantes de −4,7 à −7,1 ;
   - E-value 2,44 ;
   - 54 fiches ;
   - 291 tests.

   Le texte des PDF étant compressé, appuie-toi sur leurs sources quand c'est nécessaire : README, notebooks, fichiers de résultats.
3. **Vocabulaire et honnêteté** dans le README et dans `docs/` :
   - « effet », « cause » et « réduit » n'apparaissent que pour l'estimation causale, avec ses hypothèses ;
   - partout ailleurs, on écrit « associé à » ;
   - chaque critère non atteint est dit, sans être caché : équilibre en semaine 6, hypothèse PH pour l'emploi en 2024, équité non mesurée.
4. **Sécurité et données** :
   - aucun secret suivi par git (`.env`, motif de clé d'API du type `AIza`) ;
   - `data/raw/` intact (test des empreintes) ;
   - aucune donnée directement identifiante dans les fichiers produits (messages pseudonymisés).
5. **Dossier de gestion de projet (§12.1)** : les huit éléments sont présents et cohérents entre eux.
   - Éléments : backlog avec temps réel, captures du Kanban, deux burndowns commentés, journal de bord, revues et rétrospectives des deux sprints, registre des risques, tableau estimation / temps réel, bilan personnel.
   - Les heures du journal doivent concorder avec le tableau du temps par tâche.
   - Les captures manquantes (13/11 et 17/11) doivent être expliquées.
6. **Reproductibilité rapide** : `pytest` sur ton clone. Ne relance pas `run_all.py` : C18 l'a déjà fait sur un clone neuf, sous Windows et sous Linux.
7. **Registre des décisions** : il ne reste aucune décision au statut « proposée » qui aurait dû être validée.

## Livraison
- Rapport `docs/revues/RV04_relecture_finale.md`, commit `RV04 : relecture finale avant le rendu`, push sur `main`.
- Le verdict sépare :
  - ce qui **doit** être corrigé avant 17 h 30 (bloquant pour la note), avec la correction précise ;
  - ce qui peut rester en l'état (non bloquant).
