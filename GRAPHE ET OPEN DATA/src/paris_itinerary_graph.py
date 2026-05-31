from __future__ import annotations

import csv
from dataclasses import dataclass
from itertools import permutations
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


MUSEUMS_FILE = Path("data/processed/museums_clean.csv")
TOURIST_SITES_FILE = Path("data/processed/tourist_sites_clean.csv")


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    category: str
    latitude: float
    longitude: float
    visit_minutes: int
    base_score: int


@dataclass(frozen=True)
class StartPoint:
    name: str
    latitude: float
    longitude: float


START_POINT = StartPoint("Châtelet - Les Halles", 48.8606, 2.3477)

PREFERENCE_WEIGHTS = {
    "museum": 1.4,
    "tourist_site": 1.5,
}

# Sous-ensemble volontairement propre pour une première démonstration d'itinéraire.
CURATED_TOURIST_SITES = {
    "Tour Eiffel": ("Tour Eiffel", 9, 75),
    "Arc de Triomphe": ("Arc de Triomphe", 9, 60),
    "Cathédrale Notre-Dame de Paris": ("Cathédrale Notre-Dame", 9, 60),
    "Sainte-Chapelle": ("Sainte-Chapelle", 9, 60),
    "Panthéon": ("Panthéon", 8, 60),
    "Opéra Garnier": ("Opéra Garnier", 8, 60),
    "Basilique du Sacré-Cœur": ("Basilique du Sacré-Cœur", 8, 75),
    "Palais du Louvre": ("Palais du Louvre", 10, 120),
    "Centre Georges Pompidou": ("Centre Pompidou", 8, 90),
}

CURATED_MUSEUMS = {
    "Musée de l'Armée (Les Invalides)": ("Musée de l'Armée", 8, 120),
    "Musée Grévin": ("Musée Grévin", 7, 90),
}


def load_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def select_places(rows: Iterable[Dict[str, str]], curated: Dict[str, Tuple[str, int, int]], category: str) -> List[Place]:
    places: List[Place] = []

    for row in rows:
        name = (row.get("name") or "").strip()
        if name not in curated:
            continue

        clean_name, score, visit_minutes = curated[name]
        places.append(
            Place(
                id=row.get("id", ""),
                name=clean_name,
                category=category,
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                visit_minutes=visit_minutes,
                base_score=score,
            )
        )

    return places


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    earth_radius = 6371.0
    delta_lat = radians(lat2 - lat1)
    delta_lon = radians(lon2 - lon1)

    a = (
        sin(delta_lat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(delta_lon / 2) ** 2
    )
    c = 2 * asin(sqrt(a))
    return earth_radius * c


def metro_travel_time_minutes(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> int:
    distance_km = haversine_km(lat1, lon1, lat2, lon2)

    # Modele simplifie "metro" :
    # temps d'acces/attente/correspondance + trajet a vitesse moyenne.
    access_and_wait = 6
    speed_kmh = 22
    in_train_minutes = round((distance_km / speed_kmh) * 60)
    return max(4, access_and_wait + in_train_minutes)


def interest_score(place: Place, preferences: Dict[str, float]) -> float:
    return place.base_score * preferences.get(place.category, 1.0)


def route_cost_and_score(
    route: Sequence[Place],
    start: StartPoint,
    preferences: Dict[str, float],
) -> Tuple[int, float]:
    total_minutes = 0
    total_score = 0.0

    current_lat = start.latitude
    current_lon = start.longitude

    for place in route:
        total_minutes += metro_travel_time_minutes(
            current_lat,
            current_lon,
            place.latitude,
            place.longitude,
        )
        total_minutes += place.visit_minutes
        total_score += interest_score(place, preferences)

        current_lat = place.latitude
        current_lon = place.longitude

    return total_minutes, total_score


def best_itinerary(
    places: Sequence[Place],
    start: StartPoint,
    max_minutes: int,
    preferences: Dict[str, float],
    max_stops: int = 4,
) -> Tuple[List[Place], int, float]:
    best_route: List[Place] = []
    best_time = 0
    best_score = -1.0

    for length in range(1, min(max_stops, len(places)) + 1):
        for route in permutations(places, length):
            total_minutes, total_score = route_cost_and_score(route, start, preferences)

            if total_minutes > max_minutes:
                continue

            if total_score > best_score:
                best_route = list(route)
                best_time = total_minutes
                best_score = total_score

    return best_route, best_time, best_score


def build_adjacency_matrix(places: Sequence[Place]) -> Dict[str, Dict[str, int]]:
    matrix: Dict[str, Dict[str, int]] = {}

    for origin in places:
        matrix[origin.name] = {}
        for destination in places:
            if origin.id == destination.id:
                matrix[origin.name][destination.name] = 0
            else:
                matrix[origin.name][destination.name] = metro_travel_time_minutes(
                    origin.latitude,
                    origin.longitude,
                    destination.latitude,
                    destination.longitude,
                )

    return matrix


def print_matrix(places: Sequence[Place], matrix: Dict[str, Dict[str, int]]) -> None:
    headers = ["from/to"] + [place.name[:14] for place in places]
    print(" | ".join(f"{header:>14}" for header in headers))
    print("-" * (18 * len(headers)))

    for origin in places:
        row = [f"{origin.name[:14]:>14}"]
        for destination in places:
            row.append(f"{matrix[origin.name][destination.name]:>14}")
        print(" | ".join(row))


def load_candidate_places() -> List[Place]:
    museums = select_places(load_rows(MUSEUMS_FILE), CURATED_MUSEUMS, "museum")
    tourist_sites = select_places(load_rows(TOURIST_SITES_FILE), CURATED_TOURIST_SITES, "tourist_site")

    all_places = museums + tourist_sites

    # Elimine les doublons de lieu par nom final, en gardant la premiere occurrence.
    deduped: Dict[str, Place] = {}
    for place in all_places:
        deduped.setdefault(place.name, place)

    return list(deduped.values())


def print_polyhedron_model() -> None:
    print("=== Modele Graphe / Contraintes ===")
    print("Sommet = lieu touristique")
    print("Arete ponderee = temps de trajet en metro entre deux lieux")
    print("Objectif = maximiser le score total sous contrainte de temps")
    print("Contrainte principale : somme(visites) + somme(trajets) <= budget")


def main() -> None:
    places = load_candidate_places()
    preferences = {
        "museum": 1.3,
        "tourist_site": 1.5,
    }
    max_minutes = 6 * 60

    matrix = build_adjacency_matrix(places)
    route, total_minutes, total_score = best_itinerary(
        places,
        start=START_POINT,
        max_minutes=max_minutes,
        preferences=preferences,
        max_stops=4,
    )

    print_polyhedron_model()
    print(f"\nDepart considere : {START_POINT.name}")
    print(f"Budget temps : {max_minutes} min")
    print("\n=== Matrice des temps de trajet metro (minutes) ===")
    print_matrix(places, matrix)

    print("\n=== Meilleur itineraire trouve ===")
    if not route:
        print("Aucun itineraire ne respecte la contrainte de temps.")
        return

    for index, place in enumerate(route, start=1):
        print(f"{index}. {place.name} ({place.category}, visite {place.visit_minutes} min)")

    print(f"\nTemps total : {total_minutes} min")
    print(f"Score total : {total_score:.2f}")
    print("Transport choisi : metro")


if __name__ == "__main__":
    main()
