"""Graphiques Matplotlib du projet (renvoient une Figure, sans l'afficher)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from donnees import CIBLE


def figure_exploration(df: pd.DataFrame) -> Figure:
    """Meilleur temps au 100 m libre selon l'année, hommes et femmes."""
    figure = Figure(figsize=(8, 4.5))
    axe = figure.add_subplot()
    epreuve = df[(df["distance_m"] == 100) & (df["nage"] == "Libre") & (df["relais"] == "Non")]
    for genre, couleur in (("Hommes", "tab:blue"), ("Femmes", "tab:red")):
        meilleurs = epreuve[epreuve["genre"] == genre].groupby("annee")[CIBLE].min()
        axe.plot(meilleurs.index, meilleurs.values, "o-", color=couleur, label=genre)
    axe.set_title("100 m libre : meilleur temps aux Jeux olympiques (1912-2020)")
    axe.set_xlabel("Année des Jeux")
    axe.set_ylabel("Temps (secondes)")
    axe.grid(alpha=0.3)
    axe.legend()
    figure.tight_layout()
    return figure


def figure_predit_contre_reel(y_reel: np.ndarray, y_predit: np.ndarray) -> Figure:
    """Nuage « temps prédit contre temps réel » sur l'ensemble de test."""
    figure = Figure(figsize=(6, 6))
    axe = figure.add_subplot()
    axe.scatter(y_reel, y_predit, s=10, alpha=0.5, label="Courses du test")
    limite = [0, max(np.max(y_reel), np.max(y_predit)) * 1.05]
    axe.plot(limite, limite, "k--", label="Prédiction parfaite")
    axe.set_title("Temps prédit contre temps réel (ensemble de test)")
    axe.set_xlabel("Temps réel (s)")
    axe.set_ylabel("Temps prédit (s)")
    axe.legend()
    figure.tight_layout()
    return figure


def dessiner_prediction(figure: Figure, epreuve: pd.DataFrame, annee: float,
                        temps_predit: float, titre: str) -> None:
    """Dessine les vrais temps d'une épreuve par année et la prédiction (étoile rouge)."""
    figure.clear()
    axe = figure.add_subplot()
    if len(epreuve) > 0:
        axe.scatter(epreuve["annee"], epreuve[CIBLE], s=14, alpha=0.6,
                    label="Résultats réels (finales)")
    axe.scatter([annee], [temps_predit], s=220, marker="*", color="red",
                zorder=3, label="Prédiction")
    axe.set_title(titre, fontsize=10)
    axe.set_xlabel("Année des Jeux")
    axe.set_ylabel("Temps (secondes)")
    axe.grid(alpha=0.3)
    axe.legend(fontsize=8)
    figure.tight_layout()
