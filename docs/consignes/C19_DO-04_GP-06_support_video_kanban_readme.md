# Consigne C19 — DO-04 et GP-06 : support de soutenance, vidéo, export du Kanban, README complet (issues #27, #30, #31)

## Emplacement du projet
- Dossier du dépôt : `C:\Users\SERIGNE SALIOU SEYE\Projets\horizon-decrochage-tutorat` (chemin entre guillemets).
- `git pull --rebase origin main`. Prérequis : le commit du pilotage `GP-06 : dossier de gestion de projet compilé en PDF` doit être présent. S'il manque, arrête-toi et signale-le.

## Contexte
- C'est la dernière consigne d'exécution avant la relecture finale R04. Le rendu est le dimanche 29/11 à 18 h, avec un objectif à 15 h.
- Saliou a placé ces fichiers dans sa copie de travail :
  - `docs/support_soutenance.pdf` : export PDF du support de soutenance (L7). Facultatif : `docs/support_soutenance.pptx`.
  - `docs/gestion_projet/kanban_export.csv` : export de la vue tableau du Kanban GitHub, avec le temps réel de chaque tâche (L6).
  - La vidéo de démonstration (L5), sous l'une de ces deux formes :
    - le fichier `docs/video_demo_tableau_de_bord.mp4`, s'il fait 50 Mo au plus ;
    - un lien, donné par Saliou dans son message de lancement.
- Ne modifie ni le code, ni les notebooks, ni les tests, ni les fichiers de `docs/gestion_projet/` écrits par le pilotage. Pas d'appel à l'API.

## Étape 1 — Contrôler et commiter les fichiers de Saliou
1. Vérifie que chaque fichier existe et fait moins de 50 Mo. Pour cela, utilise un `python -c` ponctuel, sans nouvelle bibliothèque.
   - S'il en manque un, demande-le à Saliou.
   - Si la vidéo dépasse 50 Mo, ne la commite pas : demande un lien à la place.
2. Pour `docs/support_soutenance.pdf`, compte les pages : nombre de correspondances de `rb"/Type\s*/Page(?![s\w])"`. Il doit y en avoir 16, une par diapositive. Si le nombre diffère, signale-le sans bloquer.
3. Pour `docs/gestion_projet/kanban_export.csv` :
   - affiche la ligne d'en-tête et le nombre de lignes ;
   - vérifie qu'une colonne porte le temps réel ;
   - ne modifie pas le fichier ;
   - si aucune colonne de temps réel n'existe, signale-le et continue.
4. Commits, un par livrable :
   - `DO-04 : support de soutenance en PDF, 16 pages (#30)` ;
   - `DO-04 : vidéo de démonstration du tableau de bord (#30)`, seulement si le fichier vidéo est commité ;
   - `GP-06 : export du Kanban avec le temps réel de chaque tâche (#31)`.

## Étape 2 — README complet
Modifie seulement `README.md` :
1. Tableau « Livrables », avec des liens relatifs cliquables :
   - **L5** : remplace « vidéo de démonstration : à venir le 29/11 » par le lien vers le fichier vidéo ou vers l'adresse donnée par Saliou.
   - **L6** : remplace « dossier PDF et export du Kanban : à venir le 29/11 » par les liens vers `docs/gestion_projet/dossier_gestion_projet.pdf` (dossier) et `docs/gestion_projet/kanban_export.csv` (export du Kanban).
   - **L7** : remplace « à venir le 29/11 » par le lien vers `docs/support_soutenance.pdf`, et vers le `.pptx` s'il existe.
2. Section « Installation et exécution », étape 3 : remplace la parenthèse sur les durées par « (environ 4 min sur le PC de développement ; sur un clone neuf, le 28/11 : 5 min 22 s sous Windows et 2 min sous Linux ; aucune clé d'API nécessaire) ». La mesure du 23/11 avant le repli de D-67 reste dans RV03 et dans D-67.
3. Section « Déclaration d'usage d'assistants IA », ligne « Claude, en conversation » : ajoute « support de soutenance, dossier de gestion de projet » à la liste des brouillons.
4. Commit : `DO-01 : README complet pour le rendu : vidéo, dossier de gestion de projet, support de soutenance (#27)`.

## Étape 3 — Vérifications
- `pytest` : nombre de tests réussis et échoués (291 attendus).
- Chaque lien relatif du README (`](…)` sans `http`) pointe vers un fichier ou un dossier existant. Vérifie-le avec un `python -c` ponctuel, sans rien ajouter au dépôt.
- `git status` propre après le push.

## Livraison
- Push sur `main` après `git pull --rebase origin main`. Pas de `closes #n`.
- Compte rendu au format du §10 de `CLAUDE.md`.
