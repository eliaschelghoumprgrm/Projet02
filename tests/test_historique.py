"""Tests de l'historique des prédictions."""
import os

from historique import Historique


def test_historique_vide(tmp_path):
    assert Historique(os.path.join(tmp_path, "h.csv"), ["annee"]).lire() == []


def test_ajouter_puis_lire(tmp_path):
    historique = Historique(os.path.join(tmp_path, "sous", "h.csv"), ["annee", "nage"])
    historique.ajouter({"annee": 2000, "nage": "Dos"}, 61.234)
    historique.ajouter({"annee": 2004, "nage": "Libre"}, 48.0)
    lignes = historique.lire()
    assert len(historique) == 2
    assert {l["nage"] for l in lignes} == {"Dos", "Libre"}
    assert lignes[0]["date"] >= lignes[1]["date"]
    assert float([l for l in lignes if l["nage"] == "Dos"][0]["temps_predit_s"]) == 61.23
