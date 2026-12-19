"""Tests fonctionnels et comparaisons avec des références indépendantes."""
import unittest
from math import inf
from random import Random
from structures import File, Pile, ABR, Index, Tas, fusion, selection
from urgences import (Visite, Dossier, Urgences, Medecin, generer, par_files,
                      priorite, planifier, simuler, cle_bilan)
from reseau import exemple, Reseau


def visite(i, gravite=3, arrivee=0, duree=5, limite=30):
    return Visite(i, 10000000 + i, arrivee, gravite, duree, limite, "Chirurgie")


class Structures(unittest.TestCase):
    def test_file_reutilisable(self):
        file = File()
        for i in range(3):
            file.ajouter(i)
        self.assertEqual([file.retirer() for _ in range(3)], [0, 1, 2])
        self.assertIsNone(file.queue)
        file.ajouter(4)
        self.assertEqual(file.retirer(), 4)
        with self.assertRaises(IndexError):
            file.retirer()

    def test_pile(self):
        pile = Pile()
        pile.empiler(2)
        pile.empiler(5)
        self.assertEqual((pile.depiler(), pile.depiler()), (5, 2))
        with self.assertRaises(IndexError):
            pile.depiler()

    def test_tas_entrelace(self):
        hasard = Random(15)
        tas = Tas()
        reference = []
        for _ in range(1000):
            valeur = hasard.randrange(30)
            tas.ajouter(valeur)
            reference.append(valeur)
            if hasard.random() < 0.6:
                minimum = min(reference)
                self.assertEqual(tas.retirer(), minimum)
                reference.remove(minimum)
        self.assertEqual([tas.retirer() for _ in reference], sorted(reference))
        with self.assertRaises(IndexError):
            tas.retirer()

    def test_arbre(self):
        arbre = ABR()
        self.assertEqual(arbre.hauteur, -1)
        for i in (4, 2, 6, 3, 5, 7, 1):
            arbre.inserer(Dossier(i, i))
        self.assertEqual(arbre.hauteur, 2)
        self.assertEqual([d.numero for d in arbre.parcours()], list(range(1, 8)))
        self.assertIsNone(arbre.chercher(8))
        self.assertEqual(arbre.chercher(3).numero, 3)
        with self.assertRaises(ValueError):
            arbre.inserer(Dossier(4, 10))

    def test_arbre_degenere(self):
        arbre = ABR()
        for i in range(1100):
            arbre.inserer(Dossier(i, i))
        self.assertEqual(arbre.hauteur, 1099)
        self.assertEqual(len(list(arbre.parcours())), 1100)

    def test_collisions_et_redimensionnement(self):
        table = Index()
        dossiers = [Dossier(i, i * 256) for i in range(80)]
        for d in dossiers:
            table.ajouter(d)
            self.assertLessEqual(table.charge, 0.75)
        for d in dossiers:
            self.assertIs(table.chercher(d.identifiant), d)
        self.assertIsNone(table.chercher(25600))
        with self.assertRaises(ValueError):
            table.ajouter(dossiers[0])

    def test_stabilite(self):
        lot = generer(200)
        for tri in (fusion, selection):
            self.assertEqual(tri(lot, lambda v: v.gravite), sorted(lot, key=priorite))
            self.assertEqual(tri([], priorite), [])

    def test_priorites(self):
        lot = generer(500)
        reference = sorted(lot, key=priorite)
        self.assertEqual(list(par_files(lot)), reference)
        self.assertEqual(selection(lot, priorite), reference)


class Parcours(unittest.TestCase):
    def test_retour(self):
        centre = Urgences()
        a, b = visite(0), visite(1, arrivee=10)
        b.identifiant = a.identifiant
        dossier = centre.admettre(a, 42)
        centre.appeler(0)
        self.assertIs(centre.admettre(b, 55), dossier)
        self.assertEqual(dossier.visites, [a, b])
        self.assertIsNone(centre.arbre.chercher(55))

    def test_admission_refusee(self):
        centre = Urgences()
        centre.admettre(visite(1), 10)
        with self.assertRaises(ValueError):
            centre.admettre(visite(2), 10)
        self.assertEqual(centre.index.n, 1)
        self.assertEqual(len(centre.attente), 1)

    def test_annulations(self):
        a, b = Medecin(), Medecin()
        v = visite(0)
        self.assertFalse(a.annuler())
        a.orienter(v, "A")
        a.orienter(v, "B")
        b.orienter(v, "C")
        self.assertFalse(a.annuler())
        self.assertTrue(b.annuler())
        self.assertTrue(a.annuler())
        self.assertEqual(v.service, "A")
        v.debut = 0
        self.assertFalse(a.annuler())

    def test_alerte(self):
        centre = Urgences()
        v = visite(1)
        centre.admettre(v, 1)
        self.assertEqual(centre.alertes(10, 10), [v])
        self.assertEqual(centre.bilan(), [])
        centre.appeler(10)
        self.assertEqual(centre.alertes(11, 10), [])
        self.assertIsNone(centre.appeler(11))

    def test_simultaneite_et_non_preemption(self):
        lot = [visite(0, 5), visite(1, 3), visite(2, 1, 1), visite(3, 1, 1)]
        centre = simuler(lot, 2, 1)
        self.assertEqual([v.debut for v in lot], [15, 0, 5, 10])
        self.assertEqual(centre.bilan(), sorted(lot, key=cle_bilan))

    def test_simulation_reference(self):
        lot = generer(300)
        simuler(lot, 3, 5)
        # Référence lente par parcours exhaustif des visites encore disponibles.
        libres = [0] * 3
        reste = lot[:]
        while reste:
            minute = max(min(libres), reste[0].arrivee)
            v = min((x for x in reste if x.arrivee <= minute), key=priorite)
            self.assertEqual(v.debut, minute)
            libres[libres.index(min(libres))] = minute + v.duree
            reste.remove(v)

    def test_validations(self):
        with self.assertRaises(ValueError):
            visite(0, 6)
        with self.assertRaises(ValueError):
            simuler([], 1, 0)
        self.assertEqual(simuler([], 1, 1).bilan(), [])

    def test_contre_exemple_glouton(self):
        lot = [visite(0, duree=6, limite=6), visite(1, duree=3, limite=7),
               visite(2, duree=3, limite=8)]
        retenus, reportes = planifier(lot, 1, 1, 0)
        self.assertEqual(len(retenus), 1)
        self.assertEqual(len(planifier(reportes, 1, 1, 0)[0]), 2)

    def test_capacite(self):
        lot = [visite(i, limite=5) for i in range(4)]
        self.assertEqual(len(planifier(lot, 2, 3, 0)[0]), 2)
        self.assertEqual(planifier(lot, 0, 3, 0), ([], lot))


class Routes(unittest.TestCase):
    def test_coupure(self):
        reseau = exemple()
        self.assertEqual(reseau.trajet(0, "Chirurgie"), (7, [0, 1, 2]))
        reseau.couper(2, 1)
        self.assertEqual(reseau.trajet(0, "Chirurgie"), (9, [0, 1, 3]))
        self.assertEqual(reseau.trajet(2, "Chirurgie"), (0, [2]))

    def test_inaccessible(self):
        reseau = Reseau([(), ("A",)])
        self.assertEqual(reseau.trajet(0, "A"), (inf, []))
        with self.assertRaises(ValueError):
            reseau.relier(0, 1, -2)
        reseau.relier(0, 1, 0)
        self.assertEqual(reseau.trajet(0, "A"), (0, [0, 1]))


if __name__ == "__main__":
    unittest.main()

