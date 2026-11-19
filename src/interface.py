from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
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

# Palette de couleur
MARINE = "#0B2A4A"        
MARINE_CLAIR = "#17426E"  
ABYSSE = "#06182B"        
AQUA = "#22C3D6"         
AQUA_FONCE = "#15A5B7"
OR = "#F5B731"           
BRUME = "#EAF4F8"         
BLANC = "#FFFFFF"
TEXTE_PALE = "#A9C4DA"    
ERREUR = "#FF8F85"


class Application(tk.Tk):

    """Fenêtre principale : 
    Contient le modèle (et ses variables), le jeu de données (pour le graphique) et l'historique.
    """

    def __init__(self, modele: ModeleNatation, jeu: JeuDeDonnees, historique: Historique) -> None:
        
        """Construit la fenêtre à partir des variables du modèle."""

        super().__init__()
        self._modele = modele
        self._jeu = jeu
        self._historique = historique
        self._champs: dict[str, tk.Variable] = {}

        self.title("Natation olympique : prédiction du temps d'une course")
        self.geometry("1120x740")
        self.minsize(1000, 700)
        self.configure(bg=BRUME)


        self._polices = {
            "titre": (self._choisir_police("Segoe UI Semibold", "Avenir Next", "Helvetica Neue", "Helvetica"), 17, "bold"),
            "texte": (self._choisir_police("Segoe UI", "Avenir Next", "Helvetica Neue", "Helvetica"), 10),
            "petit": (self._choisir_police("Segoe UI", "Avenir Next", "Helvetica Neue", "Helvetica"), 9),
            "chrono": (self._choisir_police("Consolas", "Menlo", "DejaVu Sans Mono", "Courier"), 38, "bold"),
        }

        self._appliquer_styles()
        self._construire_bandeau()
        self._construire_formulaire()
        self._construire_graphique()

    def _choisir_police(self, *candidats: str) -> str:

        """Première police disponible parmi les candidates."""

        disponibles = set(tkfont.families(self))
        return next((c for c in candidats if c in disponibles), "TkDefaultFont")

    def _appliquer_styles(self) -> None:

        """Définit les styles ttk (thème clam, entièrement recoloré)."""

        s = ttk.Style(self)
        s.theme_use("clam")
        texte, petit = self._polices["texte"], self._polices["petit"]

        s.configure("Lateral.TFrame", background=MARINE)
        s.configure("Lateral.TLabel", background=MARINE, foreground=BLANC, font=texte)
        s.configure("Titre.Lateral.TLabel", font=self._polices["titre"])
        s.configure("Aide.Lateral.TLabel", foreground=TEXTE_PALE, font=petit)

        s.configure("TEntry", fieldbackground=BLANC, foreground=MARINE, insertcolor=MARINE, ordercolor=MARINE_CLAIR, lightcolor=MARINE_CLAIR, darkcolor=MARINE_CLAIR, padding=5)
        s.map("TEntry", bordercolor=[("focus", AQUA)], lightcolor=[("focus", AQUA)], darkcolor=[("focus", AQUA)])
        
        s.configure("TCombobox", fieldbackground=BLANC, background=BLANC, foreground=MARINE, arrowcolor=MARINE, bordercolor=MARINE_CLAIR, lightcolor=MARINE_CLAIR,darkcolor=MARINE_CLAIR, padding=5)
        s.map("TCombobox", fieldbackground=[("readonly", BLANC)], selectbackground=[("readonly", BLANC)], selectforeground=[("readonly", MARINE)], bordercolor=[("focus", AQUA)], arrowcolor=[("active", AQUA_FONCE)])
        
        self.option_add("*TCombobox*Listbox.background", BLANC)
        self.option_add("*TCombobox*Listbox.foreground", MARINE)
        self.option_add("*TCombobox*Listbox.selectBackground", AQUA)
        self.option_add("*TCombobox*Listbox.selectForeground", MARINE)

        s.configure("Principal.TButton", background=AQUA, foreground=MARINE, borderwidth=0, focusthickness=0, padding=(12, 9), font=(texte[0], 11, "bold"))
        s.map("Principal.TButton", background=[("active", AQUA_FONCE), ("pressed", AQUA_FONCE)])
        
        s.configure("Discret.TButton", background=MARINE, foreground=TEXTE_PALE, bordercolor=MARINE_CLAIR, lightcolor=MARINE_CLAIR, darkcolor=MARINE_CLAIR, focusthickness=0, padding=(12, 7), font=texte)
        s.map("Discret.TButton", background=[("active", MARINE_CLAIR)], foreground=[("active", BLANC)])

        s.configure("Treeview", background=BLANC, fieldbackground=BLANC, foreground=MARINE, rowheight=26, borderwidth=0, font=texte)
        s.configure("Treeview.Heading", background=MARINE, foreground=BLANC, relief="flat", padding=6, font=(texte[0], 10, "bold"))
        s.map("Treeview.Heading", background=[("active", MARINE_CLAIR)])
        s.map("Treeview", background=[("selected", AQUA)], foreground=[("selected", MARINE)])


    def _construire_bandeau(self) -> None:

        """Bande décorative en haut de la fenêtre"""

        self._ligne_eau = tk.Canvas(self, height=14, bg=MARINE, highlightthickness=0)
        self._ligne_eau.pack(side=tk.TOP, fill=tk.X)
        self._ligne_eau.bind("<Configure>", self._dessiner_ligne_eau)

    def _dessiner_ligne_eau(self, evenement: tk.Event) -> None:

        """Alterne flotteurs aqua, blancs et or """

        self._ligne_eau.delete("all")
        couleurs = (AQUA, BLANC, OR, BLANC)
        pas = 28
        for i, x in enumerate(range(0, evenement.width + pas, pas)):
            self._ligne_eau.create_rectangle(x, 3, x + pas - 6, 11, fill=couleurs[i % 4],
                                             outline="")



    def _construire_formulaire(self) -> None:

        """Paramètres (pays, type de nage, longueur, etc)"""

        cadre = ttk.Frame(self, style="Lateral.TFrame", padding=(20, 18))
        cadre.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(cadre, text="Décrivez la course", style="Titre.Lateral.TLabel").pack(anchor="w")
        ttk.Label(cadre, text="Le modèle estime le temps du nageur ou du relais.", style="Aide.Lateral.TLabel", wraplength=270).pack(anchor="w", pady=(2, 14))

        for variable in self._modele.variables:
            ttk.Label(cadre, text=variable.libelle, style="Lateral.TLabel").pack(anchor="w")
            texte = tk.StringVar(value=VALEURS_PAR_DEFAUT.get(variable.nom, ""))

            if isinstance(variable, VariableCategorielle):
                champ = ttk.Combobox(cadre, textvariable=texte, values=variable.valeurs, state="readonly", width=28)
                aide = ""

            else:
                champ = ttk.Entry(cadre, textvariable=texte, width=30)
                aide = f"entre {variable.minimum:g} et {variable.maximum:g}"

                if variable.nom == "distance_m":
                    aide += " (relais 4x100 = 400)"

            champ.pack(anchor="w", pady=(2, 0 if aide else 9))

            if aide:
                ttk.Label(cadre, text=aide, style="Aide.Lateral.TLabel").pack(
                    anchor="w", pady=(2, 8))
                
            self._champs[variable.nom] = texte

        ttk.Button(cadre, text="Prédire", style="Principal.TButton", command=self._predire).pack(fill=tk.X, pady=(6, 6))
        ttk.Button(cadre, text="Voir l'historique", style="Discret.TButton", command=self._ouvrir_historique).pack(fill=tk.X)

        # Temps estimé
        tableau = tk.Frame(cadre, bg=ABYSSE, highlightthickness=1, highlightbackground=MARINE_CLAIR)

        tableau.pack(fill=tk.X, pady=(18, 0))

        tk.Label(tableau, text="Temps estimé", bg=ABYSSE, fg=TEXTE_PALE, font=self._polices["petit"]).pack(anchor="w", padx=14, pady=(10, 0))

        self._resultat = tk.Label(tableau, text="-:--.--", bg=ABYSSE, fg=OR, font=self._polices["chrono"])
        self._resultat.pack(anchor="w", padx=14)
        self._message = tk.Label(tableau, text="", bg=ABYSSE, fg=TEXTE_PALE, justify="left", anchor="w", wraplength=250, font=self._polices["petit"])
        self._message.pack(anchor="w", fill=tk.X, padx=14, pady=(0, 10))


    def _construire_graphique(self) -> None:

        """Graphique Matplotlib """
        zone = tk.Frame(self, bg=BRUME)
        zone.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=18, pady=18)

        carte = tk.Frame(zone, bg=BLANC, highlightthickness=1, highlightbackground="#CFE0EA")
        carte.pack(fill=tk.BOTH, expand=True)

        self._figure = Figure(figsize=(6, 5), facecolor=BLANC)

        axe = self._figure.add_subplot()
        axe.set_title("Le graphique apparaîtra après la première prédiction", color=MARINE, fontsize=11)
        axe.set_axis_off()

        self._canevas = FigureCanvasTkAgg(self._figure, master=carte)
        self._canevas.get_tk_widget().configure(bg=BLANC)
        self._canevas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


    def _saisies(self) -> dict[str, str]:

        """Texte saisi dans chaque champ"""

        return {nom: texte.get() for nom, texte in self._champs.items()}



    def _predire(self) -> None:
        """Valide les saisies, prédit, met à jour le graphique et l'historique."""

        try:
            valeurs = self._modele.valider_saisies(self._saisies())
            temps = self._modele.predire(self._saisies())   

        except ProjetErreur as erreur:
            self._resultat.config(text="-:--.--", fg=TEXTE_PALE)
            self._message.config(text=f"⚠ {erreur}", fg=ERREUR)

            return

        erreur_type = self._modele.metriques.get("rmse")

        self._resultat.config(text=formater_temps(temps), fg=OR)

        precision = (f"Erreur moyenne du modèle : environ ± {erreur_type:.1f} s." if erreur_type else "")

        self._message.config(text=f"({temps:.2f} secondes)\n{precision}", fg=TEXTE_PALE)

        epreuve = self._jeu.epreuve(valeurs["distance_m"], valeurs["nage"], valeurs["genre"], valeurs["relais"])

        titre = (f"{valeurs['distance_m']:g} m {valeurs['nage'].lower()}, "f"{valeurs['genre'].lower()}" + (", relais" if valeurs["relais"] == "Oui" else ""))
       
        if len(epreuve) == 0:
            titre += "\n(épreuve jamais disputée : prédiction peu fiable)"

        dessiner_prediction(self._figure, epreuve, valeurs["annee"], temps, titre)

        self._canevas.draw()
        self._historique.ajouter(valeurs, temps)



    def _ouvrir_historique(self) -> None:

        """Fenêtre secondaire qui affiche les prédictions passées"""

        fenetre = tk.Toplevel(self)
        fenetre.title("Historique des prédictions")
        fenetre.geometry("820x380")
        fenetre.configure(bg=BRUME)

        lignes = self._historique.lire()

        if not lignes:
            ttk.Label(fenetre, text="Aucune prédiction pour l'instant.", background=BRUME, foreground=MARINE, padding=24).pack()
            return

        colonnes = self._historique.entetes

        cadre = tk.Frame(fenetre, bg=BRUME, padx=12, pady=12)
        cadre.pack(fill=tk.BOTH, expand=True)
        
        tableau = ttk.Treeview(cadre, columns=colonnes, show="headings")
        tableau.tag_configure("pair", background="#F3F9FC")

        for colonne in colonnes:
            tableau.heading(colonne, text=colonne)
            tableau.column(colonne, width=100, anchor="center")

        for i, ligne in enumerate(lignes):
            tableau.insert("", tk.END, values=[ligne.get(c, "") for c in colonnes], tags=("pair",) if i % 2 else ())

        defilement = ttk.Scrollbar(cadre, orient="vertical", command=tableau.yview)
        tableau.configure(yscrollcommand=defilement.set)
        defilement.pack(side=tk.RIGHT, fill=tk.Y)
        tableau.pack(fill=tk.BOTH, expand=True)