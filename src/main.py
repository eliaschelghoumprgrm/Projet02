"""Point d'entrée.

    python src/main.py              lance l'application (entraîne le modèle s'il manque)
    python src/main.py --entrainer  ré-entraîne le modèle puis lance l'application
"""
from __future__ import annotations

import argparse
import os
import sys

from donnees import RACINE, JeuDeDonnees
from entrainement import DOSSIER_MODELES, afficher_resultats, entrainer_et_sauvegarder
from exceptions import FichierIntrouvableError, ProjetErreur
from historique import Historique
from modele import NOM_MODELE, ModeleNatation

CHEMIN_HISTORIQUE = os.path.join(RACINE, "donnees", "historique_predictions.csv")


def preparer_modele(jeu: JeuDeDonnees, forcer: bool) -> ModeleNatation:
    """Charge le modèle sauvegardé, ou l'entraîne s'il n'existe pas (ou si forcer)."""
    if not forcer and os.path.exists(os.path.join(DOSSIER_MODELES, NOM_MODELE)):
        try:
            return ModeleNatation.charger(DOSSIER_MODELES)
        except FichierIntrouvableError:
            print("Métadonnées manquantes : ré-entraînement.")
    print("Entraînement du modèle...")
    modele = entrainer_et_sauvegarder(jeu)
    afficher_resultats(jeu, modele)
    return modele


def main() -> None:
    """Prépare les données et le modèle, puis ouvre la fenêtre."""
    parseur = argparse.ArgumentParser(description="Prédiction de temps de natation olympique")
    parseur.add_argument("--entrainer", action="store_true", help="ré-entraîne le modèle")
    parseur.add_argument("--sans-interface", action="store_true",
                         help="entraîne et affiche les résultats sans ouvrir la fenêtre")
    arguments = parseur.parse_args()

    try:
        jeu = JeuDeDonnees().charger()
        modele = preparer_modele(jeu, arguments.entrainer or arguments.sans_interface)
    except ProjetErreur as erreur:
        print(f"Erreur : {erreur}")
        sys.exit(1)

    if arguments.sans_interface:
        return
    from interface import Application   # importé ici : les tests et la CI n'ont pas besoin de Tkinter
    Application(modele, jeu, Historique(CHEMIN_HISTORIQUE, modele.colonnes)).mainloop()


if __name__ == "__main__":
    main()
