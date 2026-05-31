from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


INPUT_FILE = Path("data/raw/restaurants.geojson")
OUTPUT_DIR = Path("data/processed")
OUTPUT_ALL = OUTPUT_DIR / "restaurants_clean.csv"


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def slugify(value: str) -> str:
    cleaned = value.strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_") or "unknown"


def split_cuisine(value: Any) -> List[str]:
    if not isinstance(value, str):
        return []
    return [part.strip().lower() for part in value.split(";") if part.strip()]


def normalize_restaurant(feature: Dict[str, Any]) -> Dict[str, Any] | None:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or []

    if geometry.get("type") != "Point" or len(coordinates) < 2:
        return None

    name = properties.get("name")
    if not name:
        return None

    cuisines = split_cuisine(properties.get("cuisine"))

    address = properties.get("addr:full") or " ".join(
        str(part)
        for part in [
            properties.get("addr:housenumber"),
            properties.get("addr:street"),
        ]
        if part
    ).strip()

    return {
        "id": feature.get("id") or properties.get("@id") or "",
        "name": name,
        "amenity": properties.get("amenity") or "",
        "cuisine": ";".join(cuisines),
        "primary_cuisine": cuisines[0] if cuisines else "",
        "address": address,
        "opening_hours": properties.get("opening_hours") or "",
        "website": properties.get("website") or "",
        "phone": properties.get("contact:phone") or properties.get("phone") or "",
        "latitude": coordinates[1],
        "longitude": coordinates[0],
    }


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "id",
        "name",
        "amenity",
        "cuisine",
        "primary_cuisine",
        "address",
        "opening_hours",
        "website",
        "phone",
        "latitude",
        "longitude",
    ]

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def filter_by_cuisine(rows: List[Dict[str, Any]], cuisine: str) -> List[Dict[str, Any]]:
    target = cuisine.strip().lower()
    filtered_rows = []

    for row in rows:
        cuisines = split_cuisine(row.get("cuisine", ""))
        if target in cuisines:
            filtered_rows.append(row)

    return filtered_rows


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Fichier introuvable : {INPUT_FILE}")

    cuisine_filter = sys.argv[1].strip().lower() if len(sys.argv) > 1 else None

    geojson = load_geojson(INPUT_FILE)
    features = geojson.get("features", [])

    rows = []
    for feature in features:
        restaurant = normalize_restaurant(feature)
        if restaurant is not None:
            rows.append(restaurant)

    write_csv(OUTPUT_ALL, rows)
    print(f"Fichier nettoye genere : {OUTPUT_ALL}")
    print(f"Nombre total de restaurants nettoyes : {len(rows)}")

    if cuisine_filter:
        filtered_rows = filter_by_cuisine(rows, cuisine_filter)
        output_filtered = OUTPUT_DIR / f"restaurants_{slugify(cuisine_filter)}.csv"
        write_csv(output_filtered, filtered_rows)
        print(f"Filtre cuisine : {cuisine_filter}")
        print(f"Fichier filtre genere : {output_filtered}")
        print(f"Nombre de restaurants trouves : {len(filtered_rows)}")


if __name__ == "__main__":
    main()
