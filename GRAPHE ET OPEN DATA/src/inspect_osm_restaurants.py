from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


DATA_FILE = Path("data/raw/restaurants.geojson")


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize_feature(feature: Dict[str, Any]) -> Dict[str, Any]:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or [None, None]

    longitude = coordinates[0] if len(coordinates) > 0 else None
    latitude = coordinates[1] if len(coordinates) > 1 else None

    cuisine = properties.get("cuisine")
    cuisine_values = []
    if isinstance(cuisine, str):
        cuisine_values = [value.strip() for value in cuisine.split(";") if value.strip()]

    return {
        "id": feature.get("id") or properties.get("@id"),
        "name": properties.get("name"),
        "amenity": properties.get("amenity"),
        "cuisine": cuisine,
        "cuisine_values": cuisine_values,
        "address": properties.get("addr:full")
        or " ".join(
            str(part)
            for part in [
                properties.get("addr:housenumber"),
                properties.get("addr:street"),
            ]
            if part
        ).strip(),
        "opening_hours": properties.get("opening_hours"),
        "website": properties.get("website"),
        "phone": properties.get("contact:phone") or properties.get("phone"),
        "longitude": longitude,
        "latitude": latitude,
        "has_geometry": geometry.get("type") == "Point" and longitude is not None and latitude is not None,
    }


def summarize_rows(rows: List[Dict[str, Any]]) -> None:
    total = len(rows)
    with_geometry = sum(1 for row in rows if row["has_geometry"])
    named = sum(1 for row in rows if row["name"])
    with_cuisine = sum(1 for row in rows if row["cuisine"])

    cuisine_counter = Counter()
    for row in rows:
        cuisine_counter.update(row["cuisine_values"])

    print("=== Resume du jeu de donnees OSM ===")
    print(f"Nombre total de restaurants : {total}")
    print(f"Restaurants avec coordonnees : {with_geometry}")
    print(f"Restaurants avec nom : {named}")
    print(f"Restaurants avec type de cuisine : {with_cuisine}")

    print("\nCuisines les plus frequentes :")
    for cuisine, count in cuisine_counter.most_common(15):
        print(f"- {cuisine} : {count}")

    print("\nExemples de restaurants exploitables :")
    shown = 0
    for row in rows:
        if not row["has_geometry"] or not row["name"]:
            continue

        print(
            f"- {row['name']} | cuisine={row['cuisine'] or 'inconnue'} | "
            f"({row['latitude']}, {row['longitude']})"
        )
        shown += 1
        if shown == 5:
            break


def main() -> None:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Fichier introuvable : {DATA_FILE}")

    geojson = load_geojson(DATA_FILE)
    features = geojson.get("features", [])
    rows = [normalize_feature(feature) for feature in features]

    print("=== Structure du GeoJSON OSM ===")
    print(f"type : {geojson.get('type')}")
    print(f"generator : {geojson.get('generator')}")
    print(f"timestamp : {geojson.get('timestamp')}")
    print(f"nombre de features : {len(features)}")

    if features:
        sample_properties = (features[0].get("properties") or {}).keys()
        print(f"champs properties : {', '.join(sample_properties)}")

    print()
    summarize_rows(rows)


if __name__ == "__main__":
    main()
