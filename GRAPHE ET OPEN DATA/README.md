# Projet Graphe et Open Data

Application de generation d'itineraire touristique optimise a Paris selon :

- le temps disponible
- les preferences utilisateur
- les types de lieux (musees, restaurants, parcs, monuments...)
- les modes de deplacement (marche, metro)

## Objectif

Le projet consiste a construire un ou plusieurs graphes a partir de donnees open data et OpenStreetMap afin de recommander un parcours touristique pertinent dans Paris.

## Structure

- `docs/` : cadrage du projet et idees pour le rapport
- `src/` : scripts Python
- `data/raw/` : donnees brutes
- `data/processed/` : donnees nettoyees / fusionnees
- `exports/` : fichiers pour visualisation (`.dot`, `.csv`, etc.)

## Premier script

Le fichier `src/tourist_route_demo.py` propose un mini prototype :

- creation d'un petit jeu de lieux parisiens
- calcul d'un score selon les preferences
- evaluation du temps de visite + deplacement
- recherche d'un itineraire simple optimise sous contrainte de temps

Le fichier `src/inspect_restaurants_geojson.py` permet de :

- charger le fichier `restaurants-casvp.geojson`
- afficher sa structure
- compter les enregistrements exploitables
- resumer les types de restaurants et quelques exemples

Le fichier `src/inspect_osm_restaurants.py` permet de :

- charger le fichier `restaurants.geojson` exporte depuis Overpass Turbo
- afficher sa structure
- compter les restaurants exploitables
- analyser les types de cuisine disponibles

Le fichier `src/prepare_osm_restaurants.py` permet de :

- nettoyer l'export OSM des restaurants
- conserver uniquement les enregistrements exploitables
- generer un CSV standardise dans `data/processed`
- filtrer une cuisine particuliere comme `japanese`

Le fichier `src/generate_restaurant_map.py` permet de :

- generer une vraie carte HTML a partir des restaurants nettoyes
- afficher les marqueurs sur un fond OpenStreetMap
- ouvrir les details d'un restaurant en cliquant sur le point

Le fichier `src/generate_interactive_paris_map.py` permet de :

- generer une carte interactive de Paris
- choisir `Rechercher par`
- filtrer les restaurants par cuisine
- preparer une structure extensible pour ajouter ensuite d'autres categories

Le fichier `src/inspect_osm_museums.py` permet de :

- charger le fichier `musees.geojson`
- afficher sa structure
- verifier les informations exploitables pour les musees

Le fichier `src/prepare_osm_museums.py` permet de :

- nettoyer l'export OSM des musees
- generer un CSV standardise dans `data/processed`
- preparer l'integration des musees dans la carte et l'itineraire

Le fichier `src/inspect_osm_tourist_sites.py` permet de :

- charger le fichier `sites_touristiques.geojson`
- afficher sa structure
- verifier les informations exploitables pour les sites touristiques

Le fichier `src/prepare_osm_tourist_sites.py` permet de :

- nettoyer l'export OSM des sites touristiques
- filtrer les points hors Paris
- generer un CSV standardise dans `data/processed`

Le fichier `src/paris_itinerary_graph.py` permet de :

- charger un sous-ensemble pertinent de musees et sites touristiques
- construire un graphe pondere par temps de trajet metro
- chercher un meilleur itineraire sous contrainte de temps
- illustrer la logique graphe + contraintes pour le projet

Le fichier `src/build_transport_graph.py` permet de :

- charger un GTFS IDFM place dans `data/raw/idfm_gtfs.zip`
- construire un graphe de stations de metro
- generer les aretes entre stations
- relier les lieux touristiques et restaurants a leur station la plus proche

## Lancer le prototype

```powershell
python src/tourist_route_demo.py
python src/inspect_restaurants_geojson.py
python src/inspect_osm_restaurants.py
python src/prepare_osm_restaurants.py
python src/prepare_osm_restaurants.py japanese
python src/generate_restaurant_map.py
python src/generate_restaurant_map.py japanese
python src/generate_interactive_paris_map.py
python src/inspect_osm_museums.py
python src/prepare_osm_museums.py
python src/inspect_osm_tourist_sites.py
python src/prepare_osm_tourist_sites.py
python src/paris_itinerary_graph.py
python src/build_transport_graph.py
```

## Source principale actuelle

Pour la suite du projet, la source principale pour les restaurants est :

- `data/raw/restaurants.geojson`

Le fichier `restaurants-casvp.geojson` est conserve uniquement comme ancien jeu de test et ne doit plus etre utilise dans le traitement principal.

## Suite logique du projet

1. Recuperer les donnees open data sur les lieux touristiques parisiens.
2. Recuperer ou enrichir les coordonnees et informations via OpenStreetMap.
3. Nettoyer et fusionner les donnees.
4. Construire le graphe des lieux et des deplacements.
5. Appliquer des algorithmes de plus court chemin / optimisation.
6. Exporter les graphes vers Graphviz ou Gephi.
