from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


INPUT_FILE = Path("data/raw/musees.geojson")
OUTPUT_FILE = Path("data/processed/museums_clean.csv")

# Durées estimées pour les musées connus (nom normalisé en minuscules)
# Source : temps de visite moyen indiqué par les musées eux-mêmes ou TripAdvisor
KNOWN_MUSEUM_VISIT_MINUTES: Dict[str, int] = {
    "musée du louvre": 180,
    "musée d'orsay": 150,
    "musée de l'armée (les invalides)": 150,
    "musée de l'armée": 150,
    "musée national du moyen âge": 90,
    "musée de cluny": 90,
    "musée national d'art moderne": 120,
    "centre pompidou": 120,
    "musée du quai branly – jacques chirac": 120,
    "musée du quai branly": 120,
    "musée rodin": 90,
    "musée picasso": 90,
    "musée carnavalet": 90,
    "musée grévin": 90,
    "musée des arts et métiers": 120,
    "musée des arts décoratifs": 120,
    "musée de l'orangerie": 75,
    "musée jacquemart-andré": 75,
    "musée marmottan monet": 90,
    "musée gustave moreau": 60,
    "musée national gustave moreau": 60,
    "palais de la découverte": 120,
    "cité des sciences et de l'industrie": 180,
    "musée de la marine": 90,
    "musée de l'homme": 120,
    "musée d'art et d'histoire du judaïsme": 90,
    "musée des égouts de paris": 60,
    "musée de montmartre": 60,
    "musée zadkine": 45,
    "musée bourdelle": 60,
    "musée cognacq-jay": 60,
    "musée de la vie romantique": 45,
    "maison de victor hugo": 60,
    "maison de balzac": 45,
}


def estimate_museum_visit_minutes(name: str) -> int:
    """Estime la durée de visite selon le nom du musée."""
    key = name.lower().strip()
    if key in KNOWN_MUSEUM_VISIT_MINUTES:
        return KNOWN_MUSEUM_VISIT_MINUTES[key]
    # Musée "maison de" ou "atelier" → petite structure
    if any(word in key for word in ("maison de", "atelier", "mémorial", "memorial")):
        return 60
    return 120


def load_geojson(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize_museum(feature: Dict[str, Any]) -> Dict[str, Any] | None:
    properties = feature.get("properties") or {}
    geometry = feature.get("geometry") or {}
    coordinates = geometry.get("coordinates") or []

    if geometry.get("type") != "Point" or len(coordinates) < 2:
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

    return {
        "id": feature.get("id") or properties.get("@id") or "",
        "name": name,
        "category": "museum",
        "subcategory": properties.get("tourism") or "",
        "address": address,
        "postcode": properties.get("addr:postcode") or "",
        "city": properties.get("addr:city") or "",
        "opening_hours": properties.get("opening_hours") or "",
        "website": properties.get("website") or "",
        "phone": properties.get("phone") or "",
        "fee": properties.get("fee") or "",
        "wheelchair": properties.get("wheelchair") or "",
        "visit_minutes": estimate_museum_visit_minutes(name),
        "score": 10,
        "latitude": coordinates[1],
        "longitude": coordinates[0],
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
        "city",
        "opening_hours",
        "website",
        "phone",
        "fee",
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
        museum = normalize_museum(feature)
        if museum is not None:
            rows.append(museum)

    write_csv(OUTPUT_FILE, rows)
    print(f"Fichier nettoye genere : {OUTPUT_FILE}")
    print(f"Nombre total de musees nettoyes : {len(rows)}")


if __name__ == "__main__":
    main()
