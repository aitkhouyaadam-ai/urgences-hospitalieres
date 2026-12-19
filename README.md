# Projet 1 • Urgences hospitalières

INPT, M111, Conception et analyse des algorithmes, 2026-2027.
[Énoncé et consignes](https://ybcourses.github.io/Analyse_conception_Algorithmes/projets.html#p1)

## Exécution

Extraire l'archive, ouvrir un terminal dans le dossier Urgences et utiliser Python 3.10 ou plus récent. Le projet utilise uniquement la bibliothèque standard. Sous Windows, la commande py peut remplacer python.

~~~shell
python main.py
python -m unittest -v
python main.py --patients 1000 --medecins 6 --lits 4 --graine 42
python mesures.py
python mesures_complementaires.py
~~~

La première commande simule 300 visites, affiche un extrait du planning, retrouve un dossier, calcule deux trajets et écrit bilan.csv. Chaque exécution remplace le bilan courant. Le séparateur est le point-virgule. Les temps sont en minutes depuis le début du scénario. Pour les essais de charge, une simulation peut couvrir plusieurs jours. Choisir 100, 1000, 10000 ou 100000 avec --patients. Les deux dernières commandes remplacent mesures.csv et complements.csv. Les parcours quadratiques peuvent prendre plusieurs minutes.

## Du sujet au code

1. **Séance 1** — structures.selection extrait le premier minimum par parcours complet. Pour n appels, n(n−1)/2 comparaisons donnent Θ(n²). Avec un budget illustratif d'une seconde pour vider un lot, le premier dépassement mesuré se situe à 10 000 visites. Un seul appel coûte Θ(n).
2. **Séance 2** — urgences.par_files utilise cinq files chaînées. Une insertion ou suppression coûte Θ(1), le lot Θ(n). Medecin conserve une pile par praticien. Une annulation coûte Θ(1). Si un autre médecin a réorienté la visite, il doit d'abord annuler sa décision. Un soin commencé verrouille l'orientation.
3. **Séance 3** — Urgences.admettre ouvre un Dossier ou ajoute une Visite au dossier connu. Le numéro interne indexe l'ABR. Insertion et recherche coûtent au pire Θ(h+1), le parcours infixe Θ(n). Mesurer h en arêtes explique les hauteurs 21 et 999 obtenues sur 1 000 clés aléatoires et croissantes. Les numéros internes aléatoires limitent la dégénérescence sans garantir l'équilibre.
4. **Séance 3** — Tas compare (gravité, arrivée, rang), avec 1 pour le niveau le plus urgent. Insertion et extraction coûtent au pire Θ(log n), lecture de la racine Θ(1). Les cinq files sont particulièrement efficaces quand les niveaux sont fixes. Le tas sert aussi aux disponibilités et à Dijkstra.
5. **Séance 4** — Index utilise le reste de la division de l'identifiant numérique par la capacité. Chaque seau contient une chaîne de cellules. Doubler au-delà de 75 % de charge donne une insertion amortie en temps moyen constant sous hachage uniforme. Une recherche coûte en moyenne Θ(1 + charge), au pire Θ(n).
6. **Séance 4** — Le bilan trie les visites commencées par service puis attente croissante. Fusion prend à gauche à égalité, donc conserve le rang sur les ex æquo. Temps Θ(n log n), espace auxiliaire Θ(n). Pour conserver les arrivées à gravité égale, appliquer fusion(journal, lambda v: v.gravite) au journal chronologique.
7. **Séance 5** — planifier traite un lot présent, en attente, par échéance croissante, puis priorité. Chaque équipe monopolise un lit et un médecin. On accepte si la première équipe disponible termine à temps. Les autres visites restent à réévaluer. Pour k équipes, le tri coûte Θ(n log n), les affectations O(n log(k+1)) et l'initialisation Θ(k). Le test du contre-exemple montre que choisir une durée 6 avant deux durées 3 peut donner un soin à temps au lieu de deux pour des échéances 6, 7 et 8.
8. **Séance 6** — reseau.py représente les routes dans les deux sens. Dijkstra s'arrête au premier service compétent extrait à distance définitive. Le tas accepte plusieurs entrées pour le même sommet et ignore les anciennes. Sur un graphe simple, temps O((V+E) log(V+1)), mémoire O(V+E). La coupure retire les deux arcs. Le trajet passe de A-B-C (7 min) à A-B-D (9 min). Une destination inaccessible donne une distance infinie et un chemin vide.

## Hypothèses et limites

Les identifiants sont fictifs. Le générateur utilise des arrivées espacées de 0 à 9 minutes, des gravités uniformes de 1 à 5 et des soins de 5 à 60 minutes. Le test de retour réutilise explicitement un identifiant. Fournir à simuler des visites neuves en ordre chronologique, avec rangs strictement croissants. Une visite admise garde sa clé de priorité.

La simulation avance jusqu'à une disponibilité, admet toutes les arrivées jusque-là puis appelle le patient prioritaire. Les soins en cours vont à leur terme. Un lot fini avec une équipe disponible finit par être servi. En flux continu surchargé, la priorité stricte ne garantit aucun délai maximal. Urgences.alertes(minute, seuil) liste les attentes à réévaluer sans modifier la gravité. Le planning par échéance est une étude indépendante sur les ressources disponibles pour un lot. Il ne modifie pas la simulation par gravité.

## Lire les mesures

Les CSV joints ont été obtenus avec Python 3.12.5, graine 42, médiane de trois passages de perf_counter, en millisecondes par lot. Les durées varient selon la machine. Les cellules vides signalent les essais quadratiques omis. Les mesures concernent cette version objet du programme, avec un générateur différent du prototype du rapport initial.

- files_ms, tas_ms et naive_ms ordonnent un lot entièrement présent. À 10 000 visites, les cinq files prennent environ 12 ms, le tas 190 ms et le parcours 9 668 ms.
- abr_ms et abr_trie_ms mesurent les constructions. hauteur et hauteur_trie comptent les arêtes. Pour ce seul essai, le numéro interne reprend la valeur de l'identifiant.
- index_ms comprend la création et le remplissage de la table préallouée. recherches_ms mesure n recherches réussies. charge donne n divisé par la capacité.
- planning_ms traite le lot à la dernière arrivée avec cinq équipes. Les échéances déjà dépassées entraînent un report.
- fusion_ms et selection_ms utilisent les mêmes attentes synthétiques entre 0 et 179 minutes. À 10 000 visites, environ 174 ms contre 11 508 ms.
- complements.csv mesure n orientations suivies de n annulations et deux trajets sur n hôpitaux. Chaque hôpital rejoint le suivant en une minute et le deuxième suivant en trois minutes. Couper la première liaison ajoute une minute au trajet.

Les tests comparent la simulation à une référence exhaustive et contrôlent les cas limites. Les appels à sorted servent exclusivement à la vérification. Les structures et algorithmes sont écrits dans le projet.

