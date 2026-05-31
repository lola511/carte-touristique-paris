# Graphe de Transport

## Objectif

Construire un graphe de transport permettant de relier :

- les stations de metro entre elles
- les lieux touristiques a leur station la plus proche

## Modelisation

### Graphe de transport

- sommet : une station
- arete : une liaison entre deux stations consecutives ou une correspondance
- poids : temps de trajet estime en minutes

### Graphe lieux-transport

- sommet : un lieu touristique ou un restaurant
- arete vers station : marche entre le lieu et la station la plus proche
- poids : temps de marche

## Sorties generees

Le script `src/build_transport_graph.py` produit :

- `data/processed/transport/stations.csv`
- `data/processed/transport/edges.csv`
- `data/processed/transport/place_station_links.csv`

## Donnees attendues

Le script attend une archive GTFS nommee :

- `data/raw/idfm_gtfs.zip`

Fichiers utilises dans l'archive :

- `stops.txt`
- `routes.txt`
- `trips.txt`
- `stop_times.txt`
- `transfers.txt` si disponible

## Utilite pour l'itineraire

Une fois ce graphe genere, on peut :

- partir d'un lieu de depart
- rejoindre la station la plus proche
- calculer un plus court chemin dans le reseau metro
- sortir a la station la plus proche du lieu suivant

Cela permet d'obtenir un modele beaucoup plus realiste qu'une simple vitesse moyenne sur la carte.
