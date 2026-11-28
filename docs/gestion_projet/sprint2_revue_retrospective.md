# Sprint 2 — revue, burndown et rétrospective (GP-06)

> **Brouillon** rédigé par la session de pilotage le 28/11/2026 au soir, à relire et compléter par Saliou. À finaliser le 29/11, quand DO-04 et GP-06 seront terminées (lignes marquées « prévu »).

## 1. Le sprint en bref

| | Cahier des charges | Planning v3 (23/11) | Réel |
|---|---|---|---|
| Dates | ven. 20/11 → ven. 27/11 | dim. 22/11 (tâches tirées en avance) → ven. 27/11 | dim. 22/11 → dim. 29/11 (rendu reporté par le planning v4) |
| Objectif | « Prédire, prouver, restituer » : ML de survie, effet causal du tutorat, fiches LLM, tableau de bord, rapport, note, support | idem | **atteint pour les Must et les Should** ; la tâche Could (SV-05) est abandonnée |
| Tâches | 16 tâches, 33 h estimées | idem | 13 terminées au 28/11 ; 2 prévues le 29/11 (DO-04, GP-06) ; 1 abandonnée (SV-05) |
| Jalons | M3 effet causal le 24/11 ; gel des fonctionnalités le 25/11 ; rendu le 27/11 | idem | M3 le 23/11, un jour d'avance ; gel le 25/11 ; rendu le 29/11 |

## 2. Revue : ce qui a été livré

- **ML de survie (SV-03, SV-04)** : validation 2024 → 2025. Le Cox classe mieux que le gradient boosting à temps discret : C-index 0,638 contre 0,610, Brier intégré 0,133 contre 0,140, écart de calibration à 20 semaines de 2,8 points contre 5,9. Le score hebdomadaire (activité de la semaine précédente) atteint une AUC de 0,685, au niveau du Cox. *Le modèle simple est retenu pour les fiches et le tableau de bord.*
- **Effet du tutorat (CA-02 à CA-05)** : photo de la semaine 8 (4 316 étudiants, 773 tutorés) ; pondération par score de propension ; plus grand écart standardisé ramené de 0,757 à 0,060. Risque de décrocher d'ici la semaine 30 : 13,0 % avec tutorat contre 19,9 % sans, soit −6,9 points (IC à 95 % : −9,6 à −4,0), environ un décrochage évité pour 14 étudiants tutorés. Le résultat reste entre −4,7 et −7,1 points dans les variantes, avec une E-value de 2,44. *Le tutorat commencé tôt réduit le décrochage, sous trois hypothèses écrites dans le rapport.*
- **Fiches d'alerte (LL-01, LL-02)** : 54 fiches pour les étudiants à risque d'au moins 40 % en semaine 8, rédigées par Gemini 3.5 Flash-Lite à partir de champs fermés, sans donnée directement identifiante ; chaque chiffre est vérifié automatiquement. La version 2 du prompt corrige presque tous les défauts mesurés sur la version 1 (par exemple : actions sans fait qui les appuie, 22 → 2 fiches). Relecture de sécurité RV03 avant le premier appel.
- **Tableau de bord (DB-01)** : application Streamlit locale à 4 pages (étudiants à risque, fiche étudiant, effet du tutorat, à propos), calculs testés, aucun appel à l'API.
- **Documents (DO-01 à DO-03)** : README final, rapport technique de 19 pages, note de synthèse de 2 pages avec le lien du dépôt en page 1. Reproductibilité vérifiée sur un clone neuf : 5 min 22 s sous Windows, 2 min sous Linux, 291 tests réussis, aucun fichier modifié par la relance.
- **Prévu le 29/11** : support de soutenance et vidéo de démonstration (DO-04) ; dossier de gestion de projet en PDF et export du Kanban (GP-06) ; relecture finale R04.

## 3. Tâches : prévu et réel

Fin réelle = jour calendaire du dernier commit de la tâche. Temps réel : reconstitué le 28/11 (méthode et limites dans `temps_par_tache_brouillon.md`).

| ID | Tâche | Estimation (h) | Prévu (planning v3) | Fin réelle | Écart | Temps réel reconstitué (h) |
|---|---|---:|---|---|---|---:|
| SV-03 | Modèle ML de survie, validation 2024 → 2025 | 3 | — (tirée en avance) | dim. 22/11 | en avance | 1,7 |
| SV-04 | Comparaison Cox / ML | 2 | — (tirée en avance) | dim. 22/11 | en avance | 1,5 |
| CA-02 | Score de propension, support commun | 2 | — (tirée en avance) | dim. 22/11 | en avance | 0,5 |
| CA-03 | Pondération, équilibre, love plot | 2 | — (tirée en avance) | dim. 22/11 | en avance | 1,2 |
| CA-04 | Effet du tutorat, bootstrap | 3 | — (tirée en avance) | dim. 22/11 | en avance | 1,4 |
| CA-05 | Sensibilité, E-value, Cox dépendant du temps | 2 | — (tirée en avance) | lun. 23/11 | en avance | 1,0 |
| GP-05 | Planifier le sprint 2 | 0,5 | lun. 23/11 | mar. 24/11 | +1 j | 0,9 |
| LL-01 | Fiches d'alerte par LLM | 2,5 | lun. 23/11 (soir) | lun. 23/11 | 0 | 5,4 |
| LL-02 | Évaluer 20 fiches, prompt v2 | 1 | mar. 24/11 | mer. 25/11 | +1 j | 7,0 |
| DB-01 | Tableau de bord | 3 | mar. 24 → mer. 25/11 | mer. 25/11 | 0 | 2,7 |
| SV-05 | Équité et effet selon la bourse (Could) | 1,5 | mer. 25/11 | abandonnée au gel du 25/11 | — | 0 |
| DO-01 | README complet, test sur un clone neuf | 1,5 | ven. 27/11 | sam. 28/11 | +1 j | _à compléter (28/11)_ |
| DO-02 | Rapport technique | 4 | mar. 24 → jeu. 26/11 | sam. 28/11 | +2 j | _à compléter (28/11)_ |
| DO-03 | Note de synthèse | 1,5 | jeu. 26/11 | sam. 28/11 | +2 j | _à compléter (28/11)_ |
| DO-04 | Support de soutenance, vidéo | 2 | jeu. 26/11 | dim. 29/11 (prévu) | +3 j | _à compléter (29/11)_ |
| GP-06 | Dossier de gestion de projet, revue finale | 1,5 | ven. 27/11 | dim. 29/11 (prévu) | +2 j | _à compléter (29/11)_ |
| **Total** | | **33** | | | | |

Sur les 10 tâches terminées dont le temps est connu : 21 h estimées, 23,3 h reconstituées. Les deux tâches LLM expliquent l'écart (12,4 h pour 3,5 h estimées) ; les tâches de modélisation, elles, ont pris moins de temps que prévu.

## 4. Burndown du sprint 2

![Burndown du sprint 2](burndown_sprint2.png)

Données : `burndown_sprint2.csv` (heures estimées restantes à la fin de chaque jour ; ligne idéale du 22/11 au 27/11, fin prévue au planning v3).

| Jour | Idéal (h) | Réel (h) | Terminées ce jour-là |
|---|---:|---:|---|
| départ | 33 | 33 | |
| dim. 22/11 | 27,5 | 21 | SV-03, SV-04, CA-02, CA-03, CA-04 |
| lun. 23/11 | 22 | 16,5 | CA-05, LL-01 |
| mar. 24/11 | 16,5 | 16 | GP-05 |
| mer. 25/11 | 11 | 10,5 | LL-02, DB-01 ; SV-05 retirée (abandon) |
| jeu. 26/11 | 5,5 | 10,5 | |
| ven. 27/11 | 0 | 10,5 | |
| sam. 28/11 | 0 | 3,5 | DO-01, DO-02, DO-03 |
| dim. 29/11 | 0 | 0 (prévu) | DO-04, GP-06 (prévu) |

**Lecture des écarts :**
1. **Dimanche 22/11, la plus forte baisse (12 h)** : cinq tâches du sprint 2 tirées en avance pendant la journée complète de rattrapage prévue par D-45 (modèles ML et chaîne causale), à partir de consignes testées d'avance.
2. **Lundi 23 et mardi 24/11, en avance sur la ligne idéale** : CA-05 et LL-01 terminées le 23/11. Le 24/11, LL-02 occupe la journée sans se terminer : deux versions du prompt, deux notations de 20 fiches et des refus de l'API Gemini.
3. **Mercredi 25/11** : LL-02 et DB-01 terminées. Au gel des fonctionnalités, SV-05 (Could) sort du périmètre (−1,5 h), comme le prévoyait l'ordre de coupe. Le réel rejoint la ligne idéale (10,5 h contre 11).
4. **Jeudi 26 et vendredi 27/11, ligne plate** : imprévus, aucun travail, sauf la replanification du 27/11 au soir. À la fin prévue du sprint, il reste 10,5 h, soit les cinq tâches de documentation et de gestion de projet.
5. **Samedi 28/11** : DO-01, DO-02 et DO-03 terminées le même jour (7 h d'estimation).
6. **Dimanche 29/11 (prévu)** : DO-04 et GP-06, relecture R04, dépôt final avant 15 h.

**Leçon** : la ligne idéale ne gardait aucune marge, et la rédaction était placée en fin de sprint. Quand les imprévus sont arrivés, c'est elle qui a pris tout le retard.

## 5. Rétrospective (gabarit de l'annexe C)

| À garder | À arrêter | À commencer | Actions (échéance) |
|---|---|---|---|
| Une consigne testée par un prototype avant chaque exécution : chaque chiffre est retrouvé à l'exécution. | Placer la rédaction en fin de sprint (DO-02 prévu dès le 24/11, terminé le 28/11). | Garder une marge d'au moins une demi-journée dans le planning. | Heures réelles du 28 et du 29/11 notées le soir (Saliou). |
| Le gel des fonctionnalités et l'ordre de coupe décidés d'avance : SV-05 abandonnée sans toucher aux Must. | Ne pas noter les heures le soir (action du sprint 1 non tenue). | Vérifier les limites de format (nombre de pages) dès le premier brouillon. | Temps réel reporté sur chaque carte du Kanban, puis export (29/11 matin). |
| Les contrôles automatiques avant de valider un résultat : nombres des fiches LLM, pages et lien des PDF, test sur un clone neuf. | | Noter le temps passé sur la carte Kanban au moment de la passer à Terminé. | Relecture R04 et dépôt final avant 15 h (29/11). |
| La relecture de sécurité (RV03) avant le premier appel à une API externe. | | Prévoir, pour toute dépendance à un service externe, un temps de reprise dans l'estimation. | Répétition chronométrée de la soutenance (29/11 au soir). |

**Autres remarques de Saliou** : _à compléter._
