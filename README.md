# Projet 2 : prédire le temps d'une course de natation olympique

INF1007, Projet 2 (A2026). Équipe : Elias Chelghoum et Yassine Guendoul.
Dépôt : https://github.com/eliaschelghoumprgrm/Projet02

## Description

Notre projet consiste à estimer le temps que prendrait un nageur olympique (ou une équipe de relais) pour nager une épreuve aux Jeux olympiques.

L'utilisateur choisit six caractéristiques : l'année des Jeux, la distance, la nage, la catégorie (hommes ou femmes), le fait que ce soit un relais ou non, et le pays. L'application affiche le temps estimé, un graphique qui place la prédiction (étoile rouge) parmi les vrais résultats olympiques de la même épreuve, et garde chaque prédiction dans un historique.

C'est un problème de **régression** : la cible est le temps en secondes.

## Source et licence des données

Olympic Swimming History (1912 to 2020), datasciencedonut, Kaggle :
https://www.kaggle.com/datasets/datasciencedonut/olympic-swimming-1912-to-2020

La licence de ce jeu de données est **CC0 : Public Domain** : on peut l'utiliser et le redistribuer librement. Le fichier est donc inclus dans `donnees/` (moins de 25 Mo).

Le jeu de données couvre les finales de natation olympique de 1912 à 2020 : 4 359 lignes, une par nageur ou équipe de relais, et 10 colonnes. Il inclut tous les types de nage (libre, dos, brasse, papillon, quatre nages), ainsi que les épreuves de relais en plus des épreuves individuelles.

## Installation

```
pip install -r requirements.txt
```

Tkinter est inclus avec Python.

## Lancement

```
python src/main.py                   # ouvre l'application
python src/main.py --entrainer       # ré-entraîne le modèle, puis ouvre l'application
python src/main.py --sans-interface  # entraîne et affiche les résultats seulement
```

Au premier lancement, le modèle est entraîné puis sauvegardé dans `modeles/`. Les lancements suivants le rechargent sans le ré-entraîner.

Tests et couverture :

```
pytest
coverage run -m pytest
coverage report
```

## Structure du code

```
src/
├── main.py           point d'entrée
├── exceptions.py     exceptions personnalisées (DonneeInvalideError, etc.)
├── variables.py      Variable (abstraite) -> VariableNumerique, VariableCategorielle
├── donnees.py        lecture du CSV, conversion des temps, nettoyage, classe JeuDeDonnees
├── modele.py         classe ModeleNatation, métriques RMSE et R² en NumPy, sauvegarde
├── entrainement.py   séparation, entraînement, évaluation, comparaison, figures
├── graphiques.py     graphiques Matplotlib
├── historique.py     classe Historique (CSV des prédictions)
└── interface.py      classe Application (Tkinter + Matplotlib)
tests/                tests pytest (logique seulement, pas l'interface)
figures/              graphiques enregistrés avec savefig
modeles/              modèle sauvegardé (joblib) et métadonnées (JSON)
```

Conception orientée objet :

- **Héritage et polymorphisme** : `VariableNumerique` et `VariableCategorielle` héritent de `Variable` (classe abstraite) et redéfinissent `valider()`. Le modèle valide chaque saisie avec `variable.valider(...)` sans savoir de quel type elle est.
- **Composition** : `ModeleNatation` contient ses variables ; `Application` contient le modèle, le jeu de données et l'historique.
- **Encapsulation** : attributs protégés (`_pipeline`, `_variables`, `_df`) exposés par des propriétés.
- **Méthodes spéciales** : `__str__`, `__repr__`, `__eq__`, `__len__`.

## Préparation des données

- `Athlete` retirée : ce sont des noms (données personnelles).
- `Rank` retirée : le classement n'est connu qu'après la course (ce serait tricher).
- `Location` retirée : une seule ville par année, donc redondante avec `Year`.
- `Results` converti en secondes. Le fichier mélange plusieurs formats (`51.98`, `1:53.27`, `00:01:04.930000`, `22:36.4est`).
- Lignes sans temps retirées (« Did not start », « Did not finish », « Disqualified », vide).
- Distances converties en nombres ; un relais `4x200` devient 800 m au total.
- Codes de pays harmonisés (`NL`/`NLD` -> `NED`, `NZ` -> `NZL`, `ZAF` -> `RSA`, etc.). Les pays avec moins de 10 lignes sont regroupés dans « Autre ».
- Temps aberrants retirés : vitesse hors de 0,7 à 2,5 m/s (calcul vectorisé NumPy).

Après nettoyage : 4 230 courses gardées, 129 retirées.

## Résultat du modèle

Modèle retenu : **forêt aléatoire** (`RandomForestRegressor` de scikit-learn, 100 arbres, `min_samples_leaf=2`). Séparation 80 % entraînement / 20 % test avec `random_state=42`.

Métriques : **RMSE** (l'erreur typique, en secondes) et **R²**. La référence prédit toujours la moyenne des temps d'entraînement.

| Modèle | RMSE (test) | R² (test) |
|---|---|---|
| Référence (moyenne des temps) | 226,27 s | 0,000 |
| Régression linéaire (comparaison) | 29,54 s | |
| **Forêt aléatoire (retenue)** | **6,13 s** | **0,999** |

La forêt se trompe 37 fois moins que la référence et environ 5 fois moins que la régression linéaire, qui ne capte pas les combinaisons d'effets (par exemple, la brasse ralentit davantage sur les longues distances).

Limites :

- La **distance** explique à elle seule 97 % de la prédiction (importance des variables) : un 1500 m est forcément plus long qu'un 50 m. Le R² très élevé vient surtout de là ; le pays n'apporte presque rien.
- Les données s'arrêtent en 2020. Une forêt aléatoire ne prolonge pas une tendance : pour 2024 ou 2028, elle répondrait comme pour 2020. L'interface refuse donc les années hors de 1912-2020.
- Ce sont seulement des finales olympiques : le modèle ne s'applique pas à un nageur amateur.
- Une épreuve qui n'a jamais été disputée (par exemple un 50 m dos ou un relais de 100 m) n'a aucun vrai résultat pour comparer : la prédiction est alors une simple estimation.

## Couverture de tests

35 tests pytest (cas usuels, limites et erreurs). Couverture de la logique : **88 %** (`coverage report`). L'interface (`interface.py`) et le point d'entrée (`main.py`) sont exclus de la mesure, comme le permet l'énoncé.

## Outil du chapitre 7

- **Générateur** : `lire_csv_par_blocs()` (donnees.py) lit le CSV morceau par morceau avec `yield` au lieu de tout charger d'un coup.
- **Décorateur** : `@chronometrer` (modele.py) affiche la durée de l'entraînement.
- **Lambda** : clé de tri des pays (« Autre » à la fin) et de l'historique (par date).

## Documentation consultée

- pandas, `read_csv` (paramètre `chunksize`) : https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html
- scikit-learn, `RandomForestRegressor` : https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
- scikit-learn, `ColumnTransformer` et `OneHotEncoder` : https://scikit-learn.org/stable/modules/generated/sklearn.compose.ColumnTransformer.html
- Matplotlib dans Tkinter : https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html
- Tkinter (`ttk.Combobox`, `ttk.Treeview`) : https://docs.python.org/3/library/tkinter.ttk.html
