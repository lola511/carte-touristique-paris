from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


INPUT_FILE = Path("data/raw/sites_touristiques.geojson")
OUTPUT_FILE = Path("data/processed/tourist_sites_clean.csv")

# Durées par sous-catégorie OSM (tourism / historic / amenity)
VISIT_MINUTES_BY_SUBCATEGORY: Dict[str, int] = {
    "palace": 90,
    "castle": 90,
    "cathedral": 60,
    "church": 45,
    "monastery": 60,
    "mosque": 30,
    "synagogue": 30,
    "temple": 30,
    "ruins": 45,
    "archaeological_site": 60,
    "fort": 60,
    "monument": 40,
    "memorial": 30,
    "statue": 20,
    "attraction": 60,
    "viewpoint": 20,
    "artwork": 20,
    "townhall": 30,
    "theatre": 30,
    "opera": 30,
    "library": 45,
    "bridge": 20,
}

# Durées connues pour les grands sites (nom normalisé en minuscules)
KNOWN_SITE_VISIT_MINUTES: Dict[str, int] = {
    "tour eiffel": 90,
    "arc de triomphe": 60,
    "cathédrale notre-dame de paris": 60,
    "notre-dame de paris": 60,
    "basilique du sacré-cœur": 45,
    "basilique du sacré-coeur": 45,
    "sainte-chapelle": 60,
    "panthéon": 75,
    "opéra garnier": 60,
    "palais du louvre": 30,
    "palais royal": 45,
    "palais de justice de paris": 30,
    "conciergerie": 60,
    "château de vincennes": 90,
    "invalides": 30,
    "place vendôme": 20,
    "place de la bastille": 20,
    "place de la concorde": 20,
    "champs-élysées": 45,
    "avenue des champs-élysées": 45,
    "pont alexandre iii": 20,
    "pont neuf": 20,
    "moulin rouge": 20,
}


def estimate_site_visit_minutes(name: str, subcategory: str) -> int:
    """Estime la durée de visite selon le nom et la sous-catégorie du site."""
    key = name.lower().strip()
    if key in KNOWN_SITE_VISIT_MINUTES:
        return KNOWN_SITE_VISIT_MINUTES[key]
    return VISIT_MINUTES_BY_SUBCATEGORY.get(subcategory, 60)


PARIS_BOUNDS = {
    "lat_min": 48.80,
    "lat_max": 48.91,
    "lon_min": 2.25,
    "lon_max": 2.42,
}


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def is_in_paris(latitude: float, longitude: float) -> bool:
    return (
        PARIS_BOUNDS["lat_min"] <= latitude <= PARIS_BOUNDS["lat_max"]
        and PARIS_BOUNDS["lon_min"] <= longitude <= PARIS_BOUNDS["lon_max"]
    )


def normalize_site(feature: Dict[str, Any]) -> Dict[str, Any] | None:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or []

    if geometry.get("type") != "Point" or len(coordinates) < 2:
        return None

    longitude = coordinates[0]
    latitude = coordinates[1]
    if not is_in_paris(latitude, longitude):
        return None

    name = properties.get("name:fr") or properties.get("name")
    if not name:
        return None

    address = " ".join(
        str(part)
        for part in [
            properties.get("addr:housenumber"),
            properties.get("addr:street"),
        ]
        if part
    ).strip()

    subcategory = (
        properties.get("tourism")
        or properties.get("historic")
        or properties.get("amenity")
        or ""
    )

    return {
        "id": feature.get("id") or properties.get("@id") or "",
        "name": name,
        "category": "tourist_site",
        "subcategory": subcategory,
        "address": address,
        "postcode": properties.get("addr:postcode") or "",
        "opening_hours": properties.get("opening_hours") or "",
        "website": properties.get("website") or properties.get("contact:website") or "",
        "phone": properties.get("phone") or properties.get("contact:phone") or "",
        "wheelchair": properties.get("wheelchair") or "",
        "visit_minutes": estimate_site_visit_minutes(name, subcategory),
        "score": 9,
        "latitude": latitude,
        "longitude": longitude,
    }


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "id",
        "name",
        "category",
        "subcategory",
        "address",
        "postcode",
        "opening_hours",
        "website",
        "phone",
        "wheelchair",
        "visit_minutes",
        "score",
        "latitude",
        "longitude",
    ]

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Fichier introuvable : {INPUT_FILE}")

    geojson = load_geojson(INPUT_FILE)
    features = geojson.get("features", [])

    rows = []
    for feature in features:
        site = normalize_site(feature)
        if site is not None:
            rows.append(site)

    write_csv(OUTPUT_FILE, rows)
    print(f"Fichier nettoye genere : {OUTPUT_FILE}")
    print(f"Nombre total de sites touristiques nettoyes : {len(rows)}")


if __name__ == "__main__":
    main()
