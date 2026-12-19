"""Coûts des décisions et des trajets sur des réseaux de taille croissante."""
import csv
from mesures import mesurer
from reseau import Reseau
from urgences import generer, Medecin


def orienter(lot):
    medecin = Medecin()
    for visite in lot:
        medecin.orienter(visite, "Observation")
    for _ in lot:
        medecin.annuler()


def construire_reseau(n):
    # Une chaîne et des raccourcis plus chers génèrent des entrées obsolètes.
    services = [()] * n
    services[-1] = ("Cible",)
    graphe = Reseau(services)
    for i in range(n - 1):
        graphe.relier(i, i + 1, 1)
        if i + 2 < n:
            graphe.relier(i, i + 2, 3)
    return graphe


if __name__ == "__main__":
    with open("complements.csv", "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier)
        sortie.writerow(["n", "orienter_annuler_ms", "trajet_ms", "apres_coupure_ms"])
        for n in (100, 1000, 10000, 100000):
            lot = generer(n)
            graphe = construire_reseau(n)
            temps = mesurer(lambda: orienter(lot))
            assert graphe.trajet(0, "Cible")[0] == n - 1
            avant = mesurer(lambda: graphe.trajet(0, "Cible"))
            graphe.couper(0, 1)
            assert graphe.trajet(0, "Cible")[0] == n
            apres = mesurer(lambda: graphe.trajet(0, "Cible"))
            sortie.writerow([n, temps, avant, apres])
            print(n, temps, avant, apres)

