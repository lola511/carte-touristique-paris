"""Nettoie les données brutes Overpass des parcs/jardins parisiens → parks_clean.csv"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


INPUT_FILE = Path("data/raw/parks_overpass.json")
OUTPUT_FILE = Path("data/processed/parks_clean.csv")

# Priorité de déduplication : relation > way > node (surface > point)
TYPE_PRIORITY: Dict[str, int] = {"relation": 0, "way": 1, "node": 2}

# Temps de visite connus pour les grands parcs (nom normalisé en minuscules)
KNOWN_VISIT_MINUTES: Dict[str, int] = {
    "bois de boulogne": 180,
    "bois de vincennes": 180,
    "parc de la villette": 120,
    "parc floral de paris": 90,
    "jardin du luxembourg": 90,
    "parc des buttes-chaumont": 90,
    "jardin des plantes": 90,
    "parc de bercy": 75,
    "parc montsouris": 75,
    "parc monceau": 60,
    "jardin des tuileries": 75,
    "jardins du trocadéro": 60,
    "jardin du trocadéro": 60,
    "jardin du palais royal": 45,
    "jardin du palais-royal": 45,
    "promenade plantée": 75,
    "coulée verte rené-dumont": 75,
    "square du vert-galant": 30,
    "parc de bagatelle": 75,
    "parc de la bagatelle": 75,
    "square des batignolles": 45,
    "parc martin luther king": 60,
    "parc clichy-batignolles": 60,
    "parc de belleville": 60,
    "parc des buttes chaumont": 90,
}

SCORE_BY_LEISURE: Dict[str, int] = {
    "park": 7,
    "garden": 8,
}


def estimate_visit_minutes(name: str, element_type: str) -> int:
    """Estime la durée de visite selon le nom et le type d'élément OSM."""
    key = name.lower().strip()
    if key in KNOWN_VISIT_MINUTES:
        return KNOWN_VISIT_MINUTES[key]
    # way/relation → polygone → surface plus grande → plus de temps
    if element_type in ("way", "relation"):
        return 60
    return 45


def normalize_element(element: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    element_type = element.get("type", "")
    tags = element.get("tags") or {}

    if element_type == "node":
        lat = element.get("lat")
        lon = element.get("lon")
    else:
        center = element.get("center") or {}
        lat = center.get("lat")
        lon = center.get("lon")

    if lat is None or lon is None:
        return None

    name = tags.get("name:fr") or tags.get("name")
    if not name:
        return None

    leisure = tags.get("leisure", "park")
    visit_min = estimate_visit_minutes(name, element_type)

    address = " ".join(
        str(p) for p in [tags.get("addr:housenumber"), tags.get("addr:street")] if p
    ).strip()

    return {
        "id": f"{element_type}/{element.get('id', '')}",
        "name": name,
        "category": "park",
        "subcategory": leisure,
        "address": address,
        "opening_hours": tags.get("opening_hours") or "",
        "website": tags.get("website") or tags.get("contact:website") or "",
        "phone": tags.get("phone") or tags.get("contact:phone") or "",
        "wheelchair": tags.get("wheelchair") or "",
        "visit_minutes": visit_min,
        "score": SCORE_BY_LEISURE.get(leisure, 7),
        "latitude": lat,
        "longitude": lon,
    }


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id", "name", "category", "subcategory", "address",
        "opening_hours", "website", "phone", "wheelchair",
        "visit_minutes", "score", "latitude", "longitude",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {INPUT_FILE}\n"
            "Lance d'abord : python src/fetch_osm_parks.py"
        )

    data = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    elements = data.get("elements", [])

    # Déduplication par nom normalisé — on garde le type avec la plus grande surface
    seen: Dict[str, Dict[str, Any]] = {}
    seen_priority: Dict[str, int] = {}

    for element in elements:
        row = normalize_element(element)
        if row is None:
            continue
        key = row["name"].lower().strip()
        priority = TYPE_PRIORITY.get(element.get("type", "node"), 2)
        if key not in seen or priority < seen_priority[key]:
            seen[key] = row
            seen_priority[key] = priority

    rows = list(seen.values())
    rows.sort(key=lambda r: r["name"])

    write_csv(OUTPUT_FILE, rows)
    print(f"Fichier nettoyé généré : {OUTPUT_FILE}")
    print(f"Nombre de parcs/jardins : {len(rows)}")

    parks = [r for r in rows if r["subcategory"] == "park"]
    gardens = [r for r in rows if r["subcategory"] == "garden"]
    print(f"  dont parcs : {len(parks)}, jardins : {len(gardens)}")


if __name__ == "__main__":
    main()
