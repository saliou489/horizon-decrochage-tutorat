"""Logique du tableau de bord (app/app.py), sans Streamlit : testable avec pytest.

Rôle du module : relire les résultats de run_all.py et le cache des fiches, puis préparer
ce que le tableau de bord affiche : la table des étudiants à risque d'une semaine L, la
courbe de survie d'un étudiant, son profil (sans genre ni région), son activité récente,
sa fiche LLM et le résumé de l'effet du tutorat. Aucun modèle n'est recalculé et l'API du
LLM n'est jamais appelée (D-68) : les fonctions de src/llm.py sont seulement réutilisées,
pour que les facteurs soient calculés exactement comme dans les fiches (D-66).

Tâches couvertes : DB-01, DB-02, DB-03.
"""

import pandas as pd

from src import config, eda, llm, survie

# Fichiers de data/processed/resultats/ relus par le tableau de bord (clé -> nom du fichier).
FICHIERS_RESULTATS = {
    "predictions": "ml_predictions_2025.csv",
    "scores_hebdomadaires": "ml_scores_hebdomadaires_2025.csv",
    "hr": "ml_hr_cox_2024.csv",
    "mesures": "ml_mesures_rentree.csv",
    "effet": "ca_effet_principal.csv",
    "courbes_ponderees": "ca_courbes_ponderees.csv",
    "sensibilite": "ca_sensibilite.csv",
}
COLONNES_TABLE = ["id_etudiant", "risque_cox_pct", "risque_semaine_suivante_pct", "facteurs", "tutorat", "fiche"]
# Colonnes de la table des variantes (CA-05) gardées pour l'affichage.
COLONNES_VARIANTES = ["analyse", "etudiants", "tutores", "smd_max", "critere_atteint", "tirages",
                      "difference_risque", "difference_risque_ic_bas", "difference_risque_ic_haut",
                      "hr", "hr_ic_bas", "hr_ic_haut"]


# ===========================================================================
# 1. Chargement
# ===========================================================================

def charger_donnees():
    """Toutes les tables utiles au tableau de bord, lues une fois.

    Sortie : dictionnaire avec "base" (base_survie), "periode" (table période-personne),
    une clé par fichier de FICHIERS_RESULTATS, et "fiches" (liste vide sans cache).
    """
    base, periode = eda.lire_bases()
    donnees = {"base": base, "periode": periode}
    for cle, nom in FICHIERS_RESULTATS.items():
        donnees[cle] = llm.lire_resultat(nom)
    fiches = llm.lire_json(config.FICHIER_FICHES_LLM) if config.FICHIER_FICHES_LLM.exists() else []
    donnees["fiches"] = fiches
    return donnees


# ===========================================================================
# 2. Table des étudiants à risque
# ===========================================================================

def texte_facteurs(facteurs):
    """Texte court des facteurs d'une fiche : « âge ×2,1 ; emploi ×1,6 »."""
    morceaux = []
    for facteur in facteurs:
        variable = llm.VARIABLE_DU_LIBELLE[facteur["facteur"]]
        libelle = config.LIBELLES_COURTS_FACTEURS[variable]
        morceaux.append(f"{libelle} ×{llm.nombre_fr(facteur['multiplicateur'])}")
    return " ; ".join(morceaux)


def texte_tutorat(statut):
    """Statut de tutorat lisible (« en cours depuis la semaine 5 », « aucun »…)."""
    if statut["statut"] == "en cours":
        return f"en cours depuis la semaine {statut['semaine_debut']}"
    return statut["statut"]


def texte_tutorat_court(statut):
    """Statut de tutorat en un ou deux mots (« en cours », « aucun », « signalé ») : une
    métrique Streamlit coupe une valeur longue ; le texte complet va dans une légende."""
    if statut["statut"] == "signalé, semaine de début inconnue":
        return "signalé"
    return statut["statut"]


def statut_tutorat_etudiant(donnees, id_etudiant, semaine):
    """Statut de tutorat de l'étudiant connu à la semaine `semaine` (llm.statut_tutorat)."""
    base = donnees["base"]
    return llm.statut_tutorat(base[base[config.COLONNE_ID] == id_etudiant].iloc[0], semaine)


def facteurs_de_la_semaine(base, population, hr):
    """Facteurs de chaque étudiant de `population`, calculés comme les fiches (contributions
    du Cox, références de cette population, D-66), dans l'ordre des lignes.

    Sortie : une liste par étudiant, de dictionnaires (facteur, valeur_etudiant,
    reference_promotion, multiplicateur), comme dans les entrées des fiches.
    """
    apports = llm.contributions(llm.table_codee_population(base, population), hr)
    references = llm.references_promotion(population)
    return [llm.facteurs_principaux(apports.iloc[i], population.iloc[i], references)
            for i in range(len(population))]


def facteurs_par_etudiant(donnees, semaine):
    """Dictionnaire id_etudiant -> facteurs détaillés, pour la population de `semaine`."""
    population = llm.population_suivie(donnees["base"], semaine)
    facteurs = facteurs_de_la_semaine(donnees["base"], population, donnees["hr"])
    return dict(zip(population[config.COLONNE_ID], facteurs))


def risques_semaine_suivante(scores, ids, semaine):
    """Risque hebdomadaire du gradient boosting à la semaine `semaine + 1` (activité connue
    jusqu'à la semaine choisie), dans l'ordre de `ids` ; NaN si absent."""
    lignes = scores[scores["semaine"] == semaine + 1].set_index(config.COLONNE_ID)["risque_hebdomadaire"]
    return lignes.reindex(list(ids)).to_numpy()


def statuts_fiches(fiches, semaine):
    """Statut de la fiche de chaque étudiant (dictionnaire id -> statut), seulement pour la
    semaine des fiches ; dictionnaire vide sinon."""
    if semaine != config.SEMAINE_FICHES:
        return {}
    return {fiche["id_etudiant"]: fiche["statut"] for fiche in fiches}


def table_a_risque(donnees, semaine):
    """Une ligne par étudiant de 2025 encore suivi après `semaine` (T > semaine).

    Colonnes : id_etudiant, risque_cox_pct (1 − S(30) / S(semaine), en %),
    risque_semaine_suivante_pct (gradient boosting, en %), facteurs (texte), tutorat
    (texte), fiche (statut de la fiche LLM à la semaine des fiches, sinon vide).
    Tri : risque Cox décroissant, puis identifiant. Les nombres restent numériques.
    """
    base = donnees["base"]
    population = llm.population_suivie(base, semaine)
    ids = population[config.COLONNE_ID].tolist()
    fiches = statuts_fiches(donnees["fiches"], semaine)
    table = pd.DataFrame({
        "id_etudiant": ids,
        "risque_cox_pct": 100 * llm.risques_conditionnels(donnees["predictions"], ids, semaine),
        "risque_semaine_suivante_pct": 100 * risques_semaine_suivante(donnees["scores_hebdomadaires"], ids, semaine),
        "facteurs": [texte_facteurs(f) for f in facteurs_de_la_semaine(base, population, donnees["hr"])],
        "tutorat": [texte_tutorat(llm.statut_tutorat(ligne, semaine)) for _, ligne in population.iterrows()],
        "fiche": [fiches.get(i, "") for i in ids],
    })
    table = table.sort_values(["risque_cox_pct", "id_etudiant"], ascending=[False, True])
    return table.reset_index(drop=True)[COLONNES_TABLE]


# ===========================================================================
# 2 bis. Filtre par filière (DB-02, D-70)
# ===========================================================================

def ajouter_filiere(table, base):
    """Table de la semaine avec une colonne « filiere » prise dans la base (une filière
    manquante devient FILIERE_NON_RENSEIGNEE). L'ordre des lignes ne change pas."""
    filieres = base.set_index(config.COLONNE_ID)["filiere"]
    resultat = table.copy()
    resultat["filiere"] = resultat["id_etudiant"].map(filieres).fillna(config.FILIERE_NON_RENSEIGNEE)
    return resultat


def filtrer_filieres(table, filieres):
    """Lignes des filières choisies ; une sélection vide veut dire « toutes les filières ».

    Le filtre choisit seulement les lignes affichées : le risque de chaque étudiant reste
    celui du modèle.
    """
    if not filieres:
        return table
    return table[table["filiere"].isin(filieres)].reset_index(drop=True)


# ===========================================================================
# 2 ter. Vue d'ensemble (DB-02)
# ===========================================================================

def signales(table, seuil):
    """Étudiants dont le risque Cox atteint `seuil` (en %)."""
    return table[table["risque_cox_pct"] >= seuil]


def resume_vue_ensemble(table, seuil):
    """Chiffres clés d'une table (déjà filtrée) pour un seuil en %.

    Sortie : dictionnaire (suivis, signales, part_signales en %, risque_moyen_pct,
    signales_sans_tutorat) ; part et moyenne valent None si la table est vide.
    """
    retenus = signales(table, seuil)
    vide = len(table) == 0
    return {
        "suivis": len(table),
        "signales": len(retenus),
        "part_signales": None if vide else 100 * len(retenus) / len(table),
        "risque_moyen_pct": None if vide else float(table["risque_cox_pct"].mean()),
        "signales_sans_tutorat": int((retenus["tutorat"] == "aucun").sum()),
    }


def signales_par_filiere(table, seuil):
    """Par filière présente dans la table : suivis, signalés et part des signalés (en %).

    Tri par part décroissante, puis par nom de filière.
    """
    groupes = table.assign(signale=table["risque_cox_pct"] >= seuil).groupby("filiere")["signale"]
    resultat = pd.DataFrame({"suivis": groupes.size(), "signales": groupes.sum().astype(int)}).reset_index()
    resultat["part"] = 100 * resultat["signales"] / resultat["suivis"]
    resultat = resultat.sort_values(["part", "filiere"], ascending=[False, True])
    return resultat.reset_index(drop=True)


def export_csv(table):
    """Octets d'un fichier CSV des lignes de `table`, lisible par Excel en français.

    Colonnes de COLONNES_CSV_EXPORT seulement (ni genre ni région), séparateur « ; »,
    virgule décimale, UTF-8 avec BOM ; un texte qui contient « ; » (les facteurs) est mis
    entre guillemets par pandas, pour rester dans sa colonne.
    """
    export = table[list(config.COLONNES_CSV_EXPORT)].rename(columns=config.COLONNES_CSV_EXPORT)
    texte = export.to_csv(sep=config.SEPARATEUR_CSV_EXPORT, decimal=config.DECIMALE_CSV_EXPORT, index=False,
                          float_format=f"%.{config.DECIMALES_CSV_EXPORT}f", lineterminator="\n")
    return texte.encode(config.ENCODAGE_CSV_EXPORT)


def nom_fichier_export(semaine, seuil):
    """Nom du fichier CSV exporté, avec la semaine L et le seuil."""
    return config.NOM_FICHIER_EXPORT.format(semaine=semaine, seuil=seuil)


def etiquette_tutorat(texte):
    """Étiquette courte du tutorat pour un tableau (DB-03) -> (texte, ton).

    « en cours depuis la semaine 5 » -> (« en cours · semaine 5 », "bleu") ; tout autre
    statut (« aucun », « signalé… ») -> (le texte, "neutre").
    """
    debut = "en cours depuis la semaine "
    if texte.startswith(debut):
        return f"en cours · semaine {texte[len(debut):]}", "bleu"
    return texte, "neutre"


def plus_a_risque(table, n=config.TAILLE_TOP_TABLEAU):
    """Les n étudiants au risque Cox le plus élevé (à égalité, par identifiant)."""
    triee = table.sort_values(["risque_cox_pct", "id_etudiant"], ascending=[False, True])
    return triee.head(n).reset_index(drop=True)


# ===========================================================================
# 3. Un étudiant
# ===========================================================================

def courbe_moyenne_filiere(donnees, filiere):
    """Moyenne, semaine par semaine, des courbes Cox des étudiants de la cohorte 2025 de cette
    filière : le même calcul que la courbe de la promotion, sur une partie des étudiants (DB-02).

    Sortie : Series indexée par semaine (vide si aucun étudiant de la filière).
    """
    base = donnees["base"]
    cohorte = base[config.VARIABLE_COHORTE].astype(int)
    ids = base.loc[(cohorte == config.COHORTE_TEST) & (base["filiere"] == filiere), config.COLONNE_ID]
    predictions = donnees["predictions"]
    return predictions[predictions[config.COLONNE_ID].isin(ids)].groupby("semaine")["survie_cox"].mean()


def courbe_individuelle(donnees, id_etudiant):
    """Semaines 1 à 30 : survie Cox de l'étudiant, moyenne des courbes Cox de la cohorte 2025 et
    moyenne des courbes Cox de sa filière (cohorte 2025 ; vide si la filière est manquante).

    Sortie : DataFrame (semaine, survie_etudiant, survie_moyenne_cohorte, survie_moyenne_filiere).
    """
    predictions = donnees["predictions"]
    moyenne = predictions.groupby("semaine")["survie_cox"].mean()
    etudiant = predictions[predictions[config.COLONNE_ID] == id_etudiant].set_index("semaine")["survie_cox"]
    filiere = profil(donnees, id_etudiant)["filiere"]
    moyenne_filiere = courbe_moyenne_filiere(donnees, filiere) if isinstance(filiere, str) else pd.Series(dtype=float)
    semaines = list(range(1, config.N_SEMAINES + 1))
    return pd.DataFrame({"semaine": semaines, "survie_etudiant": etudiant.reindex(semaines).to_numpy(),
                         "survie_moyenne_cohorte": moyenne.reindex(semaines).to_numpy(),
                         "survie_moyenne_filiere": moyenne_filiere.reindex(semaines).to_numpy()})


def profil(donnees, id_etudiant):
    """Profil de rentrée de l'étudiant (COLONNES_PROFIL_TABLEAU) : ni genre ni région (D-68)."""
    base = donnees["base"]
    ligne = base[base[config.COLONNE_ID] == id_etudiant].iloc[0]
    return {colonne: ligne[colonne] for colonne in config.COLONNES_PROFIL_TABLEAU}


def normaliser_identifiant(texte):
    """Identifiant saisi, sans espaces et en majuscules (« hz 26904 » -> « HZ26904 »)."""
    return "".join(texte.split()).upper()


def rechercher_etudiant(donnees, texte, semaine):
    """Cherche un étudiant parmi toute la base, quels que soient le seuil et les filières.

    Sortie : (statut, ligne de la base ou None). Statuts de config : RECHERCHE_TROUVE (cohorte
    2025, encore suivi après `semaine`), RECHERCHE_COHORTE_ENTRAINEMENT (cohorte 2024, qui sert
    à apprendre les modèles), RECHERCHE_SORTI (cohorte 2025, plus suivi après `semaine`),
    RECHERCHE_INCONNU (identifiant absent de la base).
    """
    base = donnees["base"]
    lignes = base[base[config.COLONNE_ID] == normaliser_identifiant(texte)]
    if lignes.empty:
        return config.RECHERCHE_INCONNU, None
    ligne = lignes.iloc[0]
    if int(ligne[config.VARIABLE_COHORTE]) != config.COHORTE_TEST:
        return config.RECHERCHE_COHORTE_ENTRAINEMENT, ligne
    if ligne["T"] <= semaine:
        return config.RECHERCHE_SORTI, ligne
    return config.RECHERCHE_TROUVE, ligne


def semaines_recentes(semaine):
    """Les deux dernières semaines connues à la semaine `semaine` (la semaine 1 seule au début)."""
    return [1] if semaine == 1 else [semaine - 1, semaine]


def activite_semaines(donnees, id_etudiant, semaine):
    """Activité moyenne de l'étudiant et de la population de la semaine, sur semaines_recentes.

    Sortie : (semaines, activité de l'étudiant, activité de la population) ; chaque activité
    est un dictionnaire des champs de llm.CHAMPS_ACTIVITE (None si non renseigné).
    """
    semaines = semaines_recentes(semaine)
    ids = llm.population_suivie(donnees["base"], semaine)[config.COLONNE_ID].tolist()
    par_etudiant, promotion = llm.activite_recente(donnees["periode"], ids, semaines)
    return semaines, par_etudiant.loc[id_etudiant].to_dict(), promotion


def fiche_llm(donnees, id_etudiant):
    """La fiche LLM de l'étudiant dans le cache, ou None s'il n'en a pas."""
    for fiche in donnees["fiches"]:
        if fiche["id_etudiant"] == id_etudiant:
            return fiche
    return None


# ===========================================================================
# 4. Effet du tutorat
# ===========================================================================

def resume_effet(donnees):
    """Mesures de l'effet principal et table des variantes, prêtes à afficher.

    Sortie : dictionnaire avec "mesures" (mesure -> (estimation, ic_bas, ic_haut)),
    "variantes" (DataFrame de COLONNES_VARIANTES, sans la ligne principale) et
    "meme_sens" (vrai si chaque variante a une différence de risque du même signe que
    l'analyse principale).
    """
    effet = donnees["effet"].set_index("mesure")
    mesures = {mesure: (effet.loc[mesure, "estimation"], effet.loc[mesure, "ic_bas"], effet.loc[mesure, "ic_haut"])
               for mesure in effet.index}
    sensibilite = donnees["sensibilite"]
    variantes = sensibilite[sensibilite["analyse"] != "analyse principale"][COLONNES_VARIANTES].reset_index(drop=True)
    signe_principal = mesures["difference_risque"][0] < 0
    meme_sens = bool(((variantes["difference_risque"] < 0) == signe_principal).all())
    return {"mesures": mesures, "variantes": variantes, "meme_sens": meme_sens}


def nombre_a_tutorer(difference_risque):
    """Nombre d'étudiants à tutorer pour éviter un décrochage : arrondi de 1 / |différence de
    risque| (différence en proportion, par exemple −0,069) ; None si la différence est nulle."""
    if difference_risque == 0:
        return None
    return round(1 / abs(difference_risque))


def reponse_effet(ic_bas, ic_haut):
    """Petite ligne de réponse de la page de l'effet, tirée de l'IC à 95 % de la différence de
    risque : « oui » seulement si tout l'intervalle est sous 0 (baisse du risque)."""
    if ic_haut < 0:
        return config.REPONSE_EFFET_OUI
    return config.REPONSE_EFFET_PRUDENTE


def resume_fiabilite(donnees):
    """Chiffres de la carte « Est-ce fiable ? » (DB-03), tous lus dans les résultats.

    Sortie : dictionnaire (smd_max et critere_atteint de l'analyse principale ; nb_variantes,
    variante_min et variante_max en points, meme_sens ; e_value ; hr_emploi du Cox 2024).
    """
    sensibilite = donnees["sensibilite"].set_index("analyse")
    principale = sensibilite.loc["analyse principale"]
    resume = resume_effet(donnees)
    differences = 100 * resume["variantes"]["difference_risque"].dropna()
    hr = donnees["hr"].set_index("variable")["HR"]
    return {
        "smd_max": float(principale["smd_max"]),
        "critere_atteint": bool(principale["critere_atteint"]),
        "nb_variantes": len(differences),
        # Bornes de l'éventail des variantes : la plus faible baisse, puis la plus forte.
        "variante_min": float(differences.max()),
        "variante_max": float(differences.min()),
        "meme_sens": resume["meme_sens"],
        "e_value": float(resume["mesures"]["e_value"][0]),
        "hr_emploi": float(hr.loc[config.VARIABLE_HR_EMPLOI]),
    }


# ===========================================================================
# 5. Vagues de risque au fil de l'année (DB-03, D-72)
# ===========================================================================

def semaines_critiques(base):
    """Semaines critiques de la règle D-47 sur tous les étudiants : risque de la semaine d'au
    moins 1,5 fois le risque moyen (même calcul que le notebook 03 et le rapport)."""
    table, risque_moyen = survie.risque_hebdomadaire(base)
    marquee = survie.marquer_semaines_critiques(table, risque_moyen)
    return marquee.loc[marquee["critique"], "semaine"].astype(int).tolist()


def vagues_de_risque(donnees, filieres=None):
    """Pour chaque semaine prédite L + 1 (de 2 à 30) : moyenne, en %, du risque de décrocher la
    semaine suivante (gradient boosting) des étudiants de 2025 encore suivis après la semaine L,
    dans les filières choisies (liste vide ou None = toutes).

    On ne trace pas le nombre de signalés, qui baisse mécaniquement au fil de l'année (D-72).
    Sortie : DataFrame (semaine, risque_moyen_pct).
    """
    base = donnees["base"]
    if filieres:
        base = base[base["filiere"].fillna(config.FILIERE_NON_RENSEIGNEE).isin(filieres)]
    scores = donnees["scores_hebdomadaires"]
    lignes = []
    for semaine in range(config.SEMAINE_MIN_TABLEAU, config.SEMAINE_MAX_TABLEAU + 1):
        ids = llm.population_suivie(base, semaine)[config.COLONNE_ID]
        risques = scores.loc[(scores["semaine"] == semaine + 1) & scores[config.COLONNE_ID].isin(ids),
                             "risque_hebdomadaire"]
        lignes.append({"semaine": semaine + 1, "risque_moyen_pct": 100 * risques.mean()})
    return pd.DataFrame(lignes)


def pic_vagues(vagues):
    """Semaine prédite et risque moyen (en %) du pic des vagues de risque."""
    ligne = vagues.loc[vagues["risque_moyen_pct"].idxmax()]
    return int(ligne["semaine"]), float(ligne["risque_moyen_pct"])
