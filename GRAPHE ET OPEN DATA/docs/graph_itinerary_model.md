# Itineraire Touristique et Theorie des Graphes

## Idee

On modele le probleme comme un graphe pondere :

- un sommet = un lieu a visiter
- une arete = un deplacement possible entre deux lieux
- un poids sur l'arete = le temps de trajet

## Transport

Dans la premiere version, le metro est represente par un temps de trajet estime a partir :

- de la distance geographique
- d'une vitesse moyenne
- d'un cout fixe d'acces / attente / correspondance

Ce n'est pas encore le vrai reseau RATP, mais c'est deja un modele de graphe coherent pour un prototype.

## Formulation sous contraintes

On peut voir le probleme comme un probleme de chemin avec budget de ressources.

Variables conceptuelles :

- `x_i = 1` si le lieu `i` est visite
- `y_ij = 1` si l'on se deplace du lieu `i` vers le lieu `j`

Objectif :

- maximiser la somme des scores des lieux visites

Contrainte principale :

- somme des temps de visite + somme des temps de trajet <= budget de temps

## Lien avec l'idee de polyedre

Les contraintes lineaires du probleme definissent un ensemble admissible de solutions.
Cet ensemble peut etre interprete comme un polyedre de contraintes en optimisation combinatoire.

Dans le projet, on n'a pas besoin de faire une resolution mathematique complete au sens programmation lineaire entiere, mais tu peux expliquer que :

- chaque itineraire admissible respecte un systeme de contraintes
- la recherche du meilleur itineraire revient a chercher une bonne solution dans cet ensemble

## Version actuelle du prototype

Le script `src/paris_itinerary_graph.py` :

- charge un sous-ensemble de lieux reels a Paris
- construit le graphe des temps de trajet
- calcule un meilleur itineraire sous contrainte de temps
- affiche le resultat dans un format simple pour la demonstration
