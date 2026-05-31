from __future__ import annotations

import csv
import html
import json
import re
import sys
from pathlib import Path
from typing import Dict, List


PROCESSED_DIR = Path("data/processed")
EXPORTS_DIR = Path("exports")
DEFAULT_INPUT = PROCESSED_DIR / "restaurants_clean.csv"


def slugify(value: str) -> str:
    cleaned = value.strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_") or "unknown"


def load_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def build_popup(row: Dict[str, str]) -> str:
    lines = [f"<strong>{html.escape(row['name'])}</strong>"]

    cuisine = row.get("cuisine") or "inconnue"
    lines.append(f"Cuisine : {html.escape(cuisine)}")

    if row.get("address"):
        lines.append(f"Adresse : {html.escape(row['address'])}")
    if row.get("opening_hours"):
        lines.append(f"Horaires : {html.escape(row['opening_hours'])}")
    if row.get("website"):
        website = html.escape(row["website"])
        lines.append(f'<a href="{website}" target="_blank">Site web</a>')

    return "<br>".join(lines)


def build_feature(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "name": row["name"],
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "popup_html": build_popup(row),
    }


def choose_input_and_output(cuisine: str | None) -> tuple[Path, Path, str]:
    if cuisine:
        input_path = PROCESSED_DIR / f"restaurants_{slugify(cuisine)}.csv"
        output_path = EXPORTS_DIR / f"restaurants_{slugify(cuisine)}_map.html"
        title = f"Restaurants {cuisine} a Paris"
    else:
        input_path = DEFAULT_INPUT
        output_path = EXPORTS_DIR / "restaurants_map.html"
        title = "Restaurants a Paris"

    return input_path, output_path, title


def build_html(title: str, features: List[Dict[str, object]]) -> str:
    features_json = json.dumps(features, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <link
    rel="stylesheet"
    href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
    crossorigin=""
  >
  <style>
    body {{
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      background: #f4f1ea;
      color: #1f2937;
    }}
    .page {{
      display: grid;
      grid-template-rows: auto 1fr;
      min-height: 100vh;
    }}
    .header {{
      padding: 18px 22px;
      background: linear-gradient(135deg, #f7e8c6, #f2c38b);
      border-bottom: 1px solid #d3b17c;
    }}
    .header h1 {{
      margin: 0 0 6px;
      font-size: 1.5rem;
    }}
    .header p {{
      margin: 0;
    }}
    #map {{
      height: calc(100vh - 92px);
      width: 100%;
    }}
  </style>
</head>
<body>
  <div class="page">
    <div class="header">
      <h1>{html.escape(title)}</h1>
      <p>{len(features)} lieux affichés sur la carte</p>
    </div>
    <div id="map"></div>
  </div>

  <script
    src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
    integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
    crossorigin=""
  ></script>
  <script>
    const features = {features_json};

    const map = L.map('map').setView([48.8566, 2.3522], 12);

    L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
    }}).addTo(map);

    const markers = [];

    for (const feature of features) {{
      const marker = L.marker([feature.latitude, feature.longitude]).addTo(map);
      marker.bindPopup(feature.popup_html);
      markers.push(marker);
    }}

    if (markers.length > 0) {{
      const group = L.featureGroup(markers);
      map.fitBounds(group.getBounds().pad(0.08));
    }}
  </script>
</body>
</html>
"""


def main() -> None:
    cuisine = sys.argv[1].strip().lower() if len(sys.argv) > 1 else None
    input_path, output_path, title = choose_input_and_output(cuisine)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {input_path}. "
            "Genere d'abord le CSV avec prepare_osm_restaurants.py"
        )

    rows = load_rows(input_path)
    features = [build_feature(row) for row in rows if row.get("latitude") and row.get("longitude")]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_html(title, features), encoding="utf-8")

    print(f"Carte generee : {output_path}")
    print(f"Nombre de restaurants affiches : {len(features)}")


if __name__ == "__main__":
    main()
