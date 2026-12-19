"""Simulation pédagogique en minutes entières depuis le début de la journée."""
from dataclasses import dataclass, field
from random import Random
from structures import ABR, File, Index, Pile, Tas, fusion


@dataclass(frozen=True)
class Dossier:
    numero: int
    identifiant: int
    visites: list = field(default_factory=list, repr=False)


@dataclass
class Visite:
    rang: int
    identifiant: int
    arrivee: int
    gravite: int
    duree: int
    echeance: int
    service: str
    debut: int | None = None
    revision: object = field(default=None, repr=False, compare=False)

    def __post_init__(self):
        if self.gravite not in range(1, 6) or self.duree <= 0 or self.arrivee < 0:
            raise ValueError("Gravité, durée ou arrivée invalide")
        if self.echeance < self.arrivee:
            raise ValueError("Échéance antérieure à l’arrivée")

    @property
    def attente(self):
        if self.debut is None:
            raise ValueError("Visite en attente")
        return self.debut - self.arrivee


def priorite(v):
    return v.gravite, v.arrivee, v.rang


def cle_bilan(v):
    return v.service, v.attente


def generer(n, graine=42):
    """Lots indépendants, identifiants fictifs distincts, arrivées irrégulières."""
    hasard = Random(graine)
    services = ("Cardiologie", "Chirurgie", "Neurologie", "Pédiatrie", "Traumatologie")
    minute = 0
    visites = []
    for rang, identifiant in enumerate(hasard.sample(range(10000000, 100000000), n)):
        minute += hasard.randint(0, 9)
        duree = hasard.randint(5, 60)
        visites.append(Visite(rang, identifiant, minute, hasard.randint(1, 5),
                              duree, minute + duree + hasard.randint(0, 120),
                              hasard.choice(services)))
    return visites


def par_files(visites):
    """Ordonner un lot déjà présent, fourni dans l'ordre (arrivée, rang)."""
    files = [File() for _ in range(5)]
    for visite in visites:
        files[visite.gravite - 1].ajouter(visite)
    for file in files:
        while file.tete:
            yield file.retirer()


class Medecin:
    def __init__(self):
        self.historique = Pile()

    def orienter(self, visite, service):
        if visite.debut is not None:
            raise ValueError("Soins déjà commencés")
        # Le jeton distingue deux décisions, même vers un service identique.
        jeton = object()
        self.historique.empiler((visite, visite.service, visite.revision, jeton))
        visite.service = service
        visite.revision = jeton

    def annuler(self):
        if not self.historique.sommet:
            return False
        visite, ancien, precedent, jeton = self.historique.sommet.valeur
        if visite.debut is not None:
            self.historique.depiler()
            return False
        if visite.revision is not jeton:
            return False
        self.historique.depiler()
        visite.service = ancien
        visite.revision = precedent
        return True


class Urgences:
    def __init__(self):
        self.arbre = ABR()
        self.index = Index()
        self.attente = Tas(priorite)
        self.journal = []
        self.heure = 0

    def admettre(self, visite, numero):
        """Le numéro proposé ne sert qu'à l'ouverture d'un nouveau dossier."""
        if visite.arrivee < self.heure or visite.debut is not None:
            raise ValueError("Admission hors chronologie")
        if self.journal and visite.rang <= self.journal[-1].rang:
            raise ValueError("Les rangs doivent être strictement croissants")
        dossier = self.index.chercher(visite.identifiant)
        if dossier is None:
            dossier = Dossier(numero, visite.identifiant)
            self.arbre.inserer(dossier)
            self.index.ajouter(dossier)
        dossier.visites.append(visite)
        self.journal.append(visite)
        self.attente.ajouter(visite)
        self.heure = visite.arrivee
        return dossier

    def appeler(self, minute):
        if minute < self.heure:
            raise ValueError("Retour dans le temps")
        self.heure = minute
        if not self.attente:
            return None
        visite = self.attente.retirer()
        visite.debut = minute
        return visite

    def alertes(self, minute, seuil):
        if minute < self.heure or seuil < 0:
            raise ValueError("Heure ou seuil invalide")
        return [v for v in self.journal if v.debut is None and minute - v.arrivee >= seuil]

    def bilan(self):
        return fusion([v for v in self.journal if v.debut is not None], cle_bilan)


def simuler(visites, medecins, lits):
    """Simulation événementielle sans interruption. Une équipe = un lit + un médecin."""
    capacite = min(medecins, lits)
    if capacite <= 0:
        raise ValueError("Il faut au moins une équipe")
    centre = Urgences()
    fins = Tas()
    i = minute = 0
    numeros = Random(17).sample(range(1000000, 10000000), len(visites))
    while i < len(visites) or centre.attente:
        if not centre.attente:
            minute = max(minute, visites[i].arrivee)
        if len(fins) == capacite:
            minute = max(minute, fins.retirer())
        # Toutes les arrivées simultanées participent au même arbitrage.
        while i < len(visites) and visites[i].arrivee <= minute:
            centre.admettre(visites[i], numeros[i])
            i += 1
        visite = centre.appeler(minute)
        fins.ajouter(minute + visite.duree)
    return centre


def planifier(visites, medecins, lits, minute):
    """Scénario distinct : maximiser le nombre de fins avant échéance sur un lot."""
    if min(medecins, lits) < 0:
        raise ValueError("Capacité négative")
    equipes = Tas()
    for numero in range(min(medecins, lits)):
        equipes.ajouter((minute, numero))
    retenus, reportes = [], []
    for v in fusion(visites, lambda v: (v.echeance, priorite(v))):
        if v.arrivee > minute or v.debut is not None:
            raise ValueError("Le lot doit être présent et en attente")
        if not equipes:
            reportes.append(v)
            continue
        libre, numero = equipes.retirer()
        if libre + v.duree <= v.echeance:
            retenus.append((v, numero, libre, libre + v.duree))
            libre += v.duree
        else:
            reportes.append(v)
        equipes.ajouter((libre, numero))
    return retenus, reportes

