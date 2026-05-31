"""Nettoie les données brutes Overpass des toilettes parisiennes → toilets_clean.csv"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


INPUT_FILE = Path("data/raw/toilets_overpass.json")
OUTPUT_FILE = Path("data/processed/toilets_clean.csv")

# Priorité de déduplication : way > node (surface > point)
TYPE_PRIORITY: Dict[str, int] = {"way": 0, "node": 1}

PARIS_BOUNDS = {
    "lat_min": 48.815,
    "lat_max": 48.902,
    "lon_min": 2.224,
    "lon_max": 2.469,
}


def is_in_paris(lat: float, lon: float) -> bool:
    return (
        PARIS_BOUNDS["lat_min"] <= lat <= PARIS_BOUNDS["lat_max"]
        and PARIS_BOUNDS["lon_min"] <= lon <= PARIS_BOUNDS["lon_max"]
    )


def normalize_element(element: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    element_type = element.get("type", "")
    tags = element.get("tags") or {}

    # Récupérer les coordonnées
    if element_type == "node":
        lat = element.get("lat")
        lon = element.get("lon")
    else:
        center = element.get("center") or {}
        lat = center.get("lat")
        lon = center.get("lon")

    if lat is None or lon is None:
        return None

    if not is_in_paris(lat, lon):
        return None

    # Exclure les toilettes privées
    access = tags.get("access", "public")
    if access == "private":
        return None

    name = tags.get("name") or tags.get("name:fr") or "Toilettes publiques"
    fee = tags.get("fee", "")
    wheelchair = tags.get("wheelchair", "")
    opening_hours = tags.get("opening_hours", "")
    male = tags.get("male", "")
    female = tags.get("female", "")
    unisex = tags.get("unisex", "")

    return {
        "id": f"{element_type}/{element.get('id', '')}",
        "name": name,
        "access": access,
        "fee": fee,
        "wheelchair": wheelchair,
        "opening_hours": opening_hours,
        "male": male,
        "female": female,
        "unisex": unisex,
        "latitude": lat,
        "longitude": lon,
    }


def dedup_key(row: Dict[str, Any]) -> str:
    """Clé de déduplication : arrondi à ~50m pour regrouper les doublons proches."""
    lat_round = round(float(row["latitude"]) * 1000) / 1000
    lon_round = round(float(row["longitude"]) * 1000) / 1000
    return f"{lat_round}_{lon_round}"


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id", "name", "access", "fee", "wheelchair",
        "opening_hours", "male", "female", "unisex",
        "latitude", "longitude",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {INPUT_FILE}\n"
            "Lance d'abord : python src/fetch_osm_toilets.py"
        )

    data = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    elements = data.get("elements", [])

    # Déduplication : conserver le type avec priorité (way > node)
    seen: Dict[str, Dict[str, Any]] = {}
    seen_priority: Dict[str, int] = {}

    for element in elements:
        row = normalize_element(element)
        if row is None:
            continue
        key = dedup_key(row)
        priority = TYPE_PRIORITY.get(element.get("type", "node"), 1)
        if key not in seen or priority < seen_priority[key]:
            seen[key] = row
            seen_priority[key] = priority

    rows = list(seen.values())
    rows.sort(key=lambda r: (float(r["latitude"]), float(r["longitude"])))

    write_csv(OUTPUT_FILE, rows)
    print(f"Fichier nettoye genere : {OUTPUT_FILE}")
    print(f"Nombre total de toilettes : {len(rows)}")

    free = [r for r in rows if r["fee"] == "no"]
    paid = [r for r in rows if r["fee"] == "yes"]
    pmr = [r for r in rows if r["wheelchair"] == "yes"]
    print(f"  dont gratuites : {len(free)}, payantes : {len(paid)}, PMR : {len(pmr)}")


if __name__ == "__main__":
    main()
