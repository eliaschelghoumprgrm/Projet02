"""Historique des prédictions, enregistré dans un fichier CSV."""
from __future__ import annotations

import csv
import os
from datetime import datetime

# Historique des prédictions, enregistré dans un fichier CSV
class Historique:

    """Ajoute et relit les prédictions dans un fichier CSV."""

    def __init__(self, chemin: str, colonnes: list[str]) -> None:

        """Reçoit le chemin du fichier et les noms des colonnes d'entrée."""

        self._chemin = chemin
        self._entetes = ["date"] + list(colonnes) + ["temps_predit_s"]

    @property
    def entetes(self) -> list[str]:

        """Noms des colonnes du fichier."""

        return list(self._entetes)

    def ajouter(self, valeurs: dict, temps_predit: float) -> None:

        """Ajoute une prédiction à la fin du fichier  et le crée au besoin"""

        nouveau = not os.path.exists(self._chemin)
        dossier = os.path.dirname(self._chemin)

        if dossier:
            os.makedirs(dossier, exist_ok=True)

        ligne = {
                 "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
                 "temps_predit_s": round(temps_predit, 2), ** valeurs
                 }
        
        with open(self._chemin, "a", newline="", encoding="utf-8") as fichier:
            ecrivain = csv.DictWriter(fichier, fieldnames=self._entetes, extrasaction="ignore")

            if nouveau:
                ecrivain.writeheader()

            ecrivain.writerow(ligne)

    def lire(self) -> list[dict]:

        """Renvoie les prédictions, de la plus récente à la plus ancienne.
           Renvoie une liste vide si le fichier n'existe pas encore.
        """

        if not os.path.exists(self._chemin):
            return []
        
        with open(self._chemin, newline="", encoding="utf-8") as fichier:
            lignes = list(csv.DictReader(fichier))

        return sorted(lignes, key=lambda ligne: ligne["date"], reverse=True)



    def __len__(self) -> int:
        """Nombre de prédictions enregistrées."""
        return len(self.lire())
