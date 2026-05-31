from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


DATA_FILE = Path("data/raw/restaurants-casvp.geojson")


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize_feature(feature: Dict[str, Any]) -> Dict[str, Any]:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or [None, None]

    longitude = coordinates[0] if len(coordinates) > 0 else None
    latitude = coordinates[1] if len(coordinates) > 1 else None

    return {
        "arrondissement_code": properties.get("code"),
        "name": properties.get("nom_restaurant"),
        "address": properties.get("adresse"),
        "city": properties.get("ville"),
        "type": properties.get("type"),
        "longitude": longitude,
        "latitude": latitude,
        "has_geometry": geometry.get("type") == "Point" and longitude is not None and latitude is not None,
    }


def summarize_rows(rows: List[Dict[str, Any]]) -> None:
    total = len(rows)
    with_geometry = sum(1 for row in rows if row["has_geometry"])
    without_geometry = total - with_geometry

    types = Counter(row["type"] for row in rows if row["type"])
    cities = Counter((row["city"] or "").upper() for row in rows if row["city"])

    print("=== Resume du jeu de donnees ===")
    print(f"Nombre total de restaurants : {total}")
    print(f"Restaurants avec coordonnees : {with_geometry}")
    print(f"Restaurants sans coordonnees : {without_geometry}")

    print("\nTypes trouves :")
    for label, count in sorted(types.items()):
        print(f"- {label} : {count}")

    print("\nVilles trouvees :")
    for label, count in sorted(cities.items()):
        print(f"- {label} : {count}")

    print("\nExemples de restaurants exploitables :")
    shown = 0
    for row in rows:
        if not row["has_geometry"]:
            continue

        print(
            f"- {row['name']} | {row['address']} | "
            f"({row['latitude']}, {row['longitude']}) | type={row['type']}"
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

    print("=== Structure du GeoJSON ===")
    print(f"type : {geojson.get('type')}")
    print(f"nombre de features : {len(features)}")

    if features:
        sample_properties = (features[0].get("properties") or {}).keys()
        print(f"champs properties : {', '.join(sample_properties)}")

    print()
    summarize_rows(rows)


if __name__ == "__main__":
    main()
