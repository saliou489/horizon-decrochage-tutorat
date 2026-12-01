"""Tableau de bord Streamlit du projet Horizon : décrochage et tutorat.

Rôle du module : afficher, pour un conseiller pédagogique, les étudiants de la cohorte
2025 à risque de décrocher à une semaine L choisie, la fiche d'un étudiant (risque, profil,
facteurs, activité, courbe de survie, fiche LLM), l'effet estimé du tutorat, une page
« À propos » et, en premier, une page « Vue d'ensemble » (DB-02). Rien n'est recalculé et
l'API du LLM n'est jamais appelée : la logique est dans src/tableau_de_bord.py, qui relit
les résultats de run_all.py (D-68). Le thème est dans .streamlit/config.toml (DB-03).
Lancement depuis la racine du dépôt : streamlit run app/app.py

Tâches couvertes : DB-01, DB-02, DB-03.
"""

import html
import sys
from datetime import datetime
from pathlib import Path

# Racine du dépôt (dossier parent de app/) ajoutée au chemin d'import, pour trouver src/.
RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import matplotlib  # noqa: E402

# Les figures sont rendues en images pour la page web, jamais dans une fenêtre : le moteur
# « Agg » évite le moteur de fenêtres par défaut (TkAgg sous Windows), qui plante quand
# Streamlit dessine hors du fil d'exécution principal.
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from src import config  # noqa: E402
from src import tableau_de_bord as tb  # noqa: E402

PAGE_RISQUE = "Étudiants à risque"
PAGE_FICHE = "Fiche étudiant"
PAGE_EFFET = "Effet du tutorat"
PAGE_A_PROPOS = "À propos"
PAGES = [config.PAGE_VUE_ENSEMBLE, PAGE_RISQUE, PAGE_FICHE, PAGE_EFFET, PAGE_A_PROPOS]
NOMS_ACTIVITE = {"connexions_plateforme": "Connexions à la plateforme", "devoirs_rendus": "Devoirs rendus",
                 "seances_manquees": "Séances manquées", "note_moyenne": "Note moyenne (sur 20)"}
# Colonnes de la table de la page « Étudiants à risque » : titre -> (largeur en pixels, infobulle).
COLONNES_TABLE = {
    "Identifiant": (90, "Identifiant pseudonymisé de l'étudiant."),
    "Risque Cox": (100, "Probabilité estimée de décrocher d'ici la semaine 30 (modèle de Cox, profil de rentrée)."),
    "Risque sem. suivante": (140, "Signal à court terme du gradient boosting (activité jusqu'à la semaine L)."),
    "Facteurs associés": (280, "Multiplicateur du risque par rapport à un étudiant moyen de la promotion ; "
                               "association, pas cause."),
    "Tutorat": (215, "Situation du tutorat connue à la semaine L."),
    "Fiche LLM": (90, "Statut de la fiche d'entretien (semaine 8 seulement)."),
}
C = config.COULEURS_TABLEAU
ESPACE = " "  # espace insécable : « % » ou « ; » ne passent jamais seuls à la ligne

# Style commun des cartes écrites en HTML (DB-03). Le thème de .streamlit/config.toml règle les
# couleurs, polices et bordures des éléments Streamlit ; ce CSS ne sert qu'aux cartes HTML (carte
# sombre de l'effet, tableau des plus à risque, étiquettes, encadré « Que faire ? »).
CSS = f"""
<style>
.hz-sombre {{background:{C['bleu_nuit']}; color:#FFFFFF; border-radius:14px; padding:22px 26px;}}
.hz-sombre .hz-petit {{color:{C['texte_barre_laterale_doux']}; font-size:0.85rem;}}
.hz-sombre .hz-grand {{font-size:2.6rem; font-weight:700; line-height:1.1; margin:4px 0;}}
.hz-mini {{background:rgba(255,255,255,0.08); border-radius:12px; padding:14px 16px; margin-bottom:10px;}}
.hz-mini b {{font-size:1.6rem; display:block;}}
.hz-faire {{background:{C['bleu_clair']}; border-radius:14px; padding:14px 18px; color:{C['bleu_nuit']};}}
.hz-top {{width:100%; border-collapse:collapse; font-size:0.92rem;}}
.hz-top th {{text-align:left; color:{C['texte_secondaire']}; font-weight:500; padding:6px 8px;
            border-bottom:1px solid {C['bordure']};}}
.hz-top td {{padding:7px 8px; border-bottom:1px solid {C['bordure']}; color:{C['bleu_nuit']}; white-space:nowrap;}}
.hz-defile {{overflow-x:auto;}}
.hz-barre {{display:inline-block; vertical-align:middle; width:110px; height:8px; border-radius:4px;
           background:{C['barre_risque_fond']}; margin-right:8px;}}
.hz-barre span {{display:block; height:8px; border-radius:4px; background:{C['orange']};}}
.hz-tag {{display:inline-block; padding:2px 9px; border-radius:10px; font-size:0.82rem; white-space:nowrap;}}
.hz-tag-neutre {{background:{C['neutre_fond']}; color:{C['neutre_texte']};}}
.hz-tag-bleu {{background:{C['bleu_clair']}; color:{C['bleu']};}}
</style>
"""


# ===========================================================================
# Données (lues une seule fois, puis gardées en cache)
# ===========================================================================

@st.cache_data(show_spinner="Lecture des résultats de run_all.py…")
def donnees():
    """Toutes les tables, lues une fois pour toute la session."""
    return tb.charger_donnees()


@st.cache_data(show_spinner="Calcul de la table de la semaine…")
def table_semaine(semaine):
    """Table des étudiants suivis après `semaine`, avec leur filière (une fois par semaine choisie)."""
    return tb.ajouter_filiere(tb.table_a_risque(donnees(), semaine), donnees()["base"])


def table_filtree(semaine, filieres):
    """Table de la semaine réduite aux filières choisies (filtre d'affichage, DB-02)."""
    return tb.filtrer_filieres(table_semaine(semaine), filieres)


@st.cache_data(show_spinner=False)
def facteurs_semaine(semaine):
    """Facteurs détaillés de chaque étudiant suivi après `semaine`."""
    return tb.facteurs_par_etudiant(donnees(), semaine)


@st.cache_data(show_spinner="Calcul des vagues de risque…")
def vagues(filieres):
    """Vagues de risque des 29 semaines prédites pour ces filières (tuple ; vide = toutes)."""
    return tb.vagues_de_risque(donnees(), list(filieres))


@st.cache_data(show_spinner=False)
def semaines_critiques():
    """Semaines critiques de la règle D-47 sur les 5 000 étudiants."""
    return tb.semaines_critiques(donnees()["base"])


# ===========================================================================
# Format français
# ===========================================================================

def nombre(valeur, decimales=1):
    """Nombre au format français : 17,8 ; signe moins typographique."""
    return f"{valeur:.{decimales}f}".replace(".", ",").replace("-", "−")


def pct(valeur, decimales=1):
    """Pourcentage au format français : 17,8 % (espace insécable : « % » ne passe pas seul à la ligne)."""
    return f"{nombre(valeur, decimales)}{ESPACE}%"


def entier(valeur):
    """Entier avec espace des milliers : 2 177."""
    return f"{int(valeur):,}".replace(",", " ")


def intervalle(bas, haut, decimales=1, facteur=1):
    """Intervalle de confiance au format français : [−9,6 ; −4,0], jamais coupé en fin de ligne."""
    return f"[{nombre(facteur * bas, decimales)}{ESPACE};{ESPACE}{nombre(facteur * haut, decimales)}]"


# ===========================================================================
# Style commun (DB-03)
# ===========================================================================

def styler_figures():
    """Réglages matplotlib communs : texte d'au moins 11 points, couleurs de la maquette."""
    plt.rcParams.update({
        "font.size": config.TAILLE_TEXTE_FIGURES,
        "axes.edgecolor": C["bordure"],
        "axes.labelcolor": C["bleu_nuit"],
        "text.color": C["bleu_nuit"],
        "xtick.color": C["texte_secondaire"],
        "ytick.color": C["texte_secondaire"],
        "axes.titlecolor": C["bleu_nuit"],
    })


def styler_axe(axe, grille="both"):
    """Axe sans cadre en haut ni à droite, grille claire, graduations grises."""
    axe.spines[["top", "right"]].set_visible(False)
    axe.grid(axis=grille, color=C["grille"], linewidth=1)
    axe.set_axisbelow(True)
    axe.tick_params(colors=C["texte_secondaire"], labelsize=config.TAILLE_TEXTE_FIGURES)


def afficher_figure(figure):
    """Affiche une figure matplotlib puis la ferme (mémoire)."""
    st.pyplot(figure)
    plt.close(figure)


def entete(titre, sous_titre=None):
    """Titre de la page, ligne de rappel dessous et badge « Données synthétiques » à droite."""
    gauche, droite = st.columns([5, 1.6], vertical_alignment="center")
    with gauche:
        st.title(titre)
    with droite:
        st.badge(config.BADGE_DONNEES, color="orange")
    if sous_titre:
        st.caption(sous_titre)


def rappel_reglages(semaine, seuil, filieres):
    """Ligne de rappel : « Semaine 8 · seuil de 40 % · toutes les filières »."""
    if filieres and set(filieres) != set(config.ORDRE_FILIERES_TABLEAU):
        texte_filieres = "filières : " + ", ".join(filieres)
    else:
        texte_filieres = "toutes les filières"
    return f"Semaine {semaine} · seuil de {seuil}{ESPACE}% · {texte_filieres}"


def aller_a(page):
    """Rappel d'un bouton : change la page du menu (avant le rechargement de la page)."""
    st.session_state["page"] = page


# ===========================================================================
# Barre latérale
# ===========================================================================

def barre_laterale():
    """Navigation, semaine L, seuil et filières, partagés entre les pages.

    Sortie : (page, semaine, seuil, filières choisies ; liste vide = toutes).
    """
    st.sidebar.title("Horizon")
    st.sidebar.caption("Décrochage et tutorat · cohorte 2025")
    page = st.sidebar.radio("Page", PAGES, key="page", label_visibility="collapsed",
                            format_func=lambda p: f"{config.ICONES_PAGES[p]} {p}")
    st.sidebar.subheader("Réglages")
    semaine = st.sidebar.slider("Semaine L (photo de la promotion)", config.SEMAINE_MIN_TABLEAU,
                                config.SEMAINE_MAX_TABLEAU, config.SEMAINE_DEFAUT_TABLEAU, key="semaine",
                                help="On regarde les étudiants encore inscrits après cette semaine.")
    seuil = st.sidebar.slider("Seuil de risque (%)", config.SEUIL_MIN_TABLEAU_PCT, config.SEUIL_MAX_TABLEAU_PCT,
                              config.SEUIL_DEFAUT_TABLEAU_PCT, key="seuil",
                              help="Un étudiant est signalé si son risque Cox atteint ce seuil.")
    filieres = st.sidebar.multiselect("Filières", config.ORDRE_FILIERES_TABLEAU,
                                      default=config.ORDRE_FILIERES_TABLEAU, key="filieres",
                                      help="Filtre d'affichage : il choisit les étudiants montrés, sans changer "
                                           "leur risque. Sans effet sur la page « Effet du tutorat ».")
    if not filieres:
        st.sidebar.info("Aucune filière choisie : toutes les filières sont affichées.")
    st.sidebar.divider()
    st.sidebar.caption("Données synthétiques · identifiants pseudonymisés")
    return page, semaine, seuil, list(filieres)


# ===========================================================================
# Page 0 — Vue d'ensemble (DB-02, DB-03)
# ===========================================================================

def figure_signales_filiere(par_filiere):
    """Barres horizontales : part des étudiants signalés par filière, de la plus haute à la plus basse.

    Une seule couleur : la part est une grandeur, pas une identité ; étiquettes directes.
    """
    figure, axe = plt.subplots(figsize=(6.2, 0.9 + 0.6 * len(par_filiere)))
    positions = range(len(par_filiere))
    parts = par_filiere["part"] / 100
    axe.barh(positions, parts, color=C["bleu"], height=0.6)
    for position, (part, nb, suivis) in enumerate(zip(parts, par_filiere["signales"], par_filiere["suivis"])):
        axe.text(part, position, f"  {pct(100 * part)} ({entier(nb)} / {entier(suivis)})", va="center",
                 color=C["bleu_nuit"])
    axe.set_yticks(list(positions), par_filiere["filiere"])
    axe.invert_yaxis()
    # Place à droite pour l'étiquette de la barre la plus longue.
    axe.set_xlim(0, max(parts.max() * 1.6, 0.01))
    axe.xaxis.set_major_formatter(lambda valeur, _: pct(100 * valeur, 0))
    styler_axe(axe, grille="x")
    axe.spines["left"].set_visible(False)
    axe.tick_params(axis="y", length=0, labelcolor=C["bleu_nuit"])
    figure.tight_layout()
    return figure


def figure_vagues(vagues_table, critiques, semaine):
    """Vagues de risque : risque moyen de la semaine suivante, semaines critiques surlignées (D-72)."""
    figure, axe = plt.subplots(figsize=(6.2, 4.4))
    for numero, critique in enumerate(critiques):
        axe.axvspan(critique - 0.5, critique + 0.5, color=C["orange_clair"], zorder=0,
                    label="semaines critiques" if numero == 0 else None)
    axe.plot(vagues_table["semaine"], vagues_table["risque_moyen_pct"] / 100, color=C["bleu"], linewidth=2,
             label="risque moyen de la semaine suivante")
    axe.axvline(semaine, color=C["texte_secondaire"], linestyle=":", linewidth=1.5,
                label=f"photo : semaine {semaine}")
    semaine_pic, risque_pic = tb.pic_vagues(vagues_table)
    axe.plot([semaine_pic], [risque_pic / 100], marker="o", color=C["bleu"], markersize=7)
    # Deux décimales : le pic (2,75 %) tombe sur un arrondi à 0,05 près.
    axe.annotate(f"{pct(risque_pic, 2)} · semaine {semaine_pic}", (semaine_pic, risque_pic / 100),
                 xytext=(8, 4), textcoords="offset points", color=C["bleu_nuit"])
    axe.set_xlim(1, config.N_SEMAINES + 0.5)
    axe.set_ylim(0, risque_pic / 100 * 1.25)
    axe.xaxis.set_major_locator(MultipleLocator(4))
    axe.yaxis.set_major_formatter(lambda valeur, _: pct(100 * valeur, 1))
    axe.set_xlabel("Semaine depuis la rentrée")
    styler_axe(axe, grille="y")
    # Légende sous le graphique : elle ne cache ni le pic ni son étiquette.
    axe.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False,
               fontsize=config.TAILLE_TEXTE_FIGURES - 1)
    figure.tight_layout()
    return figure


def carte_chiffre(colonne, libelle, valeur, explication, aide=None):
    """Carte de chiffre clé : métrique et ligne d'explication dans un même cadre."""
    with colonne.container(border=True):
        st.metric(libelle, valeur, help=aide)
        st.caption(explication)


def html_top(table):
    """Tableau HTML des plus à risque : barre de risque orange, étiquette de tutorat (valeurs échappées)."""
    lignes = []
    for _, ligne in table.iterrows():
        texte_tutorat, ton = tb.etiquette_tutorat(ligne["tutorat"])
        largeur = max(0.0, min(100.0, float(ligne["risque_cox_pct"])))
        lignes.append(
            "<tr>"
            f"<td><b>{html.escape(ligne['id_etudiant'])}</b></td>"
            f"<td>{html.escape(ligne['filiere'])}</td>"
            f"<td><span class='hz-barre'><span style='width:{largeur:.1f}%'></span></span>"
            f"{html.escape(pct(ligne['risque_cox_pct']))}</td>"
            f"<td>{html.escape(pct(ligne['risque_semaine_suivante_pct'], 2))}</td>"
            f"<td><span class='hz-tag hz-tag-{ton}'>{html.escape(texte_tutorat)}</span></td>"
            "</tr>")
    entetes = "".join(f"<th>{html.escape(t)}</th>" for t in
                      ["Étudiant", "Filière", "Risque d'ici la semaine 30", "Semaine suivante", "Tutorat"])
    # Sur un écran étroit, le tableau défile horizontalement au lieu de couper les lignes.
    return (f"<div class='hz-defile'><table class='hz-top'><thead><tr>{entetes}</tr></thead>"
            f"<tbody>{''.join(lignes)}</tbody></table></div>")


def carte_effet():
    """Carte sombre : effet du tutorat (chiffres lus par resume_effet), bouton vers le détail."""
    diff = tb.resume_effet(donnees())["mesures"]["difference_risque"]
    with st.container():
        st.markdown(
            "<div class='hz-sombre'>"
            f"<div class='hz-grand'>{html.escape(nombre(100 * diff[0]))}{ESPACE}points</div>"
            f"<div>Effet du tutorat commencé avant la fin de la semaine {config.SEMAINE_FICHES}</div>"
            f"<div class='hz-petit'>sur le risque de décrocher à {config.N_SEMAINES} semaines · IC à 95{ESPACE}% "
            f"{html.escape(intervalle(diff[1], diff[2], facteur=100))} · estimé sur toute la promotion</div>"
            "</div>", unsafe_allow_html=True)
        st.button("Voir le détail →", key="vers_effet", on_click=aller_a, args=(PAGE_EFFET,))


def page_vue_ensemble(semaine, seuil, filieres):
    """Chiffres clés, part des signalés par filière, vagues de risque, plus à risque, effet."""
    entete(config.PAGE_VUE_ENSEMBLE, rappel_reglages(semaine, seuil, filieres))
    table = table_filtree(semaine, filieres)
    resume = tb.resume_vue_ensemble(table, seuil)
    colonnes = st.columns(4)
    part = "—" if resume["part_signales"] is None else pct(resume["part_signales"])
    # Libellés courts : une métrique coupe un libellé trop long ; le détail est dans la ligne dessous.
    carte_chiffre(colonnes[0], "Encore suivis", entier(resume["suivis"]),
                  f"étudiants de la cohorte 2025, après la semaine {semaine}")
    carte_chiffre(colonnes[1], f":orange[●] Signalés (≥ {seuil}{ESPACE}%)", entier(resume["signales"]),
                  f"{part} des suivis", aide="Étudiants dont le risque Cox d'ici la semaine 30 atteint le seuil.")
    carte_chiffre(colonnes[2], "Risque moyen",
                  "—" if resume["risque_moyen_pct"] is None else pct(resume["risque_moyen_pct"]),
                  f"de décrocher d'ici la semaine {config.N_SEMAINES}")
    carte_chiffre(colonnes[3], "Signalés sans tutorat", entier(resume["signales_sans_tutorat"]),
                  f"sur {entier(resume['signales'])} signalés")
    if table.empty:
        st.info("Aucun étudiant suivi pour ces réglages.")
        return
    gauche, droite = st.columns(2)
    with gauche.container(border=True):
        st.markdown("**Part des signalés par filière**",
                    help="Comment lire : chaque barre donne la part des étudiants suivis de la filière dont le "
                         "risque Cox atteint le seuil, avec les effectifs. Les petits groupes donnent des "
                         "pourcentages fragiles : lire aussi les effectifs. La filière est associée au risque ; "
                         "ce n'est pas une cause.")
        afficher_figure(figure_signales_filiere(tb.signales_par_filiere(table, seuil)))
    with droite.container(border=True):
        st.markdown("**Vagues de risque au fil de l'année**",
                    help="Comment lire : pour chaque semaine, le risque moyen de décrocher la semaine suivante "
                         "(gradient boosting) des étudiants encore suivis. En orange clair, les semaines "
                         "critiques (risque d'au moins 1,5 fois la moyenne, règle D-47). Le nombre de signalés "
                         "n'est pas tracé : il baisse tout seul au fil de l'année (D-72).")
        afficher_figure(figure_vagues(vagues(tuple(filieres)), semaines_critiques(), semaine))
    with st.container(border=True):
        titre, export, liste = st.columns([3, 1.2, 1.2], vertical_alignment="center")
        titre.markdown(f"**Les {config.TAILLE_TOP_TABLEAU} étudiants les plus à risque**")
        export.download_button("Télécharger (CSV)", data=tb.export_csv(tb.signales(table, seuil)),
                               file_name=tb.nom_fichier_export(semaine, seuil), mime="text/csv",
                               key="export_csv_vue", help="La liste des signalés des filières choisies.")
        liste.button("Voir toute la liste →", key="vers_liste", on_click=aller_a, args=(PAGE_RISQUE,))
        st.markdown(html_top(tb.plus_a_risque(table)), unsafe_allow_html=True)
        st.caption(f"Détail et fiche d'entretien : page {PAGE_FICHE}.")
    carte_effet()


# ===========================================================================
# Page 1 — Étudiants à risque
# ===========================================================================

def table_affichee(table):
    """Table lisible : colonnes en français, nombres au format français."""
    colonnes = list(COLONNES_TABLE)
    return pd.DataFrame({
        colonnes[0]: table["id_etudiant"],
        colonnes[1]: table["risque_cox_pct"].map(pct),
        colonnes[2]: table["risque_semaine_suivante_pct"].map(lambda v: pct(v, 2)),
        colonnes[3]: table["facteurs"].replace("", "—"),
        colonnes[4]: table["tutorat"],
        colonnes[5]: table["fiche"].replace("", "—"),
    })


def page_risque(semaine, seuil, filieres):
    """Chiffres clés, table des étudiants au-dessus du seuil, phrases d'explication."""
    entete(PAGE_RISQUE, rappel_reglages(semaine, seuil, filieres))
    table = table_filtree(semaine, filieres)
    signales = table[table["risque_cox_pct"] >= seuil]
    colonnes = st.columns(3)
    colonnes[0].metric(f"Encore suivis après la semaine {semaine}", entier(len(table)), border=True)
    colonnes[1].metric(f"Risque d'au moins {seuil} %", entier(len(signales)), border=True)
    colonnes[2].metric("Risque Cox moyen", pct(table["risque_cox_pct"].mean()), border=True)
    tous = st.checkbox("Afficher toute la population suivie", key="toute_population")
    affichee = table if tous else signales
    if affichee.empty:
        st.info(f"Aucun étudiant n'atteint {seuil} % en semaine {semaine} : baisser le seuil.")
    else:
        st.dataframe(table_affichee(affichee), hide_index=True, width="stretch",
                     height=min(600, 38 + 35 * len(affichee)),
                     column_config={nom: st.column_config.TextColumn(nom, width=largeur, help=aide)
                                    for nom, (largeur, aide) in COLONNES_TABLE.items()})
        st.caption("Table triée par risque Cox décroissant.")
        st.download_button("Télécharger la liste (CSV)", data=tb.export_csv(affichee),
                           file_name=tb.nom_fichier_export(semaine, seuil), mime="text/csv", key="export_csv",
                           help="Exactement les lignes affichées (seuil, case « toute la population », filières) ; "
                                "séparateur « ; » et virgule décimale, pour Excel en français.")
    st.markdown(
        f"- **Risque Cox** : probabilité estimée de décrocher d'ici la semaine 30 pour un étudiant encore inscrit "
        f"après la semaine {semaine}, d'après son profil de rentrée.\n"
        f"- **Risque de la semaine suivante** : signal à court terme du gradient boosting, tiré de l'activité "
        f"jusqu'à la semaine {semaine}.\n"
        "- **Facteurs** : caractéristiques de rentrée **associées** à un risque plus élevé (multiplicateur par "
        "rapport à un étudiant moyen de la promotion) ; ce ne sont pas des causes. Le genre et la région ne sont "
        "jamais affichés.\n"
        "- Le risque restant baisse au fil des semaines (il reste moins de semaines pour décrocher) : le seuil est "
        "à adapter à la semaine choisie.")


# ===========================================================================
# Page 2 — Fiche étudiant
# ===========================================================================

def choisir_etudiant(semaine, seuil, filieres):
    """Liste déroulante des étudiants signalés des filières choisies (toute la population filtrée si
    aucun) ; le plus à risque d'abord."""
    table = table_filtree(semaine, filieres)
    candidats = table[table["risque_cox_pct"] >= seuil]
    if candidats.empty:
        st.info(f"Aucun étudiant n'atteint {seuil} % : choix parmi toute la population suivie.")
        candidats = table
    risques = dict(zip(candidats["id_etudiant"], candidats["risque_cox_pct"]))
    identifiant = st.selectbox("Étudiant", list(risques), format_func=lambda i: f"{i} — risque {pct(risques[i])}",
                               key=f"etudiant_{semaine}_{seuil}")
    return table[table["id_etudiant"] == identifiant].iloc[0]


def texte_profil(profil):
    """Profil de rentrée lisible (ni genre ni région)."""
    lignes = {
        "Âge": "non renseigné" if pd.isna(profil["age"]) else f"{int(profil['age'])} ans",
        "Note du bac": "non renseignée" if pd.isna(profil["note_bac"]) else f"{nombre(profil['note_bac'])} / 20",
        "Distance domicile-campus": ("non renseignée" if pd.isna(profil["distance_campus_km"])
                                     else f"{nombre(profil['distance_campus_km'], 0)} km"),
        "Boursier": profil["boursier"] if isinstance(profil["boursier"], str) else "non renseigné",
        "Emploi en parallèle des études": (profil["emploi_parallele"] if isinstance(profil["emploi_parallele"], str)
                                           else "non renseigné"),
        "Filière": profil["filiere"] if isinstance(profil["filiere"], str) else "non renseignée",
    }
    return pd.DataFrame({"Caractéristique": list(lignes), "Valeur": list(lignes.values())})


def afficher_facteurs(facteurs):
    """Facteurs et multiplicateurs, expliqués par rapport à un étudiant moyen de la promotion."""
    if not facteurs:
        st.write("Aucun facteur de rentrée n'augmente nettement le risque (multiplicateur d'au moins 1,1).")
        return
    for facteur in facteurs:
        st.markdown(f"- **{facteur['facteur']}** : {facteur['valeur_etudiant']} "
                    f"({facteur['reference_promotion']}) — risque **×{nombre(facteur['multiplicateur'])}**")
    st.caption("Multiplicateur : le risque est multiplié par cette valeur par rapport à un étudiant moyen de la "
               "promotion, à autres caractéristiques égales. C'est une association, pas une cause.")


def afficher_activite(identifiant, semaine):
    """Activité moyenne des deux dernières semaines, étudiant contre promotion suivie."""
    semaines, etudiant, promotion = tb.activite_semaines(donnees(), identifiant, semaine)
    titre = f"semaine {semaines[0]}" if len(semaines) == 1 else f"semaines {semaines[0]} et {semaines[1]}"
    st.markdown(f"**Activité moyenne par semaine ({titre})**")
    st.dataframe(pd.DataFrame({
        "Indicateur": list(NOMS_ACTIVITE.values()),
        "Étudiant": ["non renseigné" if etudiant[c] is None or pd.isna(etudiant[c]) else nombre(etudiant[c])
                     for c in NOMS_ACTIVITE],
        "Promotion suivie": [nombre(promotion[c]) for c in NOMS_ACTIVITE],
    }), hide_index=True, width="stretch")
    st.caption("Observations récentes, décrites pour l'entretien : elles ne font pas partie du risque Cox, qui ne "
               "connaît que la rentrée.")


def figure_survie(identifiant, semaine):
    """Courbe Cox de l'étudiant (orange, plein), de la cohorte 2025 (bleu, tirets) et de sa filière
    (gris, tirets et points) : couleur et style de trait différents."""
    courbe = tb.courbe_individuelle(donnees(), identifiant)
    filiere = tb.profil(donnees(), identifiant)["filiere"]
    figure, axe = plt.subplots(figsize=(6.5, 4.6))
    axe.plot(courbe["semaine"], courbe["survie_etudiant"], color=C["orange"], linewidth=2.4, label="cet étudiant")
    axe.plot(courbe["semaine"], courbe["survie_moyenne_cohorte"], color=C["bleu"], linewidth=1.9,
             linestyle="--", label="moyenne de la cohorte 2025")
    if courbe["survie_moyenne_filiere"].notna().any():
        axe.plot(courbe["semaine"], courbe["survie_moyenne_filiere"], color=C["texte_secondaire"], linewidth=1.9,
                 linestyle="-.", label=f"moyenne de sa filière, {filiere} (cohorte 2025)")
    # La semaine L est dans la légende (une étiquette sur le graphique pourrait chevaucher une courbe).
    axe.axvline(semaine, color=C["texte_secondaire"], linestyle=":", linewidth=1.4, label=f"semaine {semaine} (photo)")
    axe.set_xlim(1, config.N_SEMAINES)
    axe.set_ylim(0, 1.02)
    axe.yaxis.set_major_formatter(lambda valeur, _: pct(100 * valeur, 0))
    axe.set_xlabel("Semaine depuis la rentrée")
    axe.set_ylabel("Probabilité d'être encore inscrit")
    styler_axe(axe)
    # Légende sous le graphique, sur deux colonnes : elle ne chevauche aucune courbe.
    axe.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=config.TAILLE_TEXTE_FIGURES,
               frameon=False)
    figure.tight_layout()
    return figure


def afficher_fiche_llm(identifiant, semaine):
    """Fiche LLM du cache à la semaine des fiches, avec l'avertissement ; bandeau si « à revoir »."""
    titre = "**Fiche d'entretien rédigée par le LLM**"
    if semaine != config.SEMAINE_FICHES:
        st.markdown(titre)
        st.info(f"Les fiches sont rédigées pour la semaine {config.SEMAINE_FICHES} (D-66).")
        return
    fiche = tb.fiche_llm(donnees(), identifiant)
    if fiche is None:
        st.markdown(titre)
        st.info(f"Pas de fiche : risque inférieur à {config.SEUIL_DEFAUT_TABLEAU_PCT} %.")
        return
    date = datetime.fromisoformat(fiche["date_generation"])
    st.markdown(titre, help=f"Modèle {fiche['modele']} · prompt {fiche['version_prompt']} · générée le "
                            f"{date:%d/%m/%Y à %H h %M}")
    if fiche["statut"] == config.STATUT_FICHE_VALIDEE:
        st.badge("validée par les contrôles automatiques", icon=":material/check:", color="green")
    else:
        st.warning("**À revoir** : cette fiche n'a pas passé les contrôles automatiques. Motifs : "
                   + " ; ".join(fiche["motifs_rejet"]))
    st.markdown(f"**Situation.** {fiche['situation'] or '—'}")
    st.markdown("**Points d'attention.**\n" + "\n".join(f"- {point}" for point in fiche["points_attention"] or []))
    st.markdown("**Actions proposées.** " + ", ".join(fiche["actions"] or []))
    # Avertissement officiel, mot pour mot, en style compact.
    st.caption(f"⚠ {fiche['avertissement']}")


def etudiant_recherche(semaine, seuil, filieres):
    """Champ de recherche : la ligne de l'étudiant trouvé (table de la semaine), ou None.

    La recherche porte sur toute la cohorte 2025 suivie, quels que soient le seuil et les
    filières ; un message explique les autres cas.
    """
    texte = st.text_input("Rechercher un identifiant (ex. HZ26904)", key="recherche")
    if not texte.strip():
        return None
    identifiant = tb.normaliser_identifiant(texte)
    statut, _ = tb.rechercher_etudiant(donnees(), texte, semaine)
    if statut == config.RECHERCHE_COHORTE_ENTRAINEMENT:
        st.warning(f"{identifiant} appartient à la cohorte 2024, qui sert à apprendre les modèles : il n'est pas "
                   "dans le tableau de bord.")
        return None
    if statut == config.RECHERCHE_SORTI:
        st.warning(f"{identifiant} n'est plus suivi après la semaine {semaine} (décrochage, transfert ou fin de "
                   "suivi plus tôt).")
        return None
    if statut == config.RECHERCHE_INCONNU:
        st.warning("Identifiant inconnu.")
        return None
    table = table_semaine(semaine)
    ligne = table[table["id_etudiant"] == identifiant].iloc[0]
    remarques = []
    if ligne["risque_cox_pct"] < seuil:
        remarques.append(f"son risque est sous le seuil de {seuil} %")
    if filieres and ligne["filiere"] not in filieres:
        remarques.append(f"sa filière ({ligne['filiere']}) n'est pas dans le filtre")
    if remarques:
        st.caption(f"{identifiant} : " + " ; ".join(remarques) + ". Sa fiche est affichée quand même.")
    return ligne


def page_fiche(semaine, seuil, filieres):
    """Risques, profil, facteurs, activité, tutorat, courbe de survie et fiche LLM d'un étudiant."""
    entete(PAGE_FICHE, rappel_reglages(semaine, seuil, filieres))
    ligne = etudiant_recherche(semaine, seuil, filieres)
    if ligne is None:
        ligne = choisir_etudiant(semaine, seuil, filieres)
    else:
        st.caption("Effacer la recherche pour revenir à la liste des étudiants signalés.")
    identifiant = ligne["id_etudiant"]
    colonnes = st.columns(3)
    colonnes[0].metric("Risque Cox (d'ici la semaine 30)", pct(ligne["risque_cox_pct"]), border=True)
    colonnes[1].metric(f"Risque la semaine {semaine + 1}", pct(ligne["risque_semaine_suivante_pct"], 2), border=True)
    # Une métrique coupe une valeur longue : texte court dans la métrique, texte complet dessous,
    # seulement s'il apporte quelque chose (pas de ligne en double pour « aucun »).
    statut = tb.statut_tutorat_etudiant(donnees(), identifiant, semaine)
    court, complet = tb.texte_tutorat_court(statut), tb.texte_tutorat(statut)
    colonnes[2].metric(f"Tutorat (semaine {semaine})", court, border=True)
    if complet != court:
        st.caption(f"Tutorat : {complet}.")
    # À gauche, les données de l'étudiant ; à droite, la courbe et la fiche : tout tient sur un écran.
    gauche, droite = st.columns([5, 6], gap="large")
    with gauche:
        st.markdown("**Profil de rentrée**")
        st.dataframe(texte_profil(tb.profil(donnees(), identifiant)), hide_index=True, width="stretch")
        st.markdown("**Facteurs associés au risque**")
        afficher_facteurs(facteurs_semaine(semaine)[identifiant])
        afficher_activite(identifiant, semaine)
    with droite:
        st.markdown("**Courbe de survie estimée (modèle de Cox)**")
        afficher_figure(figure_survie(identifiant, semaine))
        st.caption("Lecture : semaine après semaine, la probabilité estimée que l'étudiant soit encore inscrit, "
                   "d'après son profil de rentrée ; en tirets, la moyenne de la cohorte 2025 ; en tirets et "
                   "points, la moyenne de sa filière. Courbes du modèle de Cox (moyennes de courbes prédites), "
                   "pas des proportions observées.")
        afficher_fiche_llm(identifiant, semaine)


# ===========================================================================
# Page 3 — Effet du tutorat, en deux niveaux (DB-03)
# ===========================================================================

def figure_km_ponderees():
    """Courbes de Kaplan-Meier pondérées : tutorés (bleu, plein) et non-tutorés (orange, tirets),
    valeur de la semaine 30 écrite au bout de chaque courbe."""
    courbes = donnees()["courbes_ponderees"]
    figure, axe = plt.subplots(figsize=(6.5, 4.0))
    series = [("survie_tutores", C["bleu"], "-", f"tutorat commencé au plus tard en semaine {config.SEMAINE_FICHES}"),
              ("survie_non_tutores", C["orange"], "--", f"pas de tutorat en semaine {config.SEMAINE_FICHES}")]
    for colonne, couleur, trait, libelle in series:
        axe.step(courbes["semaine"], courbes[colonne], where="post", color=couleur, linestyle=trait, linewidth=2.2,
                 label=libelle)
        fin = courbes[colonne].iloc[-1]
        axe.annotate(pct(100 * fin), (courbes["semaine"].iloc[-1], fin), xytext=(6, 0),
                     textcoords="offset points", va="center", color=couleur, fontweight="bold")
    axe.set_xlim(courbes["semaine"].min(), config.N_SEMAINES + 3)
    axe.set_ylim(0.70, 1.005)
    # Graduations tous les 5 points : des pourcentages entiers, sans arrondi trompeur ; semaines paires.
    axe.yaxis.set_major_locator(MultipleLocator(0.05))
    # Graduations jusqu'à la semaine 30 seulement : la place à droite sert aux étiquettes.
    axe.set_xticks(range(int(courbes["semaine"].min()), config.N_SEMAINES + 1, 2))
    axe.yaxis.set_major_formatter(lambda valeur, _: pct(100 * valeur, 0))
    axe.set_xlabel("Semaine depuis la rentrée")
    styler_axe(axe, grille="y")
    axe.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1, frameon=False,
               fontsize=config.TAILLE_TEXTE_FIGURES - 1)
    figure.tight_layout()
    return figure


def carte_reponse(mesures):
    """Grande carte sombre : réponse, différence de risque, phrase, marge d'incertitude, deux mini-cartes."""
    diff, rmst = mesures["difference_risque"], mesures["difference_rmst"]
    sans, avec = mesures["risque_non_tutores"][0], mesures["risque_tutores"][0]
    a_tutorer = tb.nombre_a_tutorer(diff[0])
    # Marge écrite de la plus faible à la plus forte baisse, comme dans la maquette.
    faible, forte = sorted([diff[1], diff[2]], key=abs)
    semaine = config.SEMAINE_FICHES
    st.markdown(
        "<div class='hz-sombre' style='display:flex; gap:24px; flex-wrap:wrap;'>"
        "<div style='flex:3; min-width:260px;'>"
        f"<div class='hz-petit'>{html.escape(tb.reponse_effet(diff[1], diff[2]))}</div>"
        f"<div class='hz-grand'>{html.escape(nombre(100 * diff[0]))}{ESPACE}points</div>"
        f"<div>Commencer le tutorat avant la fin de la semaine {semaine} fait passer le risque de décrocher d'ici "
        f"la semaine {config.N_SEMAINES} de <b>{html.escape(pct(100 * sans))}</b> à "
        f"<b>{html.escape(pct(100 * avec))}</b>.</div>"
        f"<div class='hz-petit' style='margin-top:8px;'>Marge d'incertitude : entre "
        f"{html.escape(nombre(100 * faible))} et {html.escape(nombre(100 * forte))} points (IC à 95{ESPACE}%)</div>"
        "</div>"
        "<div style='flex:1; min-width:180px;'>"
        f"<div class='hz-mini'><b>≈{ESPACE}{html.escape(str(a_tutorer))}</b>étudiants à tutorer pour éviter un "
        "décrochage</div>"
        f"<div class='hz-mini'><b>+{html.escape(nombre(rmst[0]))}{ESPACE}sem.</b>de présence en moyenne, des "
        f"semaines {semaine + 1} à {config.N_SEMAINES}</div>"
        "</div></div>", unsafe_allow_html=True)


def carte_fiabilite():
    """Carte « Est-ce fiable ? » : équilibre, variantes, hypothèse ; chiffres lus dans les résultats."""
    fiabilite = tb.resume_fiabilite(donnees())
    with st.container(border=True):
        st.markdown("**Est-ce fiable ?**")
        if fiabilite["critere_atteint"]:
            st.markdown(f":material/check_circle: **Les groupes comparés se ressemblent** : toutes les "
                        f"caractéristiques mesurées sont équilibrées après pondération (plus grand écart "
                        f"{nombre(fiabilite['smd_max'], 3)}, seuil 0,1).")
        else:
            st.markdown(f":material/error: **Équilibre non atteint** : plus grand écart "
                        f"{nombre(fiabilite['smd_max'], 3)}, au-dessus du seuil de 0,1.")
        if fiabilite["meme_sens"]:
            st.markdown(f":material/check_circle: **Le résultat tient** dans les {fiabilite['nb_variantes']} "
                        f"variantes testées : entre {nombre(fiabilite['variante_min'])} et "
                        f"{nombre(fiabilite['variante_max'])} points.")
        else:
            st.markdown(":material/error: **Les variantes ne vont pas toutes dans le même sens** : le résultat "
                        "dépend des choix de l'analyse.")
        st.markdown(f":material/warning: **Une hypothèse** : aucun facteur caché, comme la motivation, ne fausse la "
                    f"comparaison. Pour annuler l'effet, il devrait peser plus que l'emploi en parallèle des "
                    f"études (E-value {nombre(fiabilite['e_value'], 2)}, contre un HR de "
                    f"{nombre(fiabilite['hr_emploi'], 2)} pour l'emploi dans le Cox de 2024).")
    st.markdown(f"<div class='hz-faire'><b>Que faire ?</b> Proposer le tutorat tôt, avant la fin de la semaine "
                f"{config.SEMAINE_FICHES}. Le score aide à choisir qui contacter ; le conseiller décide.</div>",
                unsafe_allow_html=True)


def table_variantes(variantes):
    """Table des variantes (CA-05) au format français."""
    return pd.DataFrame({
        "Variante": variantes["analyse"],
        "Étudiants": variantes["etudiants"].map(entier),
        "Tutorés": variantes["tutores"].map(entier),
        "Équilibre atteint (SMD < 0,1)": variantes["critere_atteint"].map(lambda v: "oui" if v else "non"),
        "Tirages": variantes["tirages"].map(entier),
        "Différence de risque (points) [IC 95 %]": [
            f"{nombre(100 * d)} {intervalle(b, h, facteur=100)}"
            for d, b, h in zip(variantes["difference_risque"], variantes["difference_risque_ic_bas"],
                               variantes["difference_risque_ic_haut"])],
        "HR [IC 95 %]": [f"{nombre(hr, 2)} {intervalle(b, h, 2)}"
                         for hr, b, h in zip(variantes["hr"], variantes["hr_ic_bas"], variantes["hr_ic_haut"])],
    })


def details_techniques(resume, principale):
    """Niveau 2 : mesures avec IC, variantes, hypothèses complètes, règle de la photo et bootstrap."""
    m = resume["mesures"]
    semaine, horizon = int(principale["semaine_photo"]), int(principale["horizon_rmst"])
    diff = m["difference_risque"]
    st.markdown(
        f"Chez les étudiants encore inscrits en semaine {semaine}, commencer le tutorat au plus tard en semaine "
        f"{semaine} fait passer le risque de décrocher d'ici la semaine {config.N_SEMAINES} de "
        f"**{pct(100 * m['risque_non_tutores'][0])}** à **{pct(100 * m['risque_tutores'][0])}**, soit "
        f"**{nombre(100 * diff[0])} points** (IC à 95 % {intervalle(diff[1], diff[2], facteur=100)}).")
    st.caption("Estimation par pondération sur le score de propension (photo de la semaine 8), intervalle par "
               f"bootstrap de {entier(principale['tirages'])} tirages (CA-04, D-57, D-61).")
    rr, rmst, hr = m["rapport_risques"], m["difference_rmst"], m["hr"]
    colonnes = st.columns(4)
    colonnes[0].metric("Rapport des risques", nombre(rr[0], 2))
    colonnes[0].caption(f"IC {intervalle(rr[1], rr[2], 2)}. Le risque des tutorés vaut environ "
                        f"{pct(100 * rr[0], 0)} de celui des non-tutorés.")
    colonnes[1].metric(f"Gain de RMST sur {horizon} semaines", f"+{nombre(rmst[0])} semaine")
    colonnes[1].caption(f"IC {intervalle(rmst[1], rmst[2])}. Sur les {horizon} semaines suivantes, un étudiant "
                        f"tutoré reste inscrit en moyenne {nombre(rmst[0])} semaine de plus.")
    colonnes[2].metric("Hazard ratio (HR)", nombre(hr[0], 2))
    colonnes[2].caption(f"IC {intervalle(hr[1], hr[2], 2)}. Chaque semaine, le risque de décrocher des tutorés est "
                        f"environ {nombre(hr[0], 2)} fois celui des non-tutorés (en moyenne sur la période).")
    colonnes[3].metric("E-value", nombre(m["e_value"][0], 2))
    colonnes[3].caption(f"Borne de l'IC : {nombre(m['e_value_borne_ic'][0], 2)}. Un facteur caché devrait être lié "
                        f"au tutorat et au décrochage par un rapport d'au moins {nombre(m['e_value'][0], 2)} pour "
                        "annuler l'estimation.")
    st.markdown("**Sensibilité : la même analyse avec un seul choix modifié (CA-05)**")
    st.dataframe(table_variantes(resume["variantes"]), hide_index=True, width="stretch")
    variantes = resume["variantes"]
    if resume["meme_sens"]:
        st.markdown("Toutes les variantes vont dans le même sens que l'analyse principale (différence de risque "
                    f"{'négative' if diff[0] < 0 else 'positive'}).")
    else:
        st.markdown("Les variantes ne vont **pas** toutes dans le même sens que l'analyse principale : le résultat "
                    "dépend des choix de l'analyse.")
    desequilibrees = variantes.loc[~variantes["critere_atteint"].astype(bool), "analyse"].tolist()
    if desequilibrees:
        st.markdown(f"Sans équilibre atteint (SMD > 0,1), à lire avec prudence : {', '.join(desequilibrees)}.")
    st.markdown("**Hypothèses (à rappeler avec le résultat)**")
    st.markdown(
        "Ce résultat est un effet **seulement si** ces conditions sont réunies (D-59) :\n"
        "1. **pas de facteur de confusion non mesuré important** : aucune variable absente des données "
        "(motivation, famille, santé…) ne pousse à la fois vers le tutorat et vers le décrochage au-delà de ce que "
        "le profil et l'activité captent (l'E-value dit quelle force il lui faudrait) ;\n"
        "2. **positivité** : chaque profil d'étudiant pouvait être tutoré ou non (support commun) ;\n"
        "3. **un score bien construit** : après pondération, les deux équipes se ressemblent sur les variables "
        "mesurées.\n\n"
        f"**Photo de la semaine {semaine}** : on compare les étudiants tutorés au plus tard en semaine {semaine} aux "
        f"autres ; les tutorats commencés plus tard comptent comme non tutorés, ce qui tire l'estimation vers "
        f"« aucun effet ». L'effet du tutorat pendant les semaines 1 à {semaine} n'est pas mesuré. Le HR varie au fil "
        f"des semaines : la conclusion repose sur le risque à {config.N_SEMAINES} semaines et le RMST.\n\n"
        "**Données synthétiques** : l'estimation sera comparée au vrai effet, connu de l'enseignant.")


def page_effet():
    """Effet estimé du tutorat (CA-04, CA-05) : niveau 1 pour tous, niveau 2 dans un volet technique.
    Seule page qui parle d'« effet »."""
    entete(config.TITRE_PAGE_EFFET, f"Étudiants encore inscrits à la fin de la semaine {config.SEMAINE_FICHES} · "
                                    "toute la promotion 2025")
    st.caption("Le filtre par filière ne s'applique pas ici : l'effet est estimé sur toute la promotion (photo de "
               "la semaine 8).")
    resume = tb.resume_effet(donnees())
    principale = donnees()["sensibilite"].set_index("analyse").loc["analyse principale"]
    carte_reponse(resume["mesures"])
    st.write("")
    gauche, droite = st.columns([3, 2], gap="large")
    with gauche.container(border=True):
        st.markdown(f"**Encore inscrits après la semaine {config.SEMAINE_FICHES}**")
        afficher_figure(figure_km_ponderees())
        st.caption("Courbes pondérées : on compare des étudiants qui se ressemblent. L'axe commence à 70 %.")
    with droite:
        carte_fiabilite()
    with st.expander("Détails techniques", expanded=False):
        details_techniques(resume, principale)


# ===========================================================================
# Page 4 — À propos
# ===========================================================================

def page_a_propos():
    """Données, modèles et validation, fiches LLM, limites, commande de régénération."""
    entete(PAGE_A_PROPOS)
    st.subheader("Données")
    st.markdown("Jeu **synthétique** de l'Institut Supérieur Horizon : 5 000 étudiants, cohortes 2024 et 2025, "
                "suivis 30 semaines depuis leur rentrée. Aucun étudiant réel ; identifiants pseudonymisés. Le "
                "tableau de bord montre la cohorte 2025.")
    st.subheader("Modèles et validation")
    st.markdown("Les modèles sont appris sur la cohorte **2024** et évalués sur la cohorte **2025**, jamais vue "
                "pendant l'apprentissage : modèle de **Cox** sur les variables de la rentrée (risque d'ici la "
                "semaine 30) et **gradient boosting** à temps discret (signal de la semaine suivante).")
    mesures = donnees()["mesures"]
    st.dataframe(pd.DataFrame({
        "Modèle": mesures["modele"],
        "C-index": mesures["c_index"].map(lambda v: nombre(v, 3)),
        "Brier intégré": mesures["brier_integre"].map(lambda v: nombre(v, 3)),
        "Écart de calibration à 20 semaines (points)": mesures["ecart_calibration"].map(
            lambda v: "—" if pd.isna(v) else nombre(100 * v)),
    }), hide_index=True, width="stretch")
    cox = mesures.set_index("modele").loc["Cox"]
    st.caption(f"C-index du Cox : {nombre(cox['c_index'], 2)} (0,5 = hasard, 1 = classement parfait) : le modèle "
               "classe mieux que le hasard, sans plus ; il sert à prioriser des entretiens, pas à prédire le sort "
               "d'un étudiant. Brier intégré : erreur moyenne des probabilités (plus bas = mieux), à comparer à la "
               "référence sans variable. Écart de calibration : écart moyen, en points de pourcentage, entre le "
               f"risque prédit et le risque observé à 20 semaines ({nombre(100 * cox['ecart_calibration'])} points "
               "pour le Cox).")
    st.subheader("Fiches d'entretien (LLM)")
    st.markdown(
        f"À la semaine {config.SEMAINE_FICHES}, pour chaque étudiant dont le risque atteint "
        f"{config.SEUIL_DEFAUT_TABLEAU_PCT} %, un LLM (Gemini) a rédigé une fiche courte, enregistrée dans le "
        "dépôt : le tableau de bord ne l'appelle jamais. Le LLM reçoit une liste fermée de champs, sans identifiant "
        "ni texte libre ; ces entrées restent des données **pseudonymisées** (D-65 à D-67). Les fiches affichées "
        f"sont celles du prompt {config.VERSION_PROMPT} (LL-02, D-69) ; celles de la version 1 sont gardées dans le "
        "dépôt pour la comparaison. Chaque fiche est contrôlée automatiquement (nombres présents dans l'entrée, mots "
        "interdits, actions d'une liste fermée) et porte un avertissement fixe :")
    st.caption(config.AVERTISSEMENT_FICHE)
    st.subheader("Limites principales")
    st.markdown(
        "- Les facteurs sont des **associations** issues d'un modèle prédictif, pas des causes.\n"
        "- Le C-index est modeste : beaucoup d'étudiants signalés ne décrochent pas, et l'inverse.\n"
        "- Le risque restant baisse au fil des semaines : un même seuil signale de moins en moins d'étudiants.\n"
        "- Les fiches sont rédigées pour la semaine 8 seulement et restent à vérifier par le conseiller.\n"
        "- Le filtre par filière est un filtre d'affichage : il choisit les étudiants montrés sans changer leur "
        "risque, et l'effet du tutorat n'est pas filtré (il est estimé sur toute la promotion).\n"
        "- Données synthétiques : les résultats ne valent pas pour une vraie promotion.")
    st.subheader("Tout régénérer")
    st.code("python run_all.py", language="bash")
    st.caption("Depuis la racine du dépôt : nettoyage, bases de survie, modèles, analyse causale et entrées des "
               "fiches (aucune clé d'API nécessaire). Le tableau de bord relit ensuite ces fichiers.")


# ===========================================================================
# Programme principal
# ===========================================================================

st.set_page_config(page_title="Horizon — décrochage et tutorat", layout="wide")
styler_figures()
st.markdown(CSS, unsafe_allow_html=True)
page_choisie, semaine_choisie, seuil_choisi, filieres_choisies = barre_laterale()
if page_choisie == config.PAGE_VUE_ENSEMBLE:
    page_vue_ensemble(semaine_choisie, seuil_choisi, filieres_choisies)
elif page_choisie == PAGE_RISQUE:
    page_risque(semaine_choisie, seuil_choisi, filieres_choisies)
elif page_choisie == PAGE_FICHE:
    page_fiche(semaine_choisie, seuil_choisi, filieres_choisies)
elif page_choisie == PAGE_EFFET:
    page_effet()
else:
    page_a_propos()
