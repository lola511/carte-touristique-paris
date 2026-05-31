from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations
from math import sqrt
from typing import Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    category: str
    x: float
    y: float
    visit_minutes: int
    base_score: int


PLACES: List[Place] = [
    Place("louvre", "Musee du Louvre", "museum", 1.0, 5.0, 120, 10),
    Place("orsay", "Musee d'Orsay", "museum", 2.0, 4.0, 90, 9),
    Place("lux", "Jardin du Luxembourg", "park", 3.0, 2.0, 60, 8),
    Place("eiffel", "Tour Eiffel", "monument", 5.0, 4.0, 75, 9),
    Place("tuileries", "Jardin des Tuileries", "park", 1.5, 4.8, 45, 7),
    Place("resto", "Restaurant parisien", "restaurant", 3.5, 3.5, 75, 6),
]


TRANSPORT_SPEEDS = {
    "walk": 4.5,
    "metro": 18.0,
}


PREFERENCE_WEIGHTS = {
    "museum": 1.5,
    "park": 1.2,
    "monument": 1.3,
    "restaurant": 1.0,
}


def euclidean_distance_km(a: Place, b: Place) -> float:
    return sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)


def travel_time_minutes(a: Place, b: Place, transport: str) -> int:
    distance = euclidean_distance_km(a, b)
    speed = TRANSPORT_SPEEDS[transport]
    return max(5, round((distance / speed) * 60))


def interest_score(place: Place, preferences: Dict[str, float]) -> float:
    category_weight = preferences.get(place.category, 1.0)
    default_weight = PREFERENCE_WEIGHTS.get(place.category, 1.0)
    return place.base_score * category_weight * default_weight


def route_cost_and_score(
    route: Sequence[Place],
    preferences: Dict[str, float],
    transport: str,
) -> Tuple[int, float]:
    total_minutes = 0
    total_score = 0.0

    for index, place in enumerate(route):
        total_minutes += place.visit_minutes
        total_score += interest_score(place, preferences)

        if index > 0:
            total_minutes += travel_time_minutes(route[index - 1], place, transport)

    return total_minutes, total_score


def best_itinerary(
    places: Sequence[Place],
    max_minutes: int,
    preferences: Dict[str, float],
    transport: str,
    max_stops: int = 4,
) -> Tuple[List[Place], int, float]:
    best_route: List[Place] = []
    best_time = 0
    best_score = -1.0

    for length in range(1, min(max_stops, len(places)) + 1):
        for route in permutations(places, length):
            total_minutes, total_score = route_cost_and_score(route, preferences, transport)

            if total_minutes > max_minutes:
                continue

            if total_score > best_score:
                best_route = list(route)
                best_time = total_minutes
                best_score = total_score

    return best_route, best_time, best_score


def build_adjacency_matrix(places: Sequence[Place], transport: str) -> Dict[str, Dict[str, int]]:
    matrix: Dict[str, Dict[str, int]] = {}

    for origin in places:
        matrix[origin.id] = {}
        for destination in places:
            if origin.id == destination.id:
                matrix[origin.id][destination.id] = 0
            else:
                matrix[origin.id][destination.id] = travel_time_minutes(origin, destination, transport)

    return matrix


def print_matrix(places: Sequence[Place], matrix: Dict[str, Dict[str, int]]) -> None:
    headers = ["from/to"] + [place.id for place in places]
    print(" | ".join(f"{header:>8}" for header in headers))
    print("-" * (11 * len(headers)))

    for origin in places:
        row = [f"{origin.id:>8}"]
        for destination in places:
            row.append(f"{matrix[origin.id][destination.id]:>8}")
        print(" | ".join(row))


def main() -> None:
    preferences = {
        "museum": 1.4,
        "park": 1.2,
        "monument": 1.1,
        "restaurant": 0.8,
    }
    max_minutes = 6 * 60
    transport = "metro"

    matrix = build_adjacency_matrix(PLACES, transport)
    route, total_minutes, total_score = best_itinerary(
        PLACES,
        max_minutes=max_minutes,
        preferences=preferences,
        transport=transport,
        max_stops=4,
    )

    print("=== Matrice des temps de trajet (minutes) ===")
    print_matrix(PLACES, matrix)

    print("\n=== Meilleur itineraire trouve ===")
    if not route:
        print("Aucun itineraire ne respecte la contrainte de temps.")
        return

    for index, place in enumerate(route, start=1):
        print(
            f"{index}. {place.name} "
            f"({place.category}, visite {place.visit_minutes} min)"
        )

    print(f"\nTemps total : {total_minutes} min")
    print(f"Score total : {total_score:.2f}")
    print(f"Transport choisi : {transport}")


if __name__ == "__main__":
    main()
