# Cadrage du projet

## Titre provisoire

Generation d'un itineraire touristique optimise a Paris a partir de graphes et de donnees open data

## Problematique

Comment generer automatiquement un parcours touristique pertinent dans Paris en tenant compte :

- du temps total disponible
- des preferences de l'utilisateur
- de la duree de visite des lieux
- du temps de deplacement entre lieux
- du mode de transport choisi (marche, metro, ou mixte)

## Idee generale

Chaque lieu touristique devient un sommet du graphe :

- musee
- parc
- restaurant
- monument
- autre point d'interet

Les aretes representent les liens de deplacement entre ces lieux :

- temps de marche
- temps de trajet en metro
- distance geographique

Ensuite, on cherche un parcours "meilleur" selon une fonction objectif, par exemple :

- maximiser l'interet total des lieux visites
- tout en respectant un budget de temps

## Modelisation en graphe

### Graphe des lieux

- Sommet :
  - identifiant
  - nom
  - categorie
  - coordonnees
  - duree moyenne de visite
  - score d'interet
- Arete :
  - duree de marche
  - duree en metro
  - distance

### Variante possible

Tu peux aussi utiliser deux graphes :

- un graphe des lieux touristiques
- un graphe du reseau de transport

Puis relier les deux dans une approche multimodale.

## Donnees possibles

### Open data

Sources a rechercher ensuite :

- equipements culturels a Paris
- parcs et jardins
- restaurants ou lieux de restauration si disponibles en open data
- stations de metro / reseau RATP ou IDFM

### OpenStreetMap

Utilisation possible :

- recuperation des coordonnees
- enrichissement des categories de lieux
- estimation de proximite ou de deplacement

## Algorithmes envisageables

### 1. Plus court chemin

Utiliser Dijkstra pour calculer le trajet le plus rapide entre deux lieux.

### 2. Itineraire sous contrainte

Le vrai coeur du projet peut etre formule comme un probleme d'optimisation :

- entree : temps disponible + preferences
- sortie : sequence de lieux a visiter

Approches possibles :

- heuristique gloutonne
- recherche exhaustive sur petit sous-ensemble
- programmation dynamique simplifiee
- variante inspiree du probleme du voyageur de commerce avec contraintes
- probleme de chemin avec budget de ressources

### 3. Analyse du graphe

Tu peux aussi ajouter :

- centralite de certains lieux
- composantes
- comparaison marche vs metro

## Proposition de demarche

### Etape 1. Constituer un petit prototype

Creer manuellement un petit ensemble de lieux parisiens pour valider :

- la structure du graphe
- le calcul des temps
- l'algorithme de selection d'itineraire

### Etape 2. Integrer de vraies donnees

Nettoyer et fusionner les jeux de donnees.

### Etape 3. Construire le modele final

Creer les sommets, les aretes et les poids.

### Etape 4. Resoudre le probleme

Comparer plusieurs strategies :

- plus proche voisin
- meilleur score / minute
- chemin optimise sous budget de temps

### Etape 5. Visualiser

- carte simple
- export Graphviz
- export Gephi

## Exemple de scenario utilisateur

Un utilisateur dispose de 6 heures a Paris, aime surtout les musees et les parcs, accepte de marcher et de prendre le metro. L'application doit lui proposer un parcours qui maximise son interet tout en restant realiste en temps.

## Ce que tu pourras mettre en avant dans le rapport

- nettoyage et fusion de donnees open data
- modelisation mathematique du probleme
- justification des poids du graphe
- comparaison de plusieurs algorithmes
- visualisation du graphe et de l'itineraire final

## Version minimale viable

Si tu veux un projet faisable et propre pour une L3, la bonne cible est :

- un jeu de donnees propre sur une categorie de lieux a Paris
- un graphe pondere
- un algorithme de plus court chemin
- un algorithme simple d'itineraire optimise sous contrainte de temps
- une visualisation finale
