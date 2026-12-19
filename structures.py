"""Structures des séances 2 à 4. Les tableaux Python servent de mémoire brute."""
from dataclasses import dataclass


@dataclass
class Cellule:
    valeur: object
    suivante: object = None


class File:
    """FIFO : les deux extrémités permettent deux opérations constantes."""

    def __init__(self):
        self.tete = self.queue = None

    def ajouter(self, valeur):
        cellule = Cellule(valeur)
        if self.queue is None:
            self.tete = cellule
        else:
            self.queue.suivante = cellule
        self.queue = cellule

    def retirer(self):
        if self.tete is None:
            raise IndexError("File vide")
        valeur = self.tete.valeur
        self.tete = self.tete.suivante
        if self.tete is None:
            self.queue = None
        return valeur


class Pile:
    def __init__(self):
        self.sommet = None

    def empiler(self, valeur):
        self.sommet = Cellule(valeur, self.sommet)

    def depiler(self):
        if self.sommet is None:
            raise IndexError("Pile vide")
        valeur = self.sommet.valeur
        self.sommet = self.sommet.suivante
        return valeur


class Tas:
    """Tas minimum générique. La clé doit rester fixe pendant le stockage."""

    def __init__(self, cle=lambda x: x):
        self.cle = cle
        self.tab = []

    def __len__(self):
        return len(self.tab)

    def ajouter(self, valeur):
        i = len(self.tab)
        self.tab.append(valeur)
        priorite = self.cle(valeur)
        # Remonter le trou jusqu'au premier parent déjà bien placé.
        while i:
            parent = (i - 1) // 2
            if self.cle(self.tab[parent]) <= priorite:
                break
            self.tab[i] = self.tab[parent]
            i = parent
        self.tab[i] = valeur

    def retirer(self):
        minimum = self.tab[0]
        dernier = self.tab.pop()
        if not self.tab:
            return minimum
        i = 0
        while 2 * i + 1 < len(self):
            fils = 2 * i + 1
            droit = fils + 1
            if droit < len(self) and self.cle(self.tab[droit]) < self.cle(self.tab[fils]):
                fils = droit
            if self.cle(dernier) <= self.cle(self.tab[fils]):
                break
            self.tab[i] = self.tab[fils]
            i = fils
        self.tab[i] = dernier
        return minimum


@dataclass
class Noeud:
    dossier: object
    gauche: object = None
    droite: object = None


class ABR:
    def __init__(self):
        self.racine = None
        self.hauteur = -1  # Nombre d'arêtes, 0 pour une seule racine.

    def chercher(self, numero):
        courant = self.racine
        while courant:
            if numero == courant.dossier.numero:
                return courant.dossier
            courant = courant.gauche if numero < courant.dossier.numero else courant.droite
        return None

    def inserer(self, dossier):
        courant = self.racine
        parent = None
        profondeur = 0
        while courant:
            parent = courant
            if dossier.numero == courant.dossier.numero:
                raise ValueError("Numéro de dossier déjà utilisé")
            gauche = dossier.numero < courant.dossier.numero
            courant = courant.gauche if gauche else courant.droite
            profondeur += 1
        feuille = Noeud(dossier)
        if parent is None:
            self.racine = feuille
        elif gauche:
            parent.gauche = feuille
        else:
            parent.droite = feuille
        self.hauteur = max(self.hauteur, profondeur)

    def parcours(self):
        # Même un arbre en chaîne ne dépasse pas la limite de récursion.
        pile = Pile()
        courant = self.racine
        while courant or pile.sommet:
            while courant:
                pile.empiler(courant)
                courant = courant.gauche
            courant = pile.depiler()
            yield courant.dossier
            courant = courant.droite


class Index:
    """Hachage par division, collisions par chaînage séparé."""

    def __init__(self, effectif=0):
        taille = 2
        while 4 * effectif > 3 * taille:
            taille *= 2
        self.seaux = [None] * taille
        self.n = 0

    @property
    def charge(self):
        return self.n / len(self.seaux)

    def chercher(self, identifiant):
        cellule = self.seaux[identifiant % len(self.seaux)]
        while cellule:
            if cellule.valeur.identifiant == identifiant:
                return cellule.valeur
            cellule = cellule.suivante
        return None

    def _placer(self, dossier):
        i = dossier.identifiant % len(self.seaux)
        self.seaux[i] = Cellule(dossier, self.seaux[i])

    def ajouter(self, dossier):
        if self.chercher(dossier.identifiant):
            raise ValueError("Identifiant déjà connu")
        if 4 * (self.n + 1) > 3 * len(self.seaux):
            # Le changement de diviseur impose de recalculer chaque indice.
            anciens = self.seaux
            self.seaux = [None] * (2 * len(anciens))
            for cellule in anciens:
                while cellule:
                    self._placer(cellule.valeur)
                    cellule = cellule.suivante
        self._placer(dossier)
        self.n += 1


def selection(elements, cle):
    """Référence naïve stable : extraire le premier minimum à chaque tour."""
    reste = [(cle(x), x) for x in elements]
    resultat = []
    while reste:
        meilleur = 0
        for i in range(1, len(reste)):
            if reste[i][0] < reste[meilleur][0]:
                meilleur = i
        resultat.append(reste.pop(meilleur)[1])
    return resultat


def fusion(elements, cle):
    """Tri stable. À égalité, la moitié gauche fournit le premier élément."""
    if len(elements) < 2:
        return elements[:]
    milieu = len(elements) // 2
    gauche = fusion(elements[:milieu], cle)
    droite = fusion(elements[milieu:], cle)
    resultat = []
    i = j = 0
    while i < len(gauche) and j < len(droite):
        if cle(gauche[i]) <= cle(droite[j]):
            resultat.append(gauche[i])
            i += 1
        else:
            resultat.append(droite[j])
            j += 1
    resultat.extend(gauche[i:])
    resultat.extend(droite[j:])
    return resultat

