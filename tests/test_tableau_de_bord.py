"""Tests du tableau de bord (DB-01), sans réseau ni clé d'API.

Rôle du module : tester src/tableau_de_bord.py sur de petites tables inventées, vérifier
des invariants sur les fichiers produits par run_all.py, et démarrer app/app.py avec
l'outil de test de Streamlit (chaque page, semaines 8 et 4).

Tâches couvertes : DB-01.
"""

import io

import numpy as np
import pandas as pd
import pytest

from src import config
from src import tableau_de_bord as tb


# ---------------------------------------------------------------------------
# Petites tables inventées
# ---------------------------------------------------------------------------

def donnees_inventees():
    """4 étudiants de 2025 (A à D) et 1 de 2024 (Z) ; courbes Cox et scores hebdomadaires simples."""
    base = pd.DataFrame({
        "id_etudiant": ["A", "B", "C", "D", "Z"],
        "cohorte": [2025, 2025, 2025, 2025, 2024],
        "T": [30, 8, 12, 30, 30],
        "semaine_debut_tutorat": pd.array([pd.NA, pd.NA, 3, 10, pd.NA], dtype="Int64"),
        "statut_tutorat": ["non_tutore", "non_tutore", "tutore", "tutore", "non_tutore"],
        "age": [19, 20, 28, 21, 22], "note_bac": [12.0, 11.0, 10.5, 14.0, 13.0],
        "distance_campus_km": [5.0, 12.0, 130.0, 8.0, 3.0], "boursier": ["Oui", "Non", "Non", "Oui", "Non"],
        "emploi_parallele": ["Non", "Oui", "Oui", "Non", "Non"],
        "filiere": ["Droit", "Gestion", "Droit", "Informatique", "Droit"],
        "genre": ["F", "M", "F", "M", "F"], "region_origine": ["Dakar", "Thiès", "Kolda", "Dakar", "Dakar"],
    })
    # Survie Cox : S(8) et S(30) choisies pour que les risques soient faciles à vérifier.
    s8 = {"A": 0.9, "B": 0.8, "C": 0.5, "D": 0.8}
    s30 = {"A": 0.81, "B": 0.4, "C": 0.25, "D": 0.6}
    lignes = []
    for i in s8:
        for semaine in range(1, config.N_SEMAINES + 1):
            survie = 1.0 if semaine < 8 else (s8[i] if semaine < config.N_SEMAINES else s30[i])
            lignes.append({"id_etudiant": i, "semaine": semaine, "survie_cox": survie})
    predictions = pd.DataFrame(lignes)
    scores = pd.DataFrame({"id_etudiant": ["A", "C", "D", "A", "C", "D"], "semaine": [8, 8, 8, 9, 9, 9],
                           "risque_hebdomadaire": [0.5, 0.5, 0.5, 0.01, 0.03, 0.02]})
    return {"base": base, "predictions": predictions, "scores_hebdomadaires": scores, "hr": None,
            "fiches": [{"id_etudiant": "C", "statut": config.STATUT_FICHE_A_REVOIR}]}


@pytest.fixture
def sans_facteurs(monkeypatch):
    """Les facteurs demandent le Cox complet : remplacés ici par un seul facteur fixe (les vrais
    facteurs sont testés sur les fichiers produits)."""
    facteur = [{"facteur": "âge", "valeur_etudiant": "20 ans", "reference_promotion": "-", "multiplicateur": 1.5}]
    monkeypatch.setattr(tb, "facteurs_de_la_semaine", lambda base, population, hr: [facteur] * len(population))


def test_table_a_risque(sans_facteurs):
    table = tb.table_a_risque(donnees_inventees(), 8)
    # B (T = 8) n'est plus suivi après la semaine 8 ; Z est de 2024.
    assert table["id_etudiant"].tolist() == ["C", "D", "A"]
    # Risque 1 − S(30) / S(8) : C 1 − 0,25 / 0,5 = 50 % ; D 25 % ; A 10 %.
    assert table["risque_cox_pct"].tolist() == pytest.approx([50.0, 25.0, 10.0])
    # Risque de la semaine suivante pris à la semaine 9, pas à la semaine 8.
    assert table["risque_semaine_suivante_pct"].tolist() == pytest.approx([3.0, 2.0, 1.0])
    # Tutorat connu à la semaine 8 seulement : D commence en semaine 10.
    assert table["tutorat"].tolist() == ["en cours depuis la semaine 3", "aucun", "aucun"]
    assert table["fiche"].tolist() == [config.STATUT_FICHE_A_REVOIR, "", ""]
    assert table["facteurs"].eq("âge ×1,5").all()
    assert tb.table_a_risque(donnees_inventees(), 7)["fiche"].eq("").all()


def test_tri_a_egalite_par_identifiant(sans_facteurs):
    donnees = donnees_inventees()
    predictions = donnees["predictions"]
    predictions.loc[(predictions["id_etudiant"] == "D") & (predictions["semaine"] == 30), "survie_cox"] = 0.4
    donnees["fiches"] = []
    table = tb.table_a_risque(donnees, 8)
    assert table["id_etudiant"].tolist() == ["C", "D", "A"]  # C et D à 50 % : ordre alphabétique
    donnees["predictions"] = predictions.replace({"id_etudiant": {"C": "E"}})
    donnees["base"] = donnees["base"].replace({"id_etudiant": {"C": "E"}})
    assert tb.table_a_risque(donnees, 8)["id_etudiant"].tolist()[:2] == ["D", "E"]


def test_fiche_llm_absente():
    donnees = donnees_inventees()
    assert tb.fiche_llm(donnees, "A") is None
    assert tb.fiche_llm(donnees, "C")["statut"] == config.STATUT_FICHE_A_REVOIR


def test_profil_sans_genre_ni_region():
    profil = tb.profil(donnees_inventees(), "C")
    assert list(profil) == config.COLONNES_PROFIL_TABLEAU
    assert "genre" not in profil and "region_origine" not in profil
    assert profil["age"] == 28 and profil["filiere"] == "Droit"


def test_courbe_individuelle_et_moyenne():
    courbe = tb.courbe_individuelle(donnees_inventees(), "C")
    assert courbe["semaine"].tolist() == list(range(1, config.N_SEMAINES + 1))
    derniere = courbe.iloc[-1]
    assert derniere["survie_etudiant"] == pytest.approx(0.25)
    assert derniere["survie_moyenne_cohorte"] == pytest.approx(np.mean([0.81, 0.4, 0.25, 0.6]))
    assert courbe.loc[courbe["semaine"] == 8, "survie_moyenne_cohorte"].item() == pytest.approx(0.75)


def test_semaines_recentes():
    assert tb.semaines_recentes(1) == [1]
    assert tb.semaines_recentes(8) == [7, 8]


def test_texte_facteurs_et_tutorat():
    facteurs = [{"facteur": "âge", "multiplicateur": 2.1}, {"facteur": "emploi en parallèle des études",
                                                            "multiplicateur": 1.6}]
    assert tb.texte_facteurs(facteurs) == "âge ×2,1 ; emploi ×1,6"
    assert tb.texte_tutorat({"statut": "en cours", "semaine_debut": 5}) == "en cours depuis la semaine 5"
    assert tb.texte_tutorat({"statut": "aucun"}) == "aucun"


def test_texte_tutorat_court():
    assert tb.texte_tutorat_court({"statut": "en cours", "semaine_debut": 5}) == "en cours"
    assert tb.texte_tutorat_court({"statut": "aucun"}) == "aucun"
    assert tb.texte_tutorat_court({"statut": "signalé, semaine de début inconnue"}) == "signalé"
    assert tb.statut_tutorat_etudiant(donnees_inventees(), "C", 8) == {"statut": "en cours", "semaine_debut": 3}
    assert tb.statut_tutorat_etudiant(donnees_inventees(), "D", 8) == {"statut": "aucun"}


def test_resume_effet_meme_sens():
    effet = pd.DataFrame({"mesure": ["difference_risque", "hr"], "estimation": [-0.07, 0.6],
                          "ic_bas": [-0.1, 0.5], "ic_haut": [-0.04, 0.76]})
    lignes = {c: [0] * 3 for c in tb.COLONNES_VARIANTES}
    lignes["analyse"] = ["analyse principale", "variante 1", "variante 2"]
    lignes["difference_risque"] = [-0.07, -0.05, -0.02]
    resume = tb.resume_effet({"effet": effet, "sensibilite": pd.DataFrame(lignes)})
    assert resume["mesures"]["hr"] == (0.6, 0.5, 0.76)
    assert resume["variantes"]["analyse"].tolist() == ["variante 1", "variante 2"] and resume["meme_sens"]
    lignes["difference_risque"] = [-0.07, -0.05, 0.01]
    assert not tb.resume_effet({"effet": effet, "sensibilite": pd.DataFrame(lignes)})["meme_sens"]


# ---------------------------------------------------------------------------
# DB-02 : filtre par filière
# ---------------------------------------------------------------------------

def test_ajouter_filiere_et_non_renseignee():
    base = donnees_inventees()["base"]
    base.loc[base["id_etudiant"] == "D", "filiere"] = np.nan
    table = pd.DataFrame({"id_etudiant": ["C", "D", "A"], "risque_cox_pct": [50.0, 25.0, 10.0]})
    resultat = tb.ajouter_filiere(table, base)
    assert resultat["id_etudiant"].tolist() == ["C", "D", "A"]  # ordre inchangé
    assert resultat["filiere"].tolist() == ["Droit", config.FILIERE_NON_RENSEIGNEE, "Droit"]
    assert "filiere" not in table.columns  # la table d'origine n'est pas modifiée


def test_filtrer_filieres():
    table = pd.DataFrame({"id_etudiant": ["C", "D", "A"], "risque_cox_pct": [50.0, 25.0, 10.0],
                          "filiere": ["Droit", "Informatique", "Droit"]})
    droit = tb.filtrer_filieres(table, ["Droit"])
    assert droit["id_etudiant"].tolist() == ["C", "A"]
    assert droit["risque_cox_pct"].tolist() == [50.0, 10.0]  # le filtre ne change aucun risque
    assert tb.filtrer_filieres(table, []).equals(table)  # sélection vide = toutes
    assert tb.filtrer_filieres(table, None).equals(table)
    assert tb.filtrer_filieres(table, ["Gestion"]).empty


# ---------------------------------------------------------------------------
# DB-02 : vue d'ensemble
# ---------------------------------------------------------------------------

def table_filieres():
    return pd.DataFrame({
        "id_etudiant": ["A", "B", "C", "D", "E"],
        "risque_cox_pct": [70.0, 45.0, 45.0, 20.0, 10.0],
        "risque_semaine_suivante_pct": [3.0, 2.0, 1.0, 0.5, 0.2],
        "tutorat": ["aucun", "en cours depuis la semaine 3", "aucun", "aucun", "aucun"],
        "filiere": ["Droit", "Gestion", "Droit", "Droit", "Gestion"],
    })


def test_resume_vue_ensemble():
    resume = tb.resume_vue_ensemble(table_filieres(), 40)
    assert resume["suivis"] == 5 and resume["signales"] == 3
    assert resume["part_signales"] == pytest.approx(60.0)
    assert resume["risque_moyen_pct"] == pytest.approx(38.0)
    assert resume["signales_sans_tutorat"] == 2
    vide = tb.resume_vue_ensemble(table_filieres().iloc[0:0], 40)
    assert vide["suivis"] == 0 and vide["part_signales"] is None and vide["risque_moyen_pct"] is None


def test_signales_par_filiere():
    resultat = tb.signales_par_filiere(table_filieres(), 40)
    assert resultat["filiere"].tolist() == ["Droit", "Gestion"]  # tri par part décroissante
    assert resultat["suivis"].tolist() == [3, 2] and resultat["signales"].tolist() == [2, 1]
    assert resultat["part"].tolist() == pytest.approx([200 / 3, 50.0])


def test_export_csv():
    table = table_filieres()
    table["facteurs"] = ["âge ×2,1 ; emploi ×1,6", "", "distance ×1,5", "", ""]
    table["fiche"] = ["validée", "", "", "", ""]
    table["genre"] = "F"
    table["region_origine"] = "Dakar"
    octets = tb.export_csv(table.iloc[:3])
    assert octets.startswith(b"\xef\xbb\xbf")  # BOM : Excel lit les accents
    relu = pd.read_csv(io.BytesIO(octets), sep=";", decimal=",", encoding="utf-8-sig")
    assert list(relu.columns) == list(config.COLONNES_CSV_EXPORT.values())
    assert "genre" not in octets.decode("utf-8-sig") and "Dakar" not in octets.decode("utf-8-sig")
    assert len(relu) == 3
    assert relu["risque Cox (%)"].tolist() == pytest.approx([70.0, 45.0, 45.0])
    assert relu["facteurs associés"].iloc[0] == "âge ×2,1 ; emploi ×1,6"  # reste dans sa colonne
    premiere = octets.decode("utf-8-sig").splitlines()[1]
    assert premiere.startswith("A;Droit;70,00;3,00;")  # « ; » et virgule décimale
    assert tb.nom_fichier_export(8, 40) == "horizon_etudiants_a_risque_semaine8_seuil40.csv"


def test_courbe_moyenne_filiere():
    donnees = donnees_inventees()
    # Droit en cohorte 2025 : A et C (Z est de 2024) ; S(8) = 0,9 et 0,5 ; S(30) = 0,81 et 0,25.
    droit = tb.courbe_moyenne_filiere(donnees, "Droit")
    assert droit.loc[8] == pytest.approx((0.9 + 0.5) / 2)
    assert droit.loc[config.N_SEMAINES] == pytest.approx((0.81 + 0.25) / 2)
    assert droit.between(0, 1).all() and droit.is_monotonic_decreasing
    courbe = tb.courbe_individuelle(donnees, "C")
    assert courbe["survie_moyenne_filiere"].tolist() == pytest.approx(droit.tolist())
    assert tb.courbe_moyenne_filiere(donnees, "Communication").empty
    donnees["base"].loc[donnees["base"]["id_etudiant"] == "B", "filiere"] = np.nan
    assert tb.courbe_individuelle(donnees, "B")["survie_moyenne_filiere"].isna().all()


def test_rechercher_etudiant_les_4_cas():
    donnees = donnees_inventees()
    assert tb.normaliser_identifiant(" c ") == "C"
    statut, ligne = tb.rechercher_etudiant(donnees, " a", 8)  # 2025, T = 30
    assert statut == config.RECHERCHE_TROUVE and ligne["id_etudiant"] == "A"
    assert tb.rechercher_etudiant(donnees, "z", 8)[0] == config.RECHERCHE_COHORTE_ENTRAINEMENT  # cohorte 2024
    statut, ligne = tb.rechercher_etudiant(donnees, "B", 8)  # 2025, T = 8 : plus suivi après la semaine 8
    assert statut == config.RECHERCHE_SORTI and ligne["id_etudiant"] == "B"
    assert tb.rechercher_etudiant(donnees, "B", 7)[0] == config.RECHERCHE_TROUVE
    assert tb.rechercher_etudiant(donnees, "HZ00000", 8) == (config.RECHERCHE_INCONNU, None)


def test_plus_a_risque():
    top = tb.plus_a_risque(table_filieres(), 3)
    assert top["id_etudiant"].tolist() == ["A", "B", "C"]  # B et C à égalité : par identifiant
    assert len(tb.plus_a_risque(table_filieres())) == 5  # moins de lignes que la taille du top


# ---------------------------------------------------------------------------
# Invariants sur les fichiers produits par run_all.py
# ---------------------------------------------------------------------------

def fichiers_presents():
    return (config.FICHIER_BASE_SURVIE.exists() and config.FICHIER_PERIODE_PERSONNE.exists()
            and all((config.DOSSIER_RESULTATS / nom).exists() for nom in tb.FICHIERS_RESULTATS.values()))


@pytest.fixture(scope="module")
def donnees_reelles():
    if not fichiers_presents():
        pytest.skip("résultats absents : lancer python run_all.py")
    return tb.charger_donnees()


def test_semaine_8_seuil_40_les_54_etudiants_des_fiches(donnees_reelles):
    table = tb.table_a_risque(donnees_reelles, config.SEMAINE_FICHES)
    retenus = table[table["risque_cox_pct"] >= config.SEUIL_DEFAUT_TABLEAU_PCT]
    assert len(retenus) == 54
    if donnees_reelles["fiches"]:
        assert set(retenus["id_etudiant"]) == {f["id_etudiant"] for f in donnees_reelles["fiches"]}
        assert retenus["fiche"].ne("").all() and table.loc[~table.index.isin(retenus.index), "fiche"].eq("").all()


def test_tables_de_chaque_semaine(donnees_reelles):
    for semaine in range(config.SEMAINE_MIN_TABLEAU, config.SEMAINE_MAX_TABLEAU + 1):
        table = tb.table_a_risque(donnees_reelles, semaine)
        assert len(table) > 0, semaine
        for colonne in ("risque_cox_pct", "risque_semaine_suivante_pct"):
            assert table[colonne].between(0, 100).all(), (semaine, colonne)
        textes = " ".join(table["facteurs"])
        assert "genre" not in textes and "région" not in textes, semaine


@pytest.fixture(scope="module")
def table_semaine_8(donnees_reelles):
    return tb.ajouter_filiere(tb.table_a_risque(donnees_reelles, config.SEMAINE_FICHES), donnees_reelles["base"])


def test_chiffres_de_reference_vue_ensemble(table_semaine_8):
    seuil = config.SEUIL_DEFAUT_TABLEAU_PCT
    resume = tb.resume_vue_ensemble(table_semaine_8, seuil)
    assert resume["suivis"] == 2177 and resume["signales"] == 54 and resume["signales_sans_tutorat"] == 37
    assert round(resume["risque_moyen_pct"], 1) == 17.8
    par_filiere = tb.signales_par_filiere(table_semaine_8, seuil).set_index("filiere")
    assert par_filiere["signales"].to_dict() == {"Informatique": 24, "Droit": 11, "Gestion": 10,
                                                 "Génie civil": 7, "Communication": 2}
    assert par_filiere["suivis"].to_dict() == {"Informatique": 616, "Droit": 363, "Gestion": 568,
                                               "Génie civil": 302, "Communication": 328}
    assert par_filiere["signales"].sum() == 54
    assert set(table_semaine_8["filiere"]) <= set(config.ORDRE_FILIERES_TABLEAU)
    top = tb.plus_a_risque(table_semaine_8)
    assert len(top) == config.TAILLE_TOP_TABLEAU and top.iloc[0]["id_etudiant"] == "HZ26904"
    assert round(top.iloc[0]["risque_cox_pct"], 1) == 71.0


def test_export_csv_semaine_8(table_semaine_8):
    signales = tb.signales(table_semaine_8, config.SEUIL_DEFAUT_TABLEAU_PCT)
    relu = pd.read_csv(io.BytesIO(tb.export_csv(signales)), sep=";", decimal=",", encoding="utf-8-sig")
    assert len(relu) == 54 and relu["identifiant"].iloc[0] == "HZ26904"
    assert list(relu.columns) == list(config.COLONNES_CSV_EXPORT.values())


def test_courbes_de_filiere_reelles(donnees_reelles):
    for filiere in config.ORDRE_FILIERES_TABLEAU:
        courbe = tb.courbe_moyenne_filiere(donnees_reelles, filiere)
        assert courbe.index.tolist() == list(range(1, config.N_SEMAINES + 1)), filiere
        assert courbe.between(0, 1).all() and courbe.is_monotonic_decreasing, filiere


def test_recherche_semaine_8_donnees_reelles(donnees_reelles):
    semaine = config.SEMAINE_FICHES
    assert tb.rechercher_etudiant(donnees_reelles, "hz26904", semaine)[0] == config.RECHERCHE_TROUVE
    assert tb.rechercher_etudiant(donnees_reelles, "HZ15685", semaine)[0] == config.RECHERCHE_COHORTE_ENTRAINEMENT
    assert tb.rechercher_etudiant(donnees_reelles, "HZ48273", semaine)[0] == config.RECHERCHE_SORTI


def test_filtre_ne_change_aucun_risque(table_semaine_8):
    filtree = tb.filtrer_filieres(table_semaine_8, ["Informatique", "Droit"])
    assert len(filtree) == 616 + 363
    reference = table_semaine_8.set_index("id_etudiant")["risque_cox_pct"]
    assert (filtree.set_index("id_etudiant")["risque_cox_pct"] == reference.loc[filtree["id_etudiant"]]).all()


# ---------------------------------------------------------------------------
# Démarrage de l'application (outil de test de Streamlit, sans navigateur)
# ---------------------------------------------------------------------------

PAGES = ["Étudiants à risque", "Fiche étudiant", "Effet du tutorat", "À propos"]
# Titre affiché de chaque page : le nom de la page, sauf pour l'effet, posé en question (C21).
TITRES = {page: page for page in PAGES} | {"Effet du tutorat": config.TITRE_PAGE_EFFET}


@pytest.mark.parametrize("semaine", [config.SEMAINE_FICHES, 4])
def test_application_chaque_page(donnees_reelles, semaine):
    from streamlit.testing.v1 import AppTest

    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    assert not application.exception
    application.sidebar.slider(key="semaine").set_value(semaine).run()
    for page in PAGES:
        application.sidebar.radio(key="page").set_value(page).run()
        assert not application.exception, (page, semaine, application.exception)
        assert application.title[0].value == TITRES[page]


def test_application_vue_ensemble_par_defaut_et_filtre(donnees_reelles):
    from streamlit.testing.v1 import AppTest

    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    assert not application.exception
    assert application.title[0].value == config.PAGE_VUE_ENSEMBLE  # première page, ouverte par défaut
    valeurs = [m.value for m in application.metric]
    assert valeurs[0] == "2 177" and valeurs[1] == "54" and valeurs[3] == "37"
    assert "2,5\u00a0% des suivis" in [c.value for c in application.caption]
    application.sidebar.multiselect(key="filieres").set_value(["Informatique"]).run()
    assert not application.exception
    assert [m.value for m in application.metric][0] == "616"
    assert any("filières : Informatique" in c.value for c in application.caption)
    application.sidebar.multiselect(key="filieres").set_value([]).run()  # vide = toutes
    assert [m.value for m in application.metric][0] == "2 177"


def test_application_les_5_pages_par_defaut(donnees_reelles):
    from streamlit.testing.v1 import AppTest

    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    assert not application.exception
    for page in [config.PAGE_VUE_ENSEMBLE] + PAGES:
        application.sidebar.radio(key="page").set_value(page).run()
        assert not application.exception, page
        assert application.title[0].value == TITRES.get(page, page)
    application.sidebar.radio(key="page").set_value("Effet du tutorat").run()
    assert "Le filtre par filière ne s'applique pas ici" in " ".join(c.value for c in application.caption)


def test_application_recherche_par_identifiant(donnees_reelles):
    from streamlit.testing.v1 import AppTest

    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    application.sidebar.radio(key="page").set_value("Fiche étudiant").run()
    # Étudiant sous le seuil et hors du filtre : trouvé quand même, avec une remarque.
    application.sidebar.multiselect(key="filieres").set_value(["Droit"]).run()
    table = tb.ajouter_filiere(tb.table_a_risque(donnees_reelles, config.SEMAINE_FICHES), donnees_reelles["base"])
    cible = table[(table["filiere"] == "Gestion") & (table["risque_cox_pct"] < 40)].iloc[0]
    application.text_input(key="recherche").set_value(cible["id_etudiant"].lower()).run()
    assert not application.exception
    legendes = " ".join(c.value for c in application.caption)
    assert "sous le seuil" in legendes and "n'est pas dans le filtre" in legendes
    # Espace insécable avant « % », comme dans tout le tableau de bord.
    assert application.metric[0].value == f"{cible['risque_cox_pct']:.1f} %".replace(".", ",")
    for texte, debut in [("HZ15685", "HZ15685 appartient à la cohorte 2024"),
                         ("HZ48273", "HZ48273 n'est plus suivi après la semaine 8"),
                         ("HZ00000", "Identifiant inconnu.")]:
        application.text_input(key="recherche").set_value(texte).run()
        assert not application.exception
        assert application.warning[0].value.startswith(debut)


def test_fiche_etudiant_legende_tutorat_complete(donnees_reelles):
    from streamlit.testing.v1 import AppTest

    semaine, seuil = config.SEMAINE_FICHES, config.SEUIL_DEFAUT_TABLEAU_PCT
    table = tb.table_a_risque(donnees_reelles, semaine)
    signales = table[table["risque_cox_pct"] >= seuil]
    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    application.sidebar.radio(key="page").set_value("Fiche étudiant").run()
    # Un étudiant en tutorat et un sans tutorat : texte court dans la métrique, complet dans la légende.
    for prefixe in ("en cours", "aucun"):
        ligne = signales[signales["tutorat"].str.startswith(prefixe)].iloc[0]
        application.selectbox(key=f"etudiant_{semaine}_{seuil}").set_value(ligne["id_etudiant"]).run()
        assert not application.exception
        legendes = [c.value for c in application.caption]
        if ligne["tutorat"] == prefixe:
            assert f"Tutorat : {ligne['tutorat']}." not in legendes  # pas de ligne en double
        else:
            assert f"Tutorat : {ligne['tutorat']}." in legendes
        assert application.metric[2].value == prefixe


# ---------------------------------------------------------------------------
# DB-03 : design, page de l'effet en deux niveaux, vagues de risque
# ---------------------------------------------------------------------------

def test_vagues_de_risque_petit_exemple():
    donnees = donnees_inventees()
    # Scores à la semaine 9 seulement : A 1 %, C 3 %, D 2 % (B est sorti en semaine 8).
    vagues = tb.vagues_de_risque(donnees)
    assert vagues["semaine"].tolist() == list(range(2, config.N_SEMAINES + 1))
    assert vagues.set_index("semaine").loc[9, "risque_moyen_pct"] == pytest.approx(2.0)
    droit = tb.vagues_de_risque(donnees, ["Droit"]).set_index("semaine")  # A et C
    assert droit.loc[9, "risque_moyen_pct"] == pytest.approx(2.0)
    informatique = tb.vagues_de_risque(donnees, ["Informatique"]).set_index("semaine")  # D seul
    assert informatique.loc[9, "risque_moyen_pct"] == pytest.approx(2.0)
    gestion = tb.vagues_de_risque(donnees, ["Gestion"]).set_index("semaine")  # B, plus suivi après 8
    assert np.isnan(gestion.loc[9, "risque_moyen_pct"])
    assert tb.pic_vagues(pd.DataFrame({"semaine": [2, 3, 4], "risque_moyen_pct": [1.0, 2.5, 0.5]})) == (3, 2.5)


def test_nombre_a_tutorer_et_reponse():
    assert tb.nombre_a_tutorer(-0.069459) == 14
    assert tb.nombre_a_tutorer(0.04) == 25
    assert tb.nombre_a_tutorer(0) is None
    assert tb.reponse_effet(-0.096, -0.040) == config.REPONSE_EFFET_OUI
    assert tb.reponse_effet(-0.05, 0.01) == config.REPONSE_EFFET_PRUDENTE
    assert tb.reponse_effet(0.01, 0.05) == config.REPONSE_EFFET_PRUDENTE


def test_etiquette_tutorat():
    assert tb.etiquette_tutorat("en cours depuis la semaine 5") == ("en cours · semaine 5", "bleu")
    assert tb.etiquette_tutorat("aucun") == ("aucun", "neutre")
    assert tb.etiquette_tutorat("signalé, semaine de début inconnue")[1] == "neutre"


def test_resume_fiabilite_petit_exemple():
    effet = pd.DataFrame({"mesure": ["difference_risque", "hr", "e_value"], "estimation": [-0.07, 0.6, 2.4],
                          "ic_bas": [-0.1, 0.5, None], "ic_haut": [-0.04, 0.76, None]})
    lignes = {c: [0] * 3 for c in tb.COLONNES_VARIANTES}
    lignes["analyse"] = ["analyse principale", "variante 1", "variante 2"]
    lignes["difference_risque"] = [-0.07, -0.05, -0.071]
    lignes["smd_max"], lignes["critere_atteint"] = [0.06, 0.12, 0.05], [True, False, True]
    hr = pd.DataFrame({"variable": ["age", config.VARIABLE_HR_EMPLOI], "HR": [1.1, 1.7]})
    fiabilite = tb.resume_fiabilite({"effet": effet, "sensibilite": pd.DataFrame(lignes), "hr": hr})
    assert fiabilite["smd_max"] == pytest.approx(0.06) and fiabilite["critere_atteint"]
    assert fiabilite["nb_variantes"] == 2 and fiabilite["meme_sens"]
    assert fiabilite["variante_min"] == pytest.approx(-5.0) and fiabilite["variante_max"] == pytest.approx(-7.1)
    assert fiabilite["e_value"] == pytest.approx(2.4) and fiabilite["hr_emploi"] == pytest.approx(1.7)


def test_vagues_et_effet_donnees_reelles(donnees_reelles):
    vagues = tb.vagues_de_risque(donnees_reelles).set_index("semaine")["risque_moyen_pct"].round(2)
    assert (vagues.loc[6], vagues.loc[9], vagues.loc[16], vagues.loc[30]) == (2.49, 1.10, 2.75, 0.27)
    semaine_pic, risque_pic = tb.pic_vagues(tb.vagues_de_risque(donnees_reelles))
    assert semaine_pic == 16 and round(risque_pic, 2) == 2.75
    assert tb.semaines_critiques(donnees_reelles["base"]) == [4, 5, 6, 7, 15, 16]
    diff = tb.resume_effet(donnees_reelles)["mesures"]["difference_risque"]
    assert tb.nombre_a_tutorer(diff[0]) == 14
    assert tb.reponse_effet(diff[1], diff[2]) == config.REPONSE_EFFET_OUI
    fiabilite = tb.resume_fiabilite(donnees_reelles)
    assert round(fiabilite["smd_max"], 3) == 0.060 and fiabilite["nb_variantes"] == 6 and fiabilite["meme_sens"]
    assert (round(fiabilite["variante_min"], 1), round(fiabilite["variante_max"], 1)) == (-4.7, -7.1)
    assert round(fiabilite["e_value"], 2) == 2.44 and round(fiabilite["hr_emploi"], 2) == 1.72


def test_application_effet_deux_niveaux(donnees_reelles):
    from streamlit.testing.v1 import AppTest

    application = AppTest.from_file(str(config.RACINE / "app" / "app.py"), default_timeout=120)
    application.run()
    application.sidebar.radio(key="page").set_value("Effet du tutorat").run()
    assert not application.exception
    assert application.title[0].value == config.TITRE_PAGE_EFFET
    assert [volet.label for volet in application.expander] == ["Détails techniques"]
    assert len(application.expander[0].metric) == 4  # les 4 mesures techniques, rangées dans le volet
