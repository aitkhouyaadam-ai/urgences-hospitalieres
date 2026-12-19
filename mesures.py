"""Écrire les mesures en CSV. Les vérifications sont hors chronomètre."""
import csv
from random import Random
from statistics import median
from time import perf_counter
from structures import ABR, Index, Tas, fusion, selection
from urgences import Dossier, generer, par_files, priorite, cle_bilan, planifier


def mesurer(operation):
    temps = []
    for _ in range(3):
        debut = perf_counter()
        resultat = operation()
        temps.append((perf_counter() - debut) * 1000)
        del resultat
    return round(median(temps), 4)


def essai(n):
    visites = generer(n)
    dossiers = [Dossier(v.identifiant, v.identifiant) for v in visites]

    def construire(sequence):
        arbre = ABR()
        for dossier in sequence:
            arbre.inserer(dossier)
        return arbre

    def indexer():
        table = Index(n)
        for dossier in dossiers:
            table.ajouter(dossier)
        return table

    def vider():
        tas = Tas(priorite)
        for v in visites:
            tas.ajouter(v)
        return [tas.retirer() for _ in visites]

    reference = sorted(visites, key=priorite)
    assert vider() == list(par_files(visites)) == reference
    table = indexer()
    assert all(table.chercher(d.identifiant) is d for d in dossiers)
    ligne = [n, mesurer(lambda: list(par_files(visites))), mesurer(vider),
             mesurer(lambda: construire(dossiers)), construire(dossiers).hauteur,
             mesurer(indexer), table.charge,
             mesurer(lambda: [table.chercher(d.identifiant) for d in dossiers]),
             mesurer(lambda: planifier(visites, 6, 5, visites[-1].arrivee))]
    if n <= 10000:
        assert selection(visites, priorite) == reference
        ligne.append(mesurer(lambda: selection(visites, priorite)))
    else:
        ligne.append("")
    # Attentes synthétiques indépendantes pour isoler le coût du bilan.
    hasard = Random(7)
    for v in visites:
        v.debut = v.arrivee + hasard.randrange(180)
    assert fusion(visites, cle_bilan) == sorted(visites, key=cle_bilan)
    ligne.append(mesurer(lambda: fusion(visites, cle_bilan)))
    if n <= 10000:
        ligne.append(mesurer(lambda: selection(visites, cle_bilan)))
    else:
        ligne.append("")
    if n <= 1000:
        croissants = [Dossier(i, i) for i in range(n)]
        ligne.extend([construire(croissants).hauteur, mesurer(lambda: construire(croissants))])
    else:
        ligne.extend(["", ""])
    return ligne


if __name__ == "__main__":
    with open("mesures.csv", "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier)
        sortie.writerow("n files_ms tas_ms abr_ms hauteur index_ms charge recherches_ms planning_ms naive_ms fusion_ms selection_ms hauteur_trie abr_trie_ms".split())
        for taille in (100, 1000, 10000, 100000):
            ligne = essai(taille)
            sortie.writerow(ligne)
            fichier.flush()
            print(ligne, flush=True)

