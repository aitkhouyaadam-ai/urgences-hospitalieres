"""Démonstration reproductible des huit défis."""
import argparse
import csv
from reseau import exemple
from structures import selection
from urgences import Medecin, generer, priorite, par_files, simuler, planifier


def demonstration(n, medecins, lits, graine):
    visites = generer(n, graine)
    # Comparaison sur un lot fermé, sans tenir compte des soins en cours.
    lot = visites[:100]
    premier = selection(lot, priorite)[0]
    print("Premier rang sur le lot témoin (parcours / files) :", premier.rang,
          next(par_files(lot)).rang)
    medecin = Medecin()
    initial = premier.service
    medecin.orienter(premier, "Observation")
    medecin.annuler()
    print("Orientation annulée :", initial, "-> Observation ->", premier.service)

    # Le planning est une proposition sans effet sur les soins simulés.
    lot = [v for v in visites if v.arrivee <= visites[0].arrivee + 60]
    acceptes, reportes = planifier(lot, medecins, lits, lot[-1].arrivee)
    print("Lot de la première heure :", len(acceptes), "retenus,", len(reportes), "à réévaluer")
    for v, equipe, debut, fin in acceptes[:5]:
        print(f"  Visite {v.rang}, équipe {equipe + 1}, minutes {debut}-{fin}, limite {v.echeance}")

    centre = simuler(visites, medecins, lits)
    dossier = centre.index.chercher(visites[0].identifiant)
    print("Recherche par identifiant puis numéro :", centre.arbre.chercher(dossier.numero))
    print("Hauteur ABR :", centre.arbre.hauteur, "Charge :", round(centre.index.charge, 3))
    print("Premiers numéros dans l'ordre :", [d.numero for d in centre.arbre.parcours()][:5])
    print("Attente maximale :", max(v.attente for v in visites), "min")
    with open("bilan.csv", "w", encoding="utf-8-sig", newline="") as fichier:
        sortie = csv.writer(fichier, delimiter=";")
        sortie.writerow(["Service", "Attente", "Rang", "Identifiant", "Gravité",
                         "Arrivée", "Début", "Fin", "Échéance"])
        for v in centre.bilan():
            sortie.writerow([v.service, v.attente, v.rang, v.identifiant, v.gravite,
                             v.arrivee, v.debut, v.debut + v.duree, v.echeance])
    print(n, "visites exportées dans bilan.csv")
    reseau = exemple()
    for etape in ("Avant", "Après"):
        minutes, chemin = reseau.trajet(0, "Chirurgie")
        print(etape, "coupure B-C :", " -> ".join("ABCD"[i] for i in chemin), minutes, "min")
        if etape == "Avant":
            reseau.couper(1, 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--patients", type=int, default=300)
    parser.add_argument("--medecins", type=int, default=8)
    parser.add_argument("--lits", type=int, default=10)
    parser.add_argument("--graine", type=int, default=42)
    args = parser.parse_args()
    if not 1 <= args.patients <= 100000 or min(args.medecins, args.lits) < 1:
        parser.error("Choisir 1 à 100000 visites et au moins un médecin et un lit.")
    demonstration(args.patients, args.medecins, args.lits, args.graine)

