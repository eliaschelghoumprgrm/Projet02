"""Interface graphique Tkinter : elle appelle la logique, elle ne la contient pas."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from donnees import JeuDeDonnees, formater_temps
from exceptions import ProjetErreur
from graphiques import dessiner_prediction
from historique import Historique
from modele import ModeleNatation
from variables import VariableCategorielle

VALEURS_PAR_DEFAUT = {"annee": "2020", "distance_m": "100", "nage": "Libre",
                      "genre": "Hommes", "relais": "Non", "equipe": "USA"}


class Application(tk.Tk):
    """Fenêtre principale.

    Composition : l'application contient le modèle (et ses variables),
    le jeu de données (pour le graphique) et l'historique.
    """

    def __init__(self, modele: ModeleNatation, jeu: JeuDeDonnees, historique: Historique) -> None:
        """Construit la fenêtre à partir des variables du modèle."""
        super().__init__()
        self._modele = modele
        self._jeu = jeu
        self._historique = historique
        self._champs: dict[str, tk.Variable] = {}

        self.title("Natation olympique : prédiction du temps d'une course")
        self.geometry("1050x680")
        self.minsize(950, 640)
        self._construire_formulaire()
        self._construire_graphique()

    def _construire_formulaire(self) -> None:
        """Un champ par variable : liste déroulante ou champ numérique."""
        cadre = ttk.Frame(self, padding=16)
        cadre.pack(side=tk.LEFT, fill=tk.Y)
        ttk.Label(cadre, text="Décrivez la course", font=("Helvetica", 15, "bold")).pack(anchor="w")
        ttk.Label(cadre, text="Le modèle estime le temps du nageur ou du relais.",
                  foreground="gray").pack(anchor="w", pady=(0, 12))

        for variable in self._modele.variables:
            ttk.Label(cadre, text=variable.libelle).pack(anchor="w")
            texte = tk.StringVar(value=VALEURS_PAR_DEFAUT.get(variable.nom, ""))
            if isinstance(variable, VariableCategorielle):
                champ = ttk.Combobox(cadre, textvariable=texte, values=variable.valeurs,
                                     state="readonly", width=26)
                aide = ""
            else:
                champ = ttk.Entry(cadre, textvariable=texte, width=28)
                aide = f"entre {variable.minimum:g} et {variable.maximum:g}"
                if variable.nom == "distance_m":
                    aide += " (relais 4x100 = 400)"
            champ.pack(anchor="w", pady=(0, 0 if aide else 8))
            if aide:
                ttk.Label(cadre, text=aide, foreground="gray", font=("Helvetica", 9)).pack(
                    anchor="w", pady=(0, 6))
            self._champs[variable.nom] = texte

        ttk.Button(cadre, text="Prédire", command=self._predire).pack(fill=tk.X, pady=(8, 4))
        ttk.Button(cadre, text="Voir l'historique", command=self._ouvrir_historique).pack(fill=tk.X)

        self._resultat = ttk.Label(cadre, text="", font=("Helvetica", 16, "bold"), wraplength=260)
        self._resultat.pack(anchor="w", pady=(16, 4))
        self._message = ttk.Label(cadre, text="", wraplength=260)
        self._message.pack(anchor="w")

    def _construire_graphique(self) -> None:
        """Zone de droite : graphique Matplotlib intégré."""
        self._figure = Figure(figsize=(6, 5))
        axe = self._figure.add_subplot()
        axe.set_title("Le graphique apparaîtra après la première prédiction")
        axe.set_axis_off()
        self._canevas = FigureCanvasTkAgg(self._figure, master=self)
        self._canevas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True,
                                           padx=8, pady=8)

    def _saisies(self) -> dict[str, str]:
        """Texte actuellement saisi dans chaque champ."""
        return {nom: texte.get() for nom, texte in self._champs.items()}

    def _predire(self) -> None:
        """Valide les saisies, prédit, met à jour le graphique et l'historique."""
        try:
            valeurs = self._modele.valider_saisies(self._saisies())
            temps = self._modele.predire(self._saisies())   # valide aussi les saisies
        except ProjetErreur as erreur:
            self._resultat.config(text="", foreground="black")
            self._message.config(text=f"⚠ {erreur}", foreground="red")
            return

        erreur_type = self._modele.metriques.get("rmse")
        self._resultat.config(text=f"Temps estimé : {formater_temps(temps)}", foreground="black")
        precision = (f"Erreur moyenne du modèle : environ ± {erreur_type:.1f} s."
                     if erreur_type else "")
        self._message.config(text=f"({temps:.2f} secondes)\n{precision}", foreground="gray")

        epreuve = self._jeu.epreuve(valeurs["distance_m"], valeurs["nage"],
                                    valeurs["genre"], valeurs["relais"])
        titre = (f"{valeurs['distance_m']:g} m {valeurs['nage'].lower()}, "
                 f"{valeurs['genre'].lower()}" + (", relais" if valeurs["relais"] == "Oui" else ""))
        if len(epreuve) == 0:
            titre += "\n(épreuve jamais disputée : prédiction peu fiable)"
        dessiner_prediction(self._figure, epreuve, valeurs["annee"], temps, titre)
        self._canevas.draw()
        self._historique.ajouter(valeurs, temps)

    def _ouvrir_historique(self) -> None:
        """Fenêtre secondaire qui affiche les prédictions passées."""
        fenetre = tk.Toplevel(self)
        fenetre.title("Historique des prédictions")
        fenetre.geometry("800x350")
        lignes = self._historique.lire()
        if not lignes:
            ttk.Label(fenetre, text="Aucune prédiction pour l'instant.", padding=20).pack()
            return
        colonnes = self._historique.entetes
        tableau = ttk.Treeview(fenetre, columns=colonnes, show="headings")
        for colonne in colonnes:
            tableau.heading(colonne, text=colonne)
            tableau.column(colonne, width=100, anchor="center")
        for ligne in lignes:
            tableau.insert("", tk.END, values=[ligne.get(c, "") for c in colonnes])
        tableau.pack(fill=tk.BOTH, expand=True)
