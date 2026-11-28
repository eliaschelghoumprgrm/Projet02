# Journal d'utilisation de l'IA

| Outil | Ce que nous avons demandé | Réponse reçue | Vérification faite | Décision |
|---|---|---|---|---|
| Claude | Proposer des jeux de données qui respectent les critères de l'énoncé | Plusieurs pistes (assurance, Seoul Bike Sharing, Vehicle Dataset 2024, NHL, salaires, etc.) | Lecture des pages Kaggle et UCI, vérification de la licence et du nombre de lignes | Modifié : aucune piste gardée telle quelle, nous avons choisi nous-mêmes le jeu Olympic Swimming (licence CC0 vérifiée sur Kaggle) |
| Claude | Analyser le jeu « USA House Prices » | La description parle des marchés de Sydney et Melbourne | Ouverture du CSV : toutes les maisons sont dans l'État de Washington (Seattle, 2014) | Rejeté : la vérification a montré une provenance floue, ce qui a changé notre décision |
| Claude | Le jeu « Global EV Sales » convient-il ? | Il ne respecte pas le critère « une colonne par variable » | Relecture du critère Format de l'énoncé et des colonnes du fichier (`parameter`, `value`) | Rejeté |
| Claude | Générer la structure du projet, certains éléments de code et quelques tests | Structure des dossiers, une partie du code et quelques tests pytest | Relecture, exécution de `pytest` (35 tests) et de l'application ; nous avons ensuite refait le design de l'interface et ajouté des commentaires | Modifié |
| Claude | Convertir les temps du CSV, qui ont plusieurs formats | Fonction `convertir_temps` | Tests pytest sur chaque format trouvé dans le fichier (`51.98`, `1:53.27`, `00:01:04.93`, `22:36.4est`) | Gardé |
| Claude | Calculer la RMSE avec NumPy | Fonction `rmse` vectorisée | Test qui compare le résultat avec `mean_squared_error` de scikit-learn | Gardé |
| Claude | Vérifier l'interface après notre refonte du design | La fenêtre était trop basse : le message d'erreur était caché | Test dans l'application avec l'année 2032 : le message rouge n'apparaissait pas avant la correction | Modifié : fenêtre agrandie à 820 px de haut |
