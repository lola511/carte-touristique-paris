from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


DATA_FILE = Path("data/raw/musees.geojson")


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize_feature(feature: Dict[str, Any]) -> Dict[str, Any]:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or [None, None]

    longitude = coordinates[0] if len(coordinates) > 0 else None
    latitude = coordinates[1] if len(coordinates) > 1 else None

    address = " ".join(
        str(part)
        for part in [
            properties.get("addr:housenumber"),
            properties.get("addr:street"),
        ]
        if part
    ).strip()

    return {
        "id": feature.get("id") or properties.get("@id"),
        "name": properties.get("name:fr") or properties.get("name"),
        "tourism": properties.get("tourism"),
        "address": address,
        "postcode": properties.get("addr:postcode"),
        "city": properties.get("addr:city"),
        "opening_hours": properties.get("opening_hours"),
        "website": properties.get("website"),
        "phone": properties.get("phone"),
        "fee": properties.get("fee"),
        "wheelchair": properties.get("wheelchair"),
        "longitude": longitude,
        "latitude": latitude,
        "has_geometry": geometry.get("type") == "Point" and longitude is not None and latitude is not None,
    }


def summarize_rows(rows: List[Dict[str, Any]]) -> None:
    total = len(rows)
    with_geometry = sum(1 for row in rows if row["has_geometry"])
    with_hours = sum(1 for row in rows if row["opening_hours"])
    with_website = sum(1 for row in rows if row["website"])
    with_address = sum(1 for row in rows if row["address"])

    print("=== Resume du jeu de donnees OSM Musees ===")
    print(f"Nombre total de musees : {total}")
    print(f"Musees avec coordonnees : {with_geometry}")
    print(f"Musees avec horaires : {with_hours}")
    print(f"Musees avec site web : {with_website}")
    print(f"Musees avec adresse : {with_address}")

    print("\nExemples de musees exploitables :")
    shown = 0
    for row in rows:
        if not row["has_geometry"] or not row["name"]:
            continue

        print(
            f"- {row['name']} | {row['address'] or 'adresse inconnue'} | "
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

    print("=== Structure du GeoJSON Musees ===")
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
