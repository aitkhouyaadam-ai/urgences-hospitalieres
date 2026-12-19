"""Séance 6 : graphe non orienté à poids positifs ou nuls."""
from math import inf, isfinite
from structures import Tas


class Reseau:
    def __init__(self, services):
        # Les hôpitaux sont numérotés de 0 à n-1.
        self.services = services
        self.voisins = [[] for _ in services]

    def verifier(self, sommet):
        if not 0 <= sommet < len(self.voisins):
            raise ValueError("Hôpital inconnu")

    def relier(self, a, b, duree):
        self.verifier(a)
        self.verifier(b)
        if a == b or not isfinite(duree) or duree < 0:
            raise ValueError("Route invalide")
        self.couper(a, b)
        self.voisins[a].append((b, duree))
        self.voisins[b].append((a, duree))

    def couper(self, a, b):
        self.verifier(a)
        self.verifier(b)
        for source, cible in ((a, b), (b, a)):
            self.voisins[source] = [arc for arc in self.voisins[source] if arc[0] != cible]

    def trajet(self, depart, service):
        self.verifier(depart)
        distance = [inf] * len(self.voisins)
        parent = [None] * len(self.voisins)
        distance[depart] = 0
        candidats = Tas()
        candidats.ajouter((0, depart))
        while candidats:
            cout, u = candidats.retirer()
            # Une meilleure distance a pu être ajoutée depuis cette entrée.
            if cout != distance[u]:
                continue
            if service in self.services[u]:
                chemin = []
                while u is not None:
                    chemin.append(u)
                    u = parent[u]
                return cout, chemin[::-1]
            for v, poids in self.voisins[u]:
                nouveau = cout + poids
                if nouveau < distance[v]:
                    distance[v] = nouveau
                    parent[v] = u
                    candidats.ajouter((nouveau, v))
        return inf, []


def exemple():
    reseau = Reseau([(), (), ("Chirurgie",), ("Chirurgie",)])
    for a, b, poids in [(0, 1, 4), (1, 2, 3), (0, 2, 12), (0, 3, 10), (1, 3, 5)]:
        reseau.relier(a, b, poids)
    return reseau

