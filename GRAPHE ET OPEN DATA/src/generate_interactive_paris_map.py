from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, List


RESTAURANTS_FILE = Path("data/processed/restaurants_clean.csv")
MUSEUMS_FILE = Path("data/processed/museums_clean.csv")
TOURIST_SITES_FILE = Path("data/processed/tourist_sites_clean.csv")
PARKS_FILE = Path("data/processed/parks_clean.csv")
TOILETS_FILE = Path("data/processed/toilets_clean.csv")
TRANSPORT_STATIONS_FILE = Path("data/processed/transport/stations.csv")
TRANSPORT_EDGES_FILE = Path("data/processed/transport/edges.csv")
OUTPUT_FILE = Path("exports/paris_tourism_map.html")


def load_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def split_cuisines(value: str) -> List[str]:
    if not value:
        return []
    return [part.strip().lower() for part in value.split(";") if part.strip()]


def normalize_restaurant(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "id": row.get("id", ""),
        "name": row.get("name", ""),
        "category": "restaurant",
        "cuisines": split_cuisines(row.get("cuisine", "")),
        "address": row.get("address", ""),
        "opening_hours": row.get("opening_hours", ""),
        "website": row.get("website", ""),
        "phone": row.get("phone", ""),
        "visit_minutes": 75,
        "score": 6,
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
    }


def normalize_museum(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "id": row.get("id", ""),
        "name": row.get("name", ""),
        "category": "museum",
        "cuisines": [],
        "address": row.get("address", ""),
        "opening_hours": row.get("opening_hours", ""),
        "website": row.get("website", ""),
        "phone": row.get("phone", ""),
        "visit_minutes": int(row.get("visit_minutes") or 120),
        "score": int(row.get("score") or 10),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
    }


def normalize_tourist_site(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "id": row.get("id", ""),
        "name": row.get("name", ""),
        "category": "tourist_site",
        "cuisines": [],
        "address": row.get("address", ""),
        "opening_hours": row.get("opening_hours", ""),
        "website": row.get("website", ""),
        "phone": row.get("phone", ""),
        "visit_minutes": int(row.get("visit_minutes") or 60),
        "score": int(row.get("score") or 9),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
    }


def normalize_park(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "id": row.get("id", ""),
        "name": row.get("name", ""),
        "category": "park",
        "subcategory": row.get("subcategory", "park"),
        "cuisines": [],
        "address": row.get("address", ""),
        "opening_hours": row.get("opening_hours", ""),
        "website": row.get("website", ""),
        "phone": row.get("phone", ""),
        "visit_minutes": int(row.get("visit_minutes") or 60),
        "score": int(row.get("score") or 7),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
    }


def normalize_toilet(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "id": row.get("id", ""),
        "name": row.get("name") or "Toilettes publiques",
        "category": "toilet",
        "access": row.get("access", "public"),
        "fee": row.get("fee", ""),
        "wheelchair": row.get("wheelchair", ""),
        "opening_hours": row.get("opening_hours", ""),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
    }


def normalize_station(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "station_id": row.get("station_id", ""),
        "name": row.get("station_name", ""),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "line_names": [name for name in (row.get("line_names") or "").split(";") if name],
        "line_colors": [color for color in (row.get("line_colors") or "").split(";") if color],
    }


def normalize_transport_edges(
    rows: List[Dict[str, str]],
    stations_by_id: Dict[str, Dict[str, object]],
) -> List[Dict[str, object]]:
    edges: List[Dict[str, object]] = []

    for row in rows:
        from_station = stations_by_id.get(row.get("from_station_id", ""))
        to_station = stations_by_id.get(row.get("to_station_id", ""))
        if not from_station or not to_station:
            continue

        edges.append(
            {
                "from_station_id": row.get("from_station_id", ""),
                "to_station_id": row.get("to_station_id", ""),
                "route_name": row.get("route_name", ""),
                "route_color": f"#{(row.get('route_color') or '666666').lstrip('#')}",
                "travel_minutes": int(row.get("travel_minutes") or 0),
                "from_name": from_station["name"],
                "to_name": to_station["name"],
                "coordinates": [
                    [from_station["latitude"], from_station["longitude"]],
                    [to_station["latitude"], to_station["longitude"]],
                ],
            }
        )

    return edges


def build_html(
    restaurants: List[Dict[str, object]],
    museums: List[Dict[str, object]],
    tourist_sites: List[Dict[str, object]],
    parks: List[Dict[str, object]],
    toilets: List[Dict[str, object]],
    stations: List[Dict[str, object]],
    transport_edges: List[Dict[str, object]],
    cuisines: List[str],
) -> str:
    restaurants_json = json.dumps(restaurants, ensure_ascii=False)
    museums_json = json.dumps(museums, ensure_ascii=False)
    tourist_sites_json = json.dumps(tourist_sites, ensure_ascii=False)
    parks_json = json.dumps(parks, ensure_ascii=False)
    toilets_json = json.dumps(toilets, ensure_ascii=False)
    stations_json = json.dumps(stations, ensure_ascii=False)
    transport_edges_json = json.dumps(transport_edges, ensure_ascii=False)
    cuisines_json = json.dumps(cuisines, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="fr">
<!-- parks_count={len(parks)} -->
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Carte touristique de Paris</title>
  <link
    rel="stylesheet"
    href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
    crossorigin=""
  >
  <link
    rel="stylesheet"
    href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css"
  >
  <link
    rel="stylesheet"
    href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css"
  >
  <style>
    :root {{
      --sand: #f5efe4;
      --peach: #f1c48f;
      --ink: #1f2937;
      --accent: #b45309;
      --panel: rgba(255, 251, 245, 0.97);
      --border: #d6c2a7;
      --soft: rgba(255, 255, 255, 0.84);
      --route: #c2410c;
      --route-soft: #fed7aa;
      --shadow: 0 16px 40px rgba(122, 83, 38, 0.12);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      background:
        radial-gradient(circle at top left, rgba(241, 196, 143, 0.45), transparent 35%),
        linear-gradient(160deg, #f4ecdf 0%, #efe7da 100%);
      color: var(--ink);
    }}
    .layout {{
      display: grid;
      grid-template-columns: 330px 1fr 370px;
      min-height: 100vh;
    }}
    .panel {{
      padding: 18px 16px;
      background: var(--panel);
      border-right: 1px solid var(--border);
      backdrop-filter: blur(8px);
      overflow-y: auto;
    }}
    .result-panel {{
      padding: 18px 16px;
      background: var(--panel);
      border-left: 1px solid var(--border);
      backdrop-filter: blur(8px);
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .result-panel-header {{
      margin: 0 0 4px;
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--accent);
    }}
    .result-placeholder {{
      padding: 32px 16px;
      border-radius: 14px;
      background: var(--soft);
      border: 1.5px dashed var(--border);
      text-align: center;
      color: #9ca3af;
      font-size: 0.9rem;
      line-height: 1.6;
    }}
    .result-placeholder .rp-icon {{
      display: block;
      font-size: 2rem;
      margin-bottom: 8px;
    }}
    .panel-section {{
      margin-bottom: 14px;
    }}
    .panel-section-title {{
      display: block;
      font-size: 0.76rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--accent);
      margin-bottom: 8px;
      padding-bottom: 4px;
      border-bottom: 1px solid var(--border);
    }}
    .eyebrow {{
      margin: 0 0 8px;
      color: var(--accent);
      font-size: 0.8rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    h1 {{
      margin: 0 0 12px;
      font-size: 1.85rem;
      line-height: 1.1;
    }}
    .intro {{
      margin: 0 0 20px;
      line-height: 1.5;
    }}
    .control-block {{
      margin-bottom: 16px;
    }}
    label {{
      display: block;
      margin-bottom: 6px;
      font-weight: 600;
    }}
    select, input, button {{
      width: 100%;
      padding: 11px 12px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: white;
      color: var(--ink);
      font-size: 0.98rem;
    }}
    button {{
      margin-top: 6px;
      background: linear-gradient(135deg, #d97706, #f59e0b);
      color: white;
      font-weight: 700;
      cursor: pointer;
      border: none;
    }}
    button:hover {{
      filter: brightness(1.03);
    }}
    .stats, .note, .route-box {{
      padding: 14px;
      border-radius: 14px;
      background: var(--soft);
      border: 1px solid var(--border);
    }}
    .stats {{
      margin: 20px 0 14px;
    }}
    .stats strong {{
      color: var(--accent);
    }}
    .note {{
      line-height: 1.45;
      font-size: 0.94rem;
      margin-bottom: 12px;
    }}
    .route-box {{
      margin-top: 12px;
      line-height: 1.45;
      font-size: 0.94rem;
      background: linear-gradient(180deg, rgba(255,255,255,0.92), rgba(255,244,231,0.96));
      box-shadow: var(--shadow);
    }}
    .route-box h2 {{
      margin: 0 0 10px;
      font-size: 1rem;
    }}
    .route-summary {{
      padding: 12px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.9);
      border: 1px solid #edd2b0;
      margin-bottom: 10px;
    }}
    .route-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-top: 10px;
    }}
    .route-metric {{
      padding: 8px 10px;
      border-radius: 10px;
      background: #fffaf4;
      border: 1px solid #f0dcc2;
    }}
    .route-metric strong {{
      display: block;
      color: var(--accent);
      font-size: 0.82rem;
      margin-bottom: 2px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .route-step {{
      margin: 6px 0;
      padding: 8px 10px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.86);
    }}
    .route-toggle {{
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: 12px;
      border: 1px solid #e8c89d;
      background: white;
      color: var(--accent);
      font-weight: 700;
      cursor: pointer;
    }}
    .route-details {{
      margin-top: 10px;
    }}
    .route-details[hidden] {{
      display: none;
    }}
    .planner-box {{
      margin-bottom: 16px;
      padding: 16px;
      border-radius: 16px;
      background:
        linear-gradient(180deg, rgba(255,255,255,0.97), rgba(247,239,228,0.96)),
        radial-gradient(circle at top right, rgba(245, 158, 11, 0.12), transparent 35%);
      border: 1px solid var(--border);
      box-shadow: var(--shadow);
    }}
    .planner-box h2 {{
      margin: 0 0 8px;
      font-size: 1.12rem;
    }}
    .planner-intro {{
      margin: 0 0 12px;
      line-height: 1.45;
      font-size: 0.94rem;
    }}
    .planner-options {{
      display: grid;
      gap: 8px;
      margin: 10px 0 14px;
    }}
    .planner-check {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 12px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.92);
      border: 1px solid #ecd8bc;
    }}
    .planner-check input {{
      width: auto;
      margin: 0;
    }}
    .planner-check span {{
      font-weight: 600;
    }}
    .planner-check small {{
      display: block;
      color: #6b7280;
      font-weight: 400;
      margin-top: 2px;
    }}
    .planner-box .mini-note {{
      margin-top: 8px;
    }}
    .planner-divider {{
      margin-top: 14px;
      padding-top: 12px;
      border-top: 1px solid #ead5b6;
    }}
    .schedule-item {{
      margin: 8px 0;
      padding: 9px 10px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.9);
      border: 1px solid #ecd8bc;
    }}
    .schedule-time {{
      font-weight: 700;
      color: var(--accent);
      margin-right: 8px;
    }}
    .legend {{
      margin-top: 18px;
      font-size: 0.92rem;
    }}
    .legend div {{
      margin-bottom: 6px;
    }}
    .map-wrap {{
      position: relative;
    }}
    #map {{
      height: 100vh;
      width: 100%;
    }}
    .floating-title {{
      position: absolute;
      top: 14px;
      left: 14px;
      z-index: 500;
      padding: 9px 13px;
      border-radius: 12px;
      background: rgba(255, 250, 244, 0.92);
      border: 1px solid var(--border);
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.07);
      max-width: 260px;
      font-size: 0.85rem;
      line-height: 1.4;
    }}
    .line-badge {{
      display: inline-block;
      padding: 2px 7px;
      margin: 2px 4px 2px 0;
      border-radius: 999px;
      color: white;
      font-weight: 700;
      font-size: 0.78rem;
    }}
    .mini-note {{
      margin-top: 6px;
      font-size: 0.85rem;
      color: #6b7280;
    }}
    .origin-card {{
      margin-top: 10px;
      padding: 12px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.92);
      border: 1px solid #ecd4b7;
    }}
    .origin-title {{
      margin: 0 0 6px;
      font-size: 0.86rem;
      color: var(--accent);
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .origin-main {{
      font-weight: 600;
      margin-bottom: 6px;
    }}
    .origin-meta {{
      font-size: 0.88rem;
      color: #4b5563;
      line-height: 1.45;
    }}
    .inline-choice {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 11px 12px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: white;
    }}
    .section-label {{
      display: block;
      margin: 12px 0 8px;
      font-weight: 600;
    }}
    .activity-list {{
      display: grid;
      gap: 8px;
      margin-bottom: 14px;
    }}
    .activity-card {{
      border-radius: 12px;
      border: 1.5px solid var(--border);
      background: rgba(255, 255, 255, 0.9);
      overflow: hidden;
      transition: border-color 0.15s, box-shadow 0.15s;
    }}
    .activity-card.active {{
      border-color: var(--accent);
      box-shadow: 0 2px 8px rgba(180, 83, 9, 0.10);
    }}
    .activity-card-header {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 12px;
    }}
    .activity-card-header input[type="checkbox"] {{
      width: auto;
      padding: 0 !important;
      margin: 0;
      flex-shrink: 0;
      cursor: pointer;
      accent-color: var(--accent);
    }}
    .activity-card-header {{
      cursor: pointer;
    }}
    .activity-card-header:hover {{
      background: rgba(245, 239, 228, 0.5);
    }}
    .activity-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: var(--accent);
      color: white;
      font-size: 0.78rem;
      font-weight: 700;
      flex-shrink: 0;
      opacity: 0;
      transition: opacity 0.15s;
    }}
    .activity-card.active .activity-badge {{
      opacity: 1;
    }}
    .activity-card-info {{
      flex: 1;
      min-width: 0;
    }}
    .activity-card-info > span {{
      font-weight: 600;
      display: block;
    }}
    .activity-card-info small {{
      color: #6b7280;
      font-size: 0.82rem;
    }}
    .activity-card-order {{
      display: none;
      gap: 3px;
      flex-shrink: 0;
    }}
    .activity-card.active .activity-card-order {{
      display: flex;
    }}
    .order-btn {{
      width: 26px !important;
      height: 26px !important;
      padding: 0 !important;
      margin: 0 !important;
      border-radius: 6px !important;
      font-size: 0.75rem !important;
      background: var(--soft) !important;
      color: var(--ink) !important;
      border: 1px solid var(--border) !important;
      font-weight: 700 !important;
    }}
    .order-btn:hover:not(:disabled) {{
      background: var(--peach) !important;
    }}
    .order-btn:disabled {{
      opacity: 0.3 !important;
      cursor: default !important;
    }}
    .activity-card-sub {{
      display: none;
      padding: 8px 12px 12px;
      border-top: 1px solid var(--border);
      background: rgba(245, 239, 228, 0.3);
    }}
    .activity-card.active .activity-card-sub {{
      display: block;
    }}
    .activity-card-sub label {{
      margin: 0 0 4px;
      font-size: 0.86rem;
      color: #6b7280;
      font-weight: 600;
    }}
    .activity-card-sub select {{
      margin: 0;
    }}
    .toilet-toggle {{
      background: linear-gradient(135deg, #164e63, #0891b2);
      color: white;
    }}
    .toilet-toggle.active {{
      background: linear-gradient(135deg, #0891b2, #22d3ee);
    }}
    .schedule-toilet {{
      background: rgba(207, 250, 254, 0.6) !important;
      border-color: #67e8f9 !important;
      font-size: 0.88rem;
    }}
    @media (max-width: 1300px) {{
      .layout {{
        grid-template-columns: 290px 1fr 330px;
      }}
    }}
    @media (max-width: 900px) {{
      .layout {{
        grid-template-columns: 1fr;
        grid-template-rows: auto 1fr auto;
      }}
      .panel {{
        border-right: none;
        border-bottom: 1px solid var(--border);
      }}
      .result-panel {{
        border-left: none;
        border-top: 1px solid var(--border);
        max-height: 45vh;
      }}
      #map {{
        height: 60vh;
      }}
      .floating-title {{
        left: 8px;
        right: 8px;
        max-width: none;
      }}
    }}
    .metro-lines-bar {{
      position: absolute;
      bottom: 18px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 500;
      display: flex;
      align-items: center;
      gap: 5px;
      padding: 8px 14px;
      border-radius: 999px;
      background: rgba(255, 250, 244, 0.95);
      border: 1px solid var(--border);
      box-shadow: 0 6px 24px rgba(0,0,0,0.10);
      flex-wrap: wrap;
      justify-content: center;
      max-width: 92%;
    }}
    .metro-lines-bar-label {{
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--accent);
      margin-right: 4px;
      white-space: nowrap;
    }}
    .metro-pill {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 26px;
      height: 26px;
      padding: 0 7px;
      border-radius: 999px;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 0.01em;
      cursor: default;
      white-space: nowrap;
      box-shadow: 0 1px 4px rgba(0,0,0,0.18);
      transition: transform 0.12s;
    }}
    .metro-pill:hover {{
      transform: scale(1.15);
    }}

    /* ── Boutons catégories carte ────────────────────────────────────────── */
    .cat-btn-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 7px;
      margin-bottom: 10px;
    }}
    .cat-btn {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 3px;
      padding: 11px 6px 9px;
      border-radius: 12px;
      border: 2px solid var(--border);
      background: var(--card);
      cursor: pointer;
      transition: border-color 0.14s, background 0.14s, box-shadow 0.14s;
      text-align: center;
    }}
    .cat-btn .cat-icon {{ font-size: 1.45rem; line-height: 1; }}
    .cat-btn .cat-label {{ font-size: 0.79rem; font-weight: 700; color: var(--ink); }}
    .cat-btn .cat-count {{ font-size: 0.64rem; color: var(--muted); }}
    .cat-btn:hover {{ border-color: var(--accent); }}
    .cat-btn.active {{
      border-color: var(--accent);
      background: #FEF3C7;
      box-shadow: 0 2px 8px rgba(180,83,9,0.15);
    }}
    .cat-btn.active .cat-label {{ color: var(--accent); }}
    .cat-btn.active .cat-count {{ color: #92400e; }}

    /* ── Bandeau itinéraire (style Maps) ─────────────────────────────────── */
    #routeStrip {{
      position: absolute;
      bottom: 0; left: 0; right: 0;
      z-index: 600;
      background: rgba(255, 250, 244, 0.97);
      border-top: 2px solid var(--accent);
      padding: 8px 12px 8px 16px;
      display: flex;
      align-items: center;
      gap: 0;
      overflow-x: auto;
      box-shadow: 0 -4px 18px rgba(0,0,0,0.13);
      backdrop-filter: blur(8px);
      min-height: 64px;
      scrollbar-width: thin;
      scrollbar-color: var(--accent) transparent;
    }}
    #routeStrip::-webkit-scrollbar {{ height: 4px; }}
    #routeStrip::-webkit-scrollbar-thumb {{ background: var(--accent); border-radius: 2px; }}
    .rs-sep {{
      color: #c4b49a; font-size: 1.1rem;
      margin: 0 8px; flex-shrink: 0; line-height: 1;
    }}
    .rs-node {{
      display: flex; flex-direction: column; align-items: center;
      flex-shrink: 0; gap: 2px; padding: 0 2px;
    }}
    .rs-node-icon {{ font-size: 1.1rem; line-height: 1; }}
    .rs-node-label {{
      font-size: 0.68rem; font-weight: 700;
      color: var(--ink); text-align: center;
      max-width: 80px; white-space: nowrap;
    }}
    .rs-node-sub {{
      font-size: 0.62rem; color: var(--muted); text-align: center;
      max-width: 90px; white-space: nowrap;
      overflow: hidden; text-overflow: ellipsis;
    }}
    .rs-segment {{
      display: flex; flex-direction: column; align-items: center;
      flex-shrink: 0; gap: 3px; padding: 0 2px;
    }}
    .rs-seg-top {{ display: flex; align-items: center; gap: 5px; }}
    .rs-seg-badge {{
      display: inline-flex; align-items: center; justify-content: center;
      min-width: 22px; height: 22px; padding: 0 5px;
      border-radius: 999px; font-size: 0.68rem; font-weight: 900;
      box-shadow: 0 1px 4px rgba(0,0,0,0.2); flex-shrink: 0;
    }}
    .rs-seg-from, .rs-seg-to {{
      font-size: 0.76rem; font-weight: 600;
      color: var(--ink); white-space: nowrap;
    }}
    .rs-seg-arr {{ color: var(--muted); font-size: 0.8rem; margin: 0 2px; }}
    .rs-seg-time {{ font-size: 0.64rem; color: var(--muted); }}
    .rs-transfer {{
      display: flex; flex-direction: column; align-items: center;
      flex-shrink: 0; gap: 2px; padding: 0 2px;
    }}
    .rs-xfer-icon {{ font-size: 1rem; color: var(--muted); }}
    .rs-xfer-label {{ font-size: 0.64rem; color: var(--muted); font-weight: 600; white-space: nowrap; }}
    .rs-close-btn {{
      margin-left: 10px; flex-shrink: 0; background: none;
      border: 1.5px solid var(--border); font-size: 0.82rem;
      color: var(--muted); cursor: pointer; padding: 3px 8px;
      border-radius: 6px; transition: background 0.12s;
      position: sticky; right: 0;
    }}
    .rs-close-btn:hover {{ background: var(--soft); }}
  </style>
</head>
<body>
  <div class="layout">

    <!-- ═══════════════ PANNEAU GAUCHE — Filtres & Planificateur ═══════════════ -->
    <aside class="panel">
      <p class="eyebrow">Graphe &amp; Open Data</p>
      <h1 style="font-size:1.5rem;margin-bottom:6px;">Carte touristique de Paris</h1>

      <!-- SECTION : Point de départ -->
      <div class="panel-section">
        <span class="panel-section-title">&#128205; Point de depart</span>
        <div class="control-block" style="margin-bottom:8px;">
          <button id="locateMe" type="button">&#127759; Utiliser ma position actuelle</button>
        </div>
        <div class="control-block" style="margin-bottom:8px;">
          <input
            id="addressInput"
            type="text"
            placeholder="Ex. 10 rue de Rivoli, Paris"
          >
          <button id="useAddress" type="button" style="margin-top:6px;">Utiliser cette adresse</button>
        </div>
        <div class="origin-card" id="originCard">
          <div class="origin-title">Point de depart</div>
          <div class="origin-main">Aucun point selectionne</div>
          <div class="origin-meta">
            Utilise ta position ou saisis une adresse parisienne.
          </div>
        </div>
      </div>

      <!-- SECTION : Affichage sur la carte -->
      <div class="panel-section">
        <span class="panel-section-title">&#128506; Afficher sur la carte</span>

        <!-- Sélecteurs de catégorie -->
        <div class="cat-btn-grid">
          <button class="cat-btn" data-cat="museum" type="button">
            <span class="cat-icon">&#127963;</span>
            <span class="cat-label">Musees</span>
            <span class="cat-count">86 lieux</span>
          </button>
          <button class="cat-btn" data-cat="tourist_site" type="button">
            <span class="cat-icon">&#127751;</span>
            <span class="cat-label">Sites</span>
            <span class="cat-count">321 lieux</span>
          </button>
          <button class="cat-btn" data-cat="park" type="button">
            <span class="cat-icon">&#127795;</span>
            <span class="cat-label">Parcs</span>
            <span class="cat-count">1 050 lieux</span>
          </button>
          <button class="cat-btn" data-cat="restaurant" type="button">
            <span class="cat-icon">&#127869;</span>
            <span class="cat-label">Restaurants</span>
            <span class="cat-count">8 825 lieux</span>
          </button>
        </div>

        <!-- Filtre ouvert maintenant -->
        <div class="control-block" style="margin-bottom:8px;">
          <div class="inline-choice">
            <input id="openNowFilter" type="checkbox">
            <span>Ouvert actuellement</span>
          </div>
        </div>

        <!-- Toilettes -->
        <div class="control-block" style="margin-bottom:4px;">
          <button id="toggleToilets" class="toilet-toggle" type="button">&#128701; Afficher les toilettes</button>
          <div class="mini-note" id="toiletCount"></div>
        </div>

        <!-- Compteur -->
        <div class="stats" style="margin:8px 0 0;">
          <div><strong id="visibleCount">0</strong> lieux affiches</div>
          <div id="activeSummary" style="font-size:0.82rem;color:#6b7280;margin-top:3px;">
            Selectionnez une categorie ci-dessus
          </div>
        </div>
      </div>

      <!-- SECTION : Planificateur de journée -->
      <div class="panel-section">
        <span class="panel-section-title">&#128197; Planificateur de journee</span>
        <div class="planner-box" id="dayPlannerBox" style="margin-bottom:0;">
          <div class="control-block">
            <label for="planStartTime">Heure de debut</label>
            <input id="planStartTime" type="time" value="09:00">
          </div>

          <span class="section-label">Que faire aujourd'hui ?</span>
          <div class="activity-list">

            <div class="activity-card active" id="card-museum">
              <div class="activity-card-header">
                <input id="activityMuseum" type="checkbox" checked>
                <span class="activity-badge" id="badge-museum">1</span>
                <div class="activity-card-info">
                  <span>Musee</span>
                  <small>Lieu culturel ou historique</small>
                </div>
                <div class="activity-card-order">
                  <button class="order-btn" data-type="museum" data-dir="-1" type="button">&#9650;</button>
                  <button class="order-btn" data-type="museum" data-dir="1" type="button">&#9660;</button>
                </div>
              </div>
              <div class="activity-card-sub">
                <label>Lieu a visiter</label>
                <select id="planMuseumPlace"></select>
              </div>
            </div>

            <div class="activity-card" id="card-tourist_site">
              <div class="activity-card-header">
                <input id="activityTouristSite" type="checkbox">
                <span class="activity-badge" id="badge-tourist_site"></span>
                <div class="activity-card-info">
                  <span>Site touristique</span>
                  <small>Monument, eglise, attraction</small>
                </div>
                <div class="activity-card-order">
                  <button class="order-btn" data-type="tourist_site" data-dir="-1" type="button">&#9650;</button>
                  <button class="order-btn" data-type="tourist_site" data-dir="1" type="button">&#9660;</button>
                </div>
              </div>
              <div class="activity-card-sub">
                <label>Lieu a visiter</label>
                <select id="planTouristSitePlace"></select>
              </div>
            </div>

            <div class="activity-card" id="card-park">
              <div class="activity-card-header">
                <input id="activityGarden" type="checkbox">
                <span class="activity-badge" id="badge-park"></span>
                <div class="activity-card-info">
                  <span>Parc / Jardin</span>
                  <small>Promenade en plein air</small>
                </div>
                <div class="activity-card-order">
                  <button class="order-btn" data-type="park" data-dir="-1" type="button">&#9650;</button>
                  <button class="order-btn" data-type="park" data-dir="1" type="button">&#9660;</button>
                </div>
              </div>
              <div class="activity-card-sub">
                <label>Parc ou jardin</label>
                <select id="planParkPlace"></select>
              </div>
            </div>

            <div class="activity-card active" id="card-restaurant">
              <div class="activity-card-header">
                <input id="activityRestaurant" type="checkbox" checked>
                <span class="activity-badge" id="badge-restaurant">2</span>
                <div class="activity-card-info">
                  <span>Restaurant</span>
                  <small>Pause repas (~1h30)</small>
                </div>
                <div class="activity-card-order">
                  <button class="order-btn" data-type="restaurant" data-dir="-1" type="button">&#9650;</button>
                  <button class="order-btn" data-type="restaurant" data-dir="1" type="button">&#9660;</button>
                </div>
              </div>
              <div class="activity-card-sub">
                <label>Type de cuisine</label>
                <select id="planRestaurantCuisine"></select>
              </div>
            </div>

          </div>
          <button id="planDayButton" type="button">&#127939; Generer ma journee</button>
          <div class="mini-note" style="margin-top:6px;text-align:center;">
            Le programme s'affiche dans le panneau &rarr;
          </div>
        </div>
      </div>

      <!-- Légende -->
      <div class="legend" style="margin-top:6px;">
        <span class="panel-section-title">&#128506; Legende</span>
        <div><strong>Musees</strong> — lieux culturels et historiques</div>
        <div><strong>Sites touristiques</strong> — monuments et attractions</div>
        <div><strong>Parcs</strong> — espaces verts avec durees estimees</div>
        <div><strong>Metro</strong> — lignes colorees avec temps de trajet</div>
      </div>
    </aside>

    <!-- ═══════════════════════ CARTE (centre) ═══════════════════════════════ -->
    <main class="map-wrap">
      <div class="floating-title">
        Clic sur un lieu &rarr; itineraire metro.<br>
        Reseau metro visible en permanence.
      </div>
      <div id="map"></div>

      <!-- Barre des lignes de métro en bas de carte -->
      <div class="metro-lines-bar">
        <span class="metro-lines-bar-label">Metro</span>
        <span class="metro-pill" style="background:#FFBE00;color:#1a1a1a;" title="Ligne 1">1</span>
        <span class="metro-pill" style="background:#0055C8;color:#fff;" title="Ligne 2">2</span>
        <span class="metro-pill" style="background:#6E6E00;color:#fff;" title="Ligne 3">3</span>
        <span class="metro-pill" style="background:#6EC4E8;color:#1a1a1a;" title="Ligne 3bis">3<sup style="font-size:0.6em">bis</sup></span>
        <span class="metro-pill" style="background:#A0006E;color:#fff;" title="Ligne 4">4</span>
        <span class="metro-pill" style="background:#FF7E2E;color:#fff;" title="Ligne 5">5</span>
        <span class="metro-pill" style="background:#6ECA97;color:#1a1a1a;" title="Ligne 6">6</span>
        <span class="metro-pill" style="background:#F49FB3;color:#1a1a1a;" title="Ligne 7">7</span>
        <span class="metro-pill" style="background:#F49FB3;color:#1a1a1a;" title="Ligne 7bis">7<sup style="font-size:0.6em">bis</sup></span>
        <span class="metro-pill" style="background:#D282BE;color:#1a1a1a;" title="Ligne 8">8</span>
        <span class="metro-pill" style="background:#B6BD00;color:#1a1a1a;" title="Ligne 9">9</span>
        <span class="metro-pill" style="background:#C9910D;color:#fff;" title="Ligne 10">10</span>
        <span class="metro-pill" style="background:#704B1C;color:#fff;" title="Ligne 11">11</span>
        <span class="metro-pill" style="background:#007852;color:#fff;" title="Ligne 12">12</span>
        <span class="metro-pill" style="background:#6EC4E8;color:#1a1a1a;" title="Ligne 13">13</span>
        <span class="metro-pill" style="background:#62259D;color:#fff;" title="Ligne 14">14</span>
      </div>

      <!-- Bandeau itinéraire style Maps — visible après calcul de trajet -->
      <div id="routeStrip" style="display:none;"></div>
    </main>

    <!-- ═══════════════ PANNEAU DROIT — Résultats & Itinéraire ═══════════════ -->
    <aside class="result-panel" id="resultPanel">
      <p class="result-panel-header">&#128204; Resultats</p>

      <div class="result-placeholder" id="resultPlaceholder">
        <span class="rp-icon">&#128506;</span>
        Clique sur un lieu de la carte pour voir l'itineraire metro.<br>
        Ou genere ta journee depuis le planificateur &larr;
      </div>

      <div class="note" id="nearestBox" style="display:none;">
        Active la geolocalisation pour voir les lieux les plus proches de toi.
      </div>

      <div class="note" id="infoBox" style="display:none;"></div>

      <div class="route-box" id="routeBox" style="display:none;">
        <h2>Itineraire metro</h2>
        Choisis un point de depart, puis clique sur un lieu.
      </div>

      <div id="dayPlanResult" style="display:none;"></div>
    </aside>

  </div>

  <script
    src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
    integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
    crossorigin=""
  ></script>
  <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
  <script src="https://openingh.openstreetmap.de/opening_hours.js/opening_hours+deps.min.js"></script>
  <script>
    const restaurants = {restaurants_json};
    const museums = {museums_json};
    const touristSites = {tourist_sites_json};
    const parks = {parks_json};
    const toilets = {toilets_json};
    const transportStations = {stations_json};
    const transportEdges = {transport_edges_json};
    const cuisines = {cuisines_json};
    const allPlaces = [...restaurants, ...museums, ...touristSites, ...parks];
    const allPlacesById = Object.fromEntries(allPlaces.map(place => [place.id, place]));
    const stationsById = Object.fromEntries(transportStations.map(station => [station.station_id, station]));

    const map = L.map('map').setView([48.8566, 2.3522], 12);
    L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
    }}).addTo(map);

    const markerGroup = L.markerClusterGroup();
    const transportLayer = L.layerGroup();
    const routeLayer = L.layerGroup();
    const toiletLayer = L.layerGroup();
    map.addLayer(transportLayer);
    map.addLayer(routeLayer);
    map.addLayer(markerGroup);
    // toiletLayer ajouté à la demande via le bouton toggle

    const openNowFilter = document.getElementById('openNowFilter');
    const locateMeButton = document.getElementById('locateMe');
    const useAddressButton = document.getElementById('useAddress');
    const addressInput = document.getElementById('addressInput');
    const visibleCount = document.getElementById('visibleCount');
    const activeSummary = document.getElementById('activeSummary');
    const nearestBox = document.getElementById('nearestBox');
    const infoBox = document.getElementById('infoBox');
    const routeBox = document.getElementById('routeBox');
    const originCard = document.getElementById('originCard');
    const planStartTimeInput = document.getElementById('planStartTime');
    const planRestaurantCuisineSelect = document.getElementById('planRestaurantCuisine');
    const planDayButton = document.getElementById('planDayButton');
    const dayPlanResult = document.getElementById('dayPlanResult');
    const activityRestaurant = document.getElementById('activityRestaurant');
    const activityMuseum = document.getElementById('activityMuseum');
    const activityTouristSite = document.getElementById('activityTouristSite');
    const activityGarden = document.getElementById('activityGarden');

    const resultPlaceholder = document.getElementById('resultPlaceholder');

    // Révèle un élément du panneau résultats et cache le placeholder
    function revealResult(el) {{
      if (resultPlaceholder) resultPlaceholder.style.display = 'none';
      el.style.display = '';
    }}

    // Catégories affichées sur la carte (vide par défaut = aucun marqueur au démarrage)
    const mapActiveCategories = new Set();

    let originMarker = null;
    let originAccuracyCircle = null;
    let routeSource = null;
    let highlightedPlaceId = null;
    let shouldPreserveView = false;

    // Etat de l'ordre des activites : tableau ordonne des types cochés
    // ex: ['museum', 'restaurant'] signifie musée d'abord puis repas
    let activityOrder = ['museum', 'restaurant'];

    const ACTIVITY_TYPES = ['museum', 'tourist_site', 'park', 'restaurant'];

    function getCheckboxForType(type) {{
      return {{ museum: activityMuseum, tourist_site: activityTouristSite, park: activityGarden, restaurant: activityRestaurant }}[type];
    }}

    // ── TOILETTES ──────────────────────────────────────────────────────────────

    function renderToiletLayer() {{
      toiletLayer.clearLayers();
      for (const t of toilets) {{
        const feeLabel = t.fee === 'yes' ? 'Payant' : t.fee === 'no' ? 'Gratuit' : 'Acces inconnu';
        const pmrLabel = t.wheelchair === 'yes' ? ' &mdash; PMR &#9851;' : '';
        const hoursLine = t.opening_hours ? `<br>Horaires : ${{t.opening_hours}}` : '';
        const marker = L.circleMarker([t.latitude, t.longitude], {{
          radius: 6,
          color: '#0891b2',
          fillColor: '#67e8f9',
          fillOpacity: 0.88,
          weight: 1.5,
        }});
        marker.bindPopup(
          `<strong>${{t.name}}</strong><br>${{feeLabel}}${{pmrLabel}}${{hoursLine}}`
        );
        toiletLayer.addLayer(marker);
      }}
    }}

    function findNearestToilet(lat, lon) {{
      // Recherche du noeud de contrainte le plus proche — O(n) sur les noeuds de type "toilet"
      let best = null;
      let bestDist = Infinity;
      for (const t of toilets) {{
        const d = haversineDistanceMeters(lat, lon, t.latitude, t.longitude);
        if (d < bestDist) {{
          bestDist = d;
          best = t;
        }}
      }}
      return best ? {{ toilet: best, distance: bestDist }} : null;
    }}

    // ───────────────────────────────────────────────────────────────────────────

    function updatePlacePickers() {{
      const hasLoc = !!routeSource;

      const distFn = (place) => hasLoc
        ? haversineDistanceMeters(routeSource.latitude, routeSource.longitude, place.latitude, place.longitude)
        : Infinity;

      const sortFn = hasLoc
        ? (arr) => [...arr].sort((a, b) => distFn(a) - distFn(b))
        : (arr) => [...arr].sort((a, b) => a.name.localeCompare(b.name, 'fr'));

      const makeLabel = (place) => {{
        const dur = place.visit_minutes ? ` · ${{formatMinutes(place.visit_minutes)}}` : '';
        if (hasLoc) {{
          const d = distFn(place);
          return `${{place.name}}  (${{formatDistance(d)}}${{dur}})`;
        }}
        return `${{place.name}}${{dur}}`;
      }};

      const fillSelect = (id, places, defaultFrag) => {{
        const select = document.getElementById(id);
        if (!select) return;
        const prev = select.value;
        select.innerHTML = '';
        const validPlaces = places.filter(p => p.id);
        const sorted = sortFn(validPlaces);
        let defaultSet = false;
        for (const place of sorted) {{
          const opt = document.createElement('option');
          opt.value = place.id;
          opt.textContent = makeLabel(place);
          if (!defaultSet && defaultFrag && place.name.toLowerCase().includes(defaultFrag)) {{
            opt.selected = true;
            defaultSet = true;
          }}
          select.appendChild(opt);
        }}
        if (prev) {{
          const exists = Array.from(select.options).some(option => option.value === prev);
          if (exists) {{
            select.value = prev;
          }}
        }}
      }};

      fillSelect('planMuseumPlace', museums, hasLoc ? null : 'louvre');
      fillSelect('planTouristSitePlace', touristSites, hasLoc ? null : 'eiffel');
      fillSelect('planParkPlace', parks.filter(p => p.visit_minutes >= 60), hasLoc ? null : 'luxembourg');

      // Cuisine select only needs to be populated once
      if (!planRestaurantCuisineSelect.options.length) {{
        planRestaurantCuisineSelect.innerHTML = '<option value="all">Tous les styles</option>';
        for (const cuisine of cuisines) {{
          const option = document.createElement('option');
          option.value = cuisine;
          option.textContent = cuisine;
          if (cuisine === 'italian') option.selected = true;
          planRestaurantCuisineSelect.appendChild(option);
        }}
      }}
    }}

    function refreshActivityUI() {{
      for (let i = 0; i < activityOrder.length; i++) {{
        const type = activityOrder[i];
        const card = document.getElementById(`card-${{type}}`);
        if (!card) continue;
        card.classList.add('active');
        const badge = card.querySelector('.activity-badge');
        if (badge) badge.textContent = String(i + 1);
        const upBtn = card.querySelector('[data-dir="-1"]');
        const downBtn = card.querySelector('[data-dir="1"]');
        if (upBtn) upBtn.disabled = (i === 0);
        if (downBtn) downBtn.disabled = (i === activityOrder.length - 1);
        const cb = getCheckboxForType(type);
        if (cb) cb.checked = true;
      }}
      for (const type of ACTIVITY_TYPES) {{
        if (!activityOrder.includes(type)) {{
          const card = document.getElementById(`card-${{type}}`);
          if (card) {{
            card.classList.remove('active');
            const badge = card.querySelector('.activity-badge');
            if (badge) badge.textContent = '';
          }}
          const cb = getCheckboxForType(type);
          if (cb) cb.checked = false;
        }}
      }}
    }}

    function toggleActivity(type) {{
      const idx = activityOrder.indexOf(type);
      if (idx >= 0) {{
        const nonRestaurant = activityOrder.filter(t => t !== 'restaurant');
        if (type !== 'restaurant' && nonRestaurant.length <= 1) {{
          getCheckboxForType(type).checked = true;
          return;
        }}
        activityOrder.splice(idx, 1);
      }} else {{
        activityOrder.push(type);
      }}
      refreshActivityUI();
    }}

    function moveActivity(type, direction) {{
      const idx = activityOrder.indexOf(type);
      if (idx < 0) return;
      const newIdx = idx + direction;
      if (newIdx < 0 || newIdx >= activityOrder.length) return;
      [activityOrder[idx], activityOrder[newIdx]] = [activityOrder[newIdx], activityOrder[idx]];
      refreshActivityUI();
    }}

    function formatDistance(distanceMeters) {{
      if (distanceMeters < 1000) return `${{Math.round(distanceMeters)}} m`;
      return `${{(distanceMeters / 1000).toFixed(2)}} km`;
    }}

    function formatMinutes(minutes) {{
      if (minutes < 60) return `${{minutes}} min`;
      const hours = Math.floor(minutes / 60);
      const rest = minutes % 60;
      if (!rest) return `${{hours}} h`;
      return `${{hours}} h ${{rest}} min`;
    }}

    function formatCoordinates(latitude, longitude) {{
      return `${{latitude.toFixed(5)}}, ${{longitude.toFixed(5)}}`;
    }}

    function parseTimeToMinutes(value) {{
      const [hoursText, minutesText] = (value || '09:00').split(':');
      const hours = Number(hoursText || 0);
      const minutes = Number(minutesText || 0);
      return hours * 60 + minutes;
    }}

    function formatClock(totalMinutes) {{
      const normalized = ((totalMinutes % (24 * 60)) + (24 * 60)) % (24 * 60);
      const hours = Math.floor(normalized / 60);
      const minutes = normalized % 60;
      return `${{String(hours).padStart(2, '0')}}:${{String(minutes).padStart(2, '0')}}`;
    }}

    function walkingMinutesFromMeters(distanceMeters) {{
      return Math.max(1, Math.round((distanceMeters / 1000 / 4.5) * 60));
    }}

    function categoryLabel(category) {{
      if (category === 'museum') return 'musee';
      if (category === 'tourist_site') return 'site touristique';
      if (category === 'park') return 'parc / jardin';
      return 'restaurant';
    }}

    function visitLabel(category) {{
      if (category === 'restaurant') return 'Duree du repas estimee';
      if (category === 'park') return 'Duree de promenade estimee';
      return 'Duree de visite estimee';
    }}

    function stationBadgeHtml(station) {{
      if (!station.line_names.length) return '';

      return station.line_names.map((lineName, index) => {{
        const rawColor = station.line_colors[index] || '0f766e';
        const color = `#${{rawColor.replace('#', '')}}`;
        return `<span class="line-badge" style="background:${{color}};">${{lineName}}</span>`;
      }}).join('');
    }}

    function placePopupHtml(place) {{
      const lines = [
        `<strong>${{place.name}}</strong>`,
        `Categorie : ${{categoryLabel(place.category)}}`
      ];

      if (place.category === 'restaurant') {{
        const cuisineText = place.cuisines.length ? place.cuisines.join(', ') : 'inconnue';
        lines.push(`Cuisine : ${{cuisineText}}`);
      }}

      if (place.visit_minutes) lines.push(`${{visitLabel(place.category)}} : ${{formatMinutes(place.visit_minutes)}}`);
      if (place.address) lines.push(`Adresse : ${{place.address}}`);
      if (place.opening_hours) lines.push(`Horaires : ${{place.opening_hours}}`);
      if (place.phone) lines.push(`Telephone : ${{place.phone}}`);
      if (place.website) lines.push(`<a href="${{place.website}}" target="_blank">Site web</a>`);
      if (typeof place.distance_meters === 'number') lines.push(`Distance : ${{formatDistance(place.distance_meters)}}`);
      lines.push(`<em>Clique pour calculer l'itineraire metro.</em>`);

      return lines.join('<br>');
    }}

    function haversineDistanceMeters(lat1, lon1, lat2, lon2) {{
      const toRadians = (degrees) => degrees * Math.PI / 180;
      const earthRadius = 6371000;
      const dLat = toRadians(lat2 - lat1);
      const dLon = toRadians(lon2 - lon1);
      const a =
        Math.sin(dLat / 2) ** 2 +
        Math.cos(toRadians(lat1)) * Math.cos(toRadians(lat2)) *
        Math.sin(dLon / 2) ** 2;
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
      return earthRadius * c;
    }}

    function withDistance(place) {{
      if (!routeSource) return place;
      return {{
        ...place,
        distance_meters: haversineDistanceMeters(
          routeSource.latitude,
          routeSource.longitude,
          place.latitude,
          place.longitude
        )
      }};
    }}

    function updateNearestBox(places) {{
      if (!routeSource) {{
        nearestBox.innerHTML = "Active la geolocalisation ou saisis une adresse pour voir les lieux les plus proches.";
        return;
      }}

      if (places.length === 0) {{
        nearestBox.innerHTML = "Aucun lieu ne correspond aux filtres actuels autour du point de depart.";
        return;
      }}

      const nearestPlaces = [...places]
        .filter(place => typeof place.distance_meters === 'number')
        .sort((a, b) => a.distance_meters - b.distance_meters)
        .slice(0, 5);

      const lines = [`<strong>Les plus proches de ${{routeSource.label}}</strong>`];
      for (const place of nearestPlaces) {{
        lines.push(`${{place.name}} : ${{formatDistance(place.distance_meters)}}`);
      }}
      nearestBox.innerHTML = lines.join("<br>");
    }}

    function isOpenNow(place) {{
      if (!place.opening_hours || typeof window.opening_hours !== 'function') return false;
      try {{
        const oh = new window.opening_hours(place.opening_hours);
        return oh.getState();
      }} catch (error) {{
        return false;
      }}
    }}

    function currentDataset() {{
      if (mapActiveCategories.size === 0) return [];
      const datasets = [];
      if (mapActiveCategories.has('museum'))       datasets.push(...museums);
      if (mapActiveCategories.has('tourist_site')) datasets.push(...touristSites);
      if (mapActiveCategories.has('park'))         datasets.push(...parks);
      if (mapActiveCategories.has('restaurant'))   datasets.push(...restaurants);
      return datasets;
    }}

    function matchesFilters(place) {{
      if (!mapActiveCategories.has(place.category)) return false;
      if (!openNowFilter.checked) return true;
      return isOpenNow(place);
    }}

    function transportDisplayKey(edge) {{
      const stationPart = [edge.from_station_id, edge.to_station_id].sort().join('|');
      return `${{stationPart}}|${{edge.route_name}}`;
    }}

    function renderTransportLayer() {{
      transportLayer.clearLayers();

      const seenKeys = new Set();
      for (const edge of transportEdges) {{
        const key = transportDisplayKey(edge);
        if (seenKeys.has(key)) continue;
        seenKeys.add(key);

        const polyline = L.polyline(edge.coordinates, {{
          color: edge.route_color || '#0f766e',
          weight: edge.route_name === 'transfer' ? 1.6 : 2.4,
          opacity: edge.route_name === 'transfer' ? 0.28 : 0.54,
          dashArray: edge.route_name === 'transfer' ? '4 6' : null
        }});
        polyline.bindPopup(
          edge.route_name === 'transfer'
            ? `<strong>Correspondance</strong><br>${{edge.from_name}} -> ${{edge.to_name}}<br>${{edge.travel_minutes}} min`
            : `<strong>Ligne ${{edge.route_name}}</strong><br>${{edge.from_name}} -> ${{edge.to_name}}<br>${{edge.travel_minutes}} min`
        );
        transportLayer.addLayer(polyline);
      }}

      for (const station of transportStations) {{
        const marker = L.circleMarker([station.latitude, station.longitude], {{
          radius: 3.6,
          color: '#0f766e',
          weight: 1,
          fillColor: '#14b8a6',
          fillOpacity: 0.74
        }});
        marker.bindPopup(
          `<strong>${{station.name}}</strong><br>Station metro / RER<br>${{stationBadgeHtml(station)}}`
        );
        marker.bindTooltip(
          `<strong>${{station.name}}</strong><br>${{stationBadgeHtml(station)}}`,
          {{
            direction: 'top',
            offset: [0, -4],
            opacity: 0.96
          }}
        );
        transportLayer.addLayer(marker);
      }}
    }}

    function buildGraph() {{
      const adjacency = {{}};
      for (const station of transportStations) {{
        adjacency[station.station_id] = [];
      }}

      for (const edge of transportEdges) {{
        if (!adjacency[edge.from_station_id]) {{
          adjacency[edge.from_station_id] = [];
        }}
        adjacency[edge.from_station_id].push(edge);
      }}
      return adjacency;
    }}

    const metroGraph = buildGraph();

    function findNearestStation(latitude, longitude) {{
      let bestStation = null;
      let bestDistance = Infinity;

      for (const station of transportStations) {{
        const distance = haversineDistanceMeters(
          latitude,
          longitude,
          station.latitude,
          station.longitude
        );
        if (distance < bestDistance) {{
          bestDistance = distance;
          bestStation = station;
        }}
      }}

      return {{
        station: bestStation,
        distanceMeters: bestDistance
      }};
    }}

    function shortestPath(startStationId, endStationId) {{
      const distances = {{}};
      const previousEdge = {{}};
      const previousStation = {{}};
      const visited = new Set();

      for (const station of transportStations) {{
        distances[station.station_id] = Infinity;
      }}
      distances[startStationId] = 0;

      while (true) {{
        let currentStationId = null;
        let currentDistance = Infinity;

        for (const [stationId, distance] of Object.entries(distances)) {{
          if (!visited.has(stationId) && distance < currentDistance) {{
            currentDistance = distance;
            currentStationId = stationId;
          }}
        }}

        if (currentStationId === null) break;
        if (currentStationId === endStationId) break;

        visited.add(currentStationId);

        for (const edge of metroGraph[currentStationId] || []) {{
          const nextStationId = edge.to_station_id;
          const candidate = distances[currentStationId] + edge.travel_minutes;
          if (candidate < distances[nextStationId]) {{
            distances[nextStationId] = candidate;
            previousEdge[nextStationId] = edge;
            previousStation[nextStationId] = currentStationId;
          }}
        }}
      }}

      if (!Number.isFinite(distances[endStationId])) {{
        return null;
      }}

      const pathEdges = [];
      let cursor = endStationId;
      while (cursor !== startStationId) {{
        const edge = previousEdge[cursor];
        if (!edge) break;
        pathEdges.push(edge);
        cursor = previousStation[cursor];
      }}
      pathEdges.reverse();

      return {{
        totalMetroMinutes: distances[endStationId],
        pathEdges
      }};
    }}

    function groupRouteSegments(pathEdges) {{
      if (!pathEdges.length) return [];

      const segments = [];
      let current = null;

      for (const edge of pathEdges) {{
        if (!current || current.route_name !== edge.route_name) {{
          if (current) segments.push(current);
          current = {{
            route_name: edge.route_name,
            route_color: edge.route_color,
            from_name: edge.from_name,
            to_name: edge.to_name,
            travel_minutes: edge.travel_minutes
          }};
        }} else {{
          current.to_name = edge.to_name;
          current.travel_minutes += edge.travel_minutes;
        }}
      }}

      if (current) segments.push(current);
      return segments;
    }}

    function clearRouteVisuals() {{
      routeLayer.clearLayers();
      highlightedPlaceId = null;
      hideRouteStrip();
    }}

    // ─── Bandeau itinéraire en bas de carte ────────────────────────────────────
    const routeStrip   = document.getElementById('routeStrip');
    const metroLinesBar = document.querySelector('.metro-lines-bar');

    function hexIsLight(hex) {{
      const h = hex.replace('#', '');
      const r = parseInt(h.substring(0, 2), 16);
      const g = parseInt(h.substring(2, 4), 16);
      const b = parseInt(h.substring(4, 6), 16);
      return (r * 299 + g * 587 + b * 114) / 1000 > 155;
    }}

    function showRouteStrip(result, placeName) {{
      const segments = groupRouteSegments(result.metro.pathEdges);
      const parts = [];

      // Départ à pied
      parts.push(`
        <div class="rs-node">
          <span class="rs-node-icon">🚶</span>
          <span class="rs-node-label">${{formatMinutes(result.startWalkMinutes)}}</span>
          <span class="rs-node-sub">vers métro</span>
        </div>`);

      for (const seg of segments) {{
        parts.push(`<span class="rs-sep">›</span>`);

        if (seg.route_name === 'transfer') {{
          parts.push(`
            <div class="rs-transfer">
              <span class="rs-xfer-icon">⇄</span>
              <span class="rs-xfer-label">Corresp.</span>
              <span class="rs-node-sub">${{seg.from_name}}</span>
            </div>`);
        }} else {{
          const bg = seg.route_color.startsWith('#') ? seg.route_color : '#' + seg.route_color;
          const tc = hexIsLight(bg) ? '#1a1a1a' : '#ffffff';
          parts.push(`
            <div class="rs-segment">
              <div class="rs-seg-top">
                <span class="rs-seg-badge" style="background:${{bg}};color:${{tc}};">${{seg.route_name}}</span>
                <span class="rs-seg-from">${{seg.from_name}}</span>
                <span class="rs-seg-arr">→</span>
                <span class="rs-seg-to">${{seg.to_name}}</span>
              </div>
              <span class="rs-seg-time">${{formatMinutes(seg.travel_minutes)}}</span>
            </div>`);
        }}
      }}

      // Arrivée à pied + destination
      parts.push(`<span class="rs-sep">›</span>`);
      const shortName = placeName.length > 24 ? placeName.substring(0, 22) + '…' : placeName;
      parts.push(`
        <div class="rs-node">
          <span class="rs-node-icon">🚶</span>
          <span class="rs-node-label">${{formatMinutes(result.endWalkMinutes)}}</span>
          <span class="rs-node-sub" style="color:var(--accent);font-weight:700;">📍 ${{shortName}}</span>
        </div>`);

      routeStrip.innerHTML =
        parts.join('') +
        `<button class="rs-close-btn" onclick="hideRouteStrip()" title="Fermer">✕</button>`;
      routeStrip.style.display = 'flex';
      if (metroLinesBar) metroLinesBar.style.bottom = '68px';
    }}

    function hideRouteStrip() {{
      if (!routeStrip) return;
      routeStrip.style.display = 'none';
      if (metroLinesBar) metroLinesBar.style.bottom = '18px';
    }}

    function updateOriginCard() {{
      if (!routeSource) {{
        originCard.innerHTML = `
          <div class="origin-title">Point de depart</div>
          <div class="origin-main">Aucun point de depart selectionne</div>
          <div class="origin-meta">
            Utilise ta position actuelle ou saisis une adresse parisienne pour obtenir un trajet clair et pratique.
          </div>
        `;
        return;
      }}

      const addressLine = routeSource.address
        ? routeSource.address
        : "Adresse precise non disponible";
      const sourceLine = routeSource.source === 'geolocation'
        ? 'Source : position actuelle'
        : 'Source : adresse saisie';

      originCard.innerHTML = `
        <div class="origin-title">Point de depart</div>
        <div class="origin-main">${{routeSource.label}}</div>
        <div class="origin-meta">
          ${{addressLine}}<br>
          Coordonnees : ${{formatCoordinates(routeSource.latitude, routeSource.longitude)}}<br>
          ${{sourceLine}}
        </div>
      `;
    }}

    function drawRoute(result, place) {{
      routeLayer.clearLayers();

      const routeBoundsParts = [];
      const startPoint = [routeSource.latitude, routeSource.longitude];
      const placePoint = [place.latitude, place.longitude];

      const startWalk = L.polyline(
        [
          startPoint,
          [result.startStation.station.latitude, result.startStation.station.longitude]
        ],
        {{
          color: '#b45309',
          weight: 4,
          opacity: 0.95,
          dashArray: '8 8'
        }}
      );
      routeLayer.addLayer(startWalk);
      routeBoundsParts.push(startWalk);

      for (const edge of result.metro.pathEdges) {{
        const routeLine = L.polyline(edge.coordinates, {{
          color: edge.route_name === 'transfer' ? '#374151' : edge.route_color,
          weight: edge.route_name === 'transfer' ? 4 : 6,
          opacity: 0.94,
          dashArray: edge.route_name === 'transfer' ? '6 8' : null
        }});
        routeLayer.addLayer(routeLine);
        routeBoundsParts.push(routeLine);
      }}

      const endWalk = L.polyline(
        [
          [result.endStation.station.latitude, result.endStation.station.longitude],
          placePoint
        ],
        {{
          color: '#b45309',
          weight: 4,
          opacity: 0.95,
          dashArray: '8 8'
        }}
      );
      routeLayer.addLayer(endWalk);
      routeBoundsParts.push(endWalk);

      const startStationMarker = L.circleMarker(
        [result.startStation.station.latitude, result.startStation.station.longitude],
        {{
          radius: 7,
          color: '#7c2d12',
          fillColor: '#fdba74',
          fillOpacity: 0.95,
          weight: 2
        }}
      ).bindPopup(`<strong>Depart metro</strong><br>${{result.startStation.station.name}}`);
      routeLayer.addLayer(startStationMarker);

      const endStationMarker = L.circleMarker(
        [result.endStation.station.latitude, result.endStation.station.longitude],
        {{
          radius: 7,
          color: '#7c2d12',
          fillColor: '#fdba74',
          fillOpacity: 0.95,
          weight: 2
        }}
      ).bindPopup(`<strong>Arrivee metro</strong><br>${{result.endStation.station.name}}`);
      routeLayer.addLayer(endStationMarker);

      const destinationMarker = L.circleMarker(placePoint, {{
        radius: 8,
        color: '#7f1d1d',
        fillColor: '#ef4444',
        fillOpacity: 0.95,
        weight: 2
      }}).bindPopup(`<strong>Destination</strong><br>${{place.name}}`);
      routeLayer.addLayer(destinationMarker);

      if (routeBoundsParts.length) {{
        const bounds = L.featureGroup(routeBoundsParts).getBounds();
        if (bounds.isValid()) {{
          map.fitBounds(bounds.pad(0.12));
        }}
      }}
    }}

    function addTripToRouteLayer(result, startPoint, endPoint) {{
      const routeBoundsParts = [];

      const startWalk = L.polyline(
        [
          startPoint,
          [result.startStation.station.latitude, result.startStation.station.longitude]
        ],
        {{
          color: '#b45309',
          weight: 4,
          opacity: 0.95,
          dashArray: '8 8'
        }}
      );
      routeLayer.addLayer(startWalk);
      routeBoundsParts.push(startWalk);

      for (const edge of result.metro.pathEdges) {{
        const routeLine = L.polyline(edge.coordinates, {{
          color: edge.route_name === 'transfer' ? '#374151' : edge.route_color,
          weight: edge.route_name === 'transfer' ? 4 : 6,
          opacity: 0.94,
          dashArray: edge.route_name === 'transfer' ? '6 8' : null
        }});
        routeLayer.addLayer(routeLine);
        routeBoundsParts.push(routeLine);
      }}

      const endWalk = L.polyline(
        [
          [result.endStation.station.latitude, result.endStation.station.longitude],
          endPoint
        ],
        {{
          color: '#b45309',
          weight: 4,
          opacity: 0.95,
          dashArray: '8 8'
        }}
      );
      routeLayer.addLayer(endWalk);
      routeBoundsParts.push(endWalk);

      return routeBoundsParts;
    }}

    function computeTripBetweenPointAndPlace(startPoint, place) {{
      const startStation = findNearestStation(startPoint.latitude, startPoint.longitude);
      const endStation = findNearestStation(place.latitude, place.longitude);

      if (!startStation.station || !endStation.station) {{
        return null;
      }}

      const metro = shortestPath(startStation.station.station_id, endStation.station.station_id);
      if (!metro) {{
        return null;
      }}

      const startWalkMinutes = walkingMinutesFromMeters(startStation.distanceMeters);
      const endWalkMinutes = walkingMinutesFromMeters(endStation.distanceMeters);

      return {{
        startStation,
        endStation,
        startWalkMinutes,
        endWalkMinutes,
        metro,
        totalMinutes: startWalkMinutes + metro.totalMetroMinutes + endWalkMinutes
      }};
    }}

    function chooseRestaurantNearPlace(place, cuisine) {{
      let candidates = restaurants.filter(restaurant => restaurant.name);
      if (cuisine && cuisine !== 'all') {{
        candidates = candidates.filter(restaurant => restaurant.cuisines.includes(cuisine));
      }}

      if (!candidates.length) {{
        return null;
      }}

      const ranked = candidates
        .map(restaurant => ({{
          restaurant,
          distance: haversineDistanceMeters(
            place.latitude,
            place.longitude,
            restaurant.latitude,
            restaurant.longitude
          )
        }}))
        .sort((a, b) => a.distance - b.distance);

      return ranked[0];
    }}

    function renderRouteSummary(place, result) {{
      const segments = groupRouteSegments(result.metro.pathEdges);
      const totalMinutes =
        result.startWalkMinutes +
        result.metro.totalMetroMinutes +
        result.endWalkMinutes;

      const detailParts = [];
      if (segments.length) {{
        for (const segment of segments) {{
          if (segment.route_name === 'transfer') {{
            detailParts.push(
              `<div class="route-step">Correspondance entre <strong>${{segment.from_name}}</strong> et <strong>${{segment.to_name}}</strong> (${{formatMinutes(segment.travel_minutes)}})</div>`
            );
          }} else {{
            detailParts.push(
              `<div class="route-step"><span class="line-badge" style="background:${{segment.route_color}};">${{segment.route_name}}</span> ${{segment.from_name}} -> ${{segment.to_name}} (${{formatMinutes(segment.travel_minutes)}})</div>`
            );
          }}
        }}
      }}

      routeBox.innerHTML = `
        <h2>Itineraire metro</h2>
        <div class="route-summary">
          <strong>Destination :</strong> ${{place.name}}<br>
          <strong>Depart :</strong> ${{routeSource.label}}
          <div class="route-grid">
            <div class="route-metric">
              <strong>Temps total</strong>
              ${{formatMinutes(totalMinutes)}}
            </div>
            <div class="route-metric">
              <strong>Temps metro</strong>
              ${{formatMinutes(result.metro.totalMetroMinutes)}}
            </div>
            <div class="route-metric">
              <strong>Marche depart</strong>
              ${{formatMinutes(result.startWalkMinutes)}} vers ${{result.startStation.station.name}}
            </div>
            <div class="route-metric">
              <strong>Marche arrivee</strong>
              ${{formatMinutes(result.endWalkMinutes)}} depuis ${{result.endStation.station.name}}
            </div>
          </div>
        </div>
        <button id="toggleRouteDetails" class="route-toggle" type="button">Voir l'itineraire en detail</button>
        <div class="route-details" id="routeDetails" hidden>
          <div class="route-step"><strong>Depart a pied :</strong> rejoins <strong>${{result.startStation.station.name}}</strong> en ${{formatMinutes(result.startWalkMinutes)}} (${{formatDistance(result.startStation.distanceMeters)}})</div>
          ${{detailParts.join('')}}
          <div class="route-step"><strong>Arrivee a pied :</strong> depuis <strong>${{result.endStation.station.name}}</strong>, marche encore ${{formatMinutes(result.endWalkMinutes)}} (${{formatDistance(result.endStation.distanceMeters)}}) jusqu'a <strong>${{place.name}}</strong></div>
        </div>
      `;

      const toggleButton = document.getElementById('toggleRouteDetails');
      const detailsBox = document.getElementById('routeDetails');
      if (toggleButton && detailsBox) {{
        toggleButton.addEventListener('click', () => {{
          const isHidden = detailsBox.hasAttribute('hidden');
          if (isHidden) {{
            detailsBox.removeAttribute('hidden');
            toggleButton.textContent = "Masquer le detail";
          }} else {{
            detailsBox.setAttribute('hidden', '');
            toggleButton.textContent = "Voir l'itineraire en detail";
          }}
        }});
      }}

      // Bandeau en bas de carte
      showRouteStrip(result, place.name);
    }}

    function computeRouteToPlace(placeId) {{
      const place = allPlacesById[placeId];
      if (!place) return;

      if (!routeSource) {{
        routeBox.innerHTML = "<h2>Itineraire metro</h2>Choisis d'abord un point de depart avec la geolocalisation ou une adresse.";
        infoBox.innerHTML = "Le calcul d'itineraire a besoin d'un point de depart.";
        return;
      }}

      highlightedPlaceId = placeId;
      const startStation = findNearestStation(routeSource.latitude, routeSource.longitude);
      const endStation = findNearestStation(place.latitude, place.longitude);

      if (!startStation.station || !endStation.station) {{
        routeBox.innerHTML = "<h2>Itineraire metro</h2>Aucune station exploitable n'a ete trouvee.";
        return;
      }}

      const metro = shortestPath(startStation.station.station_id, endStation.station.station_id);
      if (!metro) {{
        routeBox.innerHTML = "<h2>Itineraire metro</h2>Aucun chemin metro n'a ete trouve entre ces deux stations.";
        return;
      }}

      const result = {{
        startStation,
        endStation,
        startWalkMinutes: walkingMinutesFromMeters(startStation.distanceMeters),
        endWalkMinutes: walkingMinutesFromMeters(endStation.distanceMeters),
        metro
      }};

      drawRoute(result, place);
      renderRouteSummary(place, result);
      infoBox.innerHTML = `Itineraire calcule vers <strong>${{place.name}}</strong> par plus court chemin sur le graphe de transport.`;
    }}

    // ─── Planificateur generalisé (N activites dans l'ordre choisi) ────────────

    function getVisitDuration(activity) {{
      if (activity.type === 'restaurant') return 90;
      const defaults = {{ museum: 120, tourist_site: 60, park: 60 }};
      return Number(activity.place.visit_minutes || defaults[activity.type] || 60);
    }}

    function renderGeneralDayPlan(resolvedActivities, trips, startMinutes) {{
      let totalTime = 0;
      for (let i = 0; i < resolvedActivities.length; i++) {{
        totalTime += trips[i].totalMinutes + getVisitDuration(resolvedActivities[i]);
      }}

      const summaryLines = resolvedActivities.map((a, i) => {{
        const dur = getVisitDuration(a);
        return `<div class="schedule-item" style="margin:4px 0;"><span class="schedule-time" style="min-width:32px;font-size:0.82rem;">${{i + 1}}</span><strong>${{a.place.name}}</strong> — ${{visitLabel(a.type)}} : ${{formatMinutes(dur)}}</div>`;
      }}).join('');

      let html = `
        <div class="route-summary">
          <strong>Programme propose</strong> (${{formatMinutes(totalTime)}} au total)<br>
          Depart : ${{routeSource.label}}
        </div>
        ${{summaryLines}}
        <div style="margin-top:10px;">`;

      let currentTime = startMinutes;
      html += `<div class="schedule-item"><span class="schedule-time">${{formatClock(currentTime)}}</span>Depart depuis ${{routeSource.label}}</div>`;

      for (let i = 0; i < resolvedActivities.length; i++) {{
        const activity = resolvedActivities[i];
        const trip = trips[i];
        const dur = getVisitDuration(activity);
        const verb = activity.type === 'restaurant' ? 'Repas' : activity.type === 'park' ? 'Promenade' : 'Visite';
        currentTime += trip.totalMinutes;
        html += `<div class="schedule-item"><span class="schedule-time">${{formatClock(currentTime)}}</span>Arrivee a <strong>${{activity.place.name}}</strong></div>`;
        currentTime += dur;
        html += `<div class="schedule-item"><span class="schedule-time">${{formatClock(currentTime)}}</span>Fin — ${{verb}} (${{formatMinutes(dur)}})</div>`;

        // Suggestion toilette la plus proche apres chaque activite longue (>= 60 min)
        if (dur >= 60 && toilets.length > 0) {{
          const result = findNearestToilet(activity.place.latitude, activity.place.longitude);
          if (result && result.distance < 600) {{
            const wc = result.toilet;
            const feeStr = wc.fee === 'yes' ? ' (payant)' : wc.fee === 'no' ? ' (gratuit)' : '';
            const pmrStr = wc.wheelchair === 'yes' ? ' &#9851;' : '';
            html += `<div class="schedule-item schedule-toilet">&#x1F6BB; <strong>Toilette la plus proche</strong> : ${{wc.name}}${{feeStr}}${{pmrStr}} &mdash; ${{formatDistance(result.distance)}}</div>`;
          }}
        }}
      }}

      html += `<div class="mini-note">Temps de trajet metro inclus dans chaque etape.</div></div>`;
      dayPlanResult.innerHTML = html;
    }}

    function drawGeneralDayPlanOnMap(resolvedActivities, trips) {{
      routeLayer.clearLayers();
      const routeBoundsParts = [];
      const markerColors = {{
        museum:        {{ border: '#1d4ed8', fill: '#60a5fa' }},
        tourist_site:  {{ border: '#7c3aed', fill: '#a78bfa' }},
        park:          {{ border: '#166534', fill: '#4ade80' }},
        restaurant:    {{ border: '#c2410c', fill: '#fda172' }},
      }};

      let prevPoint = [routeSource.latitude, routeSource.longitude];

      for (let i = 0; i < resolvedActivities.length; i++) {{
        const activity = resolvedActivities[i];
        const endPoint = [activity.place.latitude, activity.place.longitude];
        routeBoundsParts.push(...addTripToRouteLayer(trips[i], prevPoint, endPoint));
        const c = markerColors[activity.type] || markerColors.museum;
        const label = activity.type === 'restaurant' ? 'Restaurant' : categoryLabel(activity.type);
        const marker = L.circleMarker(endPoint, {{
          radius: 9, color: c.border, fillColor: c.fill, fillOpacity: 0.95, weight: 2
        }}).bindPopup(`<strong>${{i + 1}}. ${{label}}</strong><br>${{activity.place.name}}`);
        routeLayer.addLayer(marker);
        routeBoundsParts.push(marker);
        prevPoint = endPoint;
      }}

      // Ajouter les marqueurs de toilette pour chaque activite longue
      for (const activity of resolvedActivities) {{
        const dur = getVisitDuration(activity);
        if (dur >= 60 && toilets.length > 0) {{
          const result = findNearestToilet(activity.place.latitude, activity.place.longitude);
          if (result && result.distance < 600) {{
            const wc = result.toilet;
            const feeStr = wc.fee === 'yes' ? ' (payant)' : wc.fee === 'no' ? ' (gratuit)' : '';
            const wcMarker = L.circleMarker([wc.latitude, wc.longitude], {{
              radius: 7, color: '#0891b2', fillColor: '#67e8f9', fillOpacity: 0.9, weight: 2,
            }}).bindPopup(`&#x1F6BB; <strong>${{wc.name}}</strong>${{feeStr}}<br>A ${{formatDistance(result.distance)}} de ${{activity.place.name}}`);
            routeLayer.addLayer(wcMarker);
            routeBoundsParts.push(wcMarker);
          }}
        }}
      }}

      const bounds = L.featureGroup(routeBoundsParts).getBounds();
      if (bounds.isValid()) map.fitBounds(bounds.pad(0.12));
    }}

    function generateDayPlan() {{
      revealResult(dayPlanResult);
      revealResult(infoBox);
      dayPlanResult.innerHTML = "Calcul du programme en cours...";

      if (!routeSource) {{
        dayPlanResult.innerHTML = "Choisis d'abord un point de depart (geolocalisation ou adresse).";
        infoBox.innerHTML = "Le planificateur a besoin d'un point de depart pour organiser la journee.";
        return;
      }}
      if (!activityOrder.length) {{
        dayPlanResult.innerHTML = "Coche au moins une activite.";
        return;
      }}

      try {{
        // Resoudre le lieu de chaque activite
        const resolvedActivities = [];
        const placeSelectIds = {{ museum: 'planMuseumPlace', tourist_site: 'planTouristSitePlace', park: 'planParkPlace' }};

        for (const type of activityOrder) {{
          if (type === 'restaurant') {{
            resolvedActivities.push({{ type, place: null, cuisine: planRestaurantCuisineSelect.value }});
          }} else {{
            const select = document.getElementById(placeSelectIds[type]);
            if (!select || !select.value) {{
              dayPlanResult.innerHTML = `Aucun lieu disponible pour : ${{categoryLabel(type)}}. Recharge la page.`;
              return;
            }}
            const place = allPlacesById[select.value];
            if (!place) {{
              dayPlanResult.innerHTML = `Lieu introuvable pour : ${{categoryLabel(type)}}. Choisis un autre lieu.`;
              return;
            }}
            resolvedActivities.push({{ type, place }});
          }}
        }}

        // Resoudre les restaurants (proche du voisin le plus pertinent)
        for (let i = 0; i < resolvedActivities.length; i++) {{
          if (resolvedActivities[i].type !== 'restaurant') continue;
          const refPlace = resolvedActivities[i - 1]?.place || resolvedActivities[i + 1]?.place || routeSource;
          const choice = chooseRestaurantNearPlace(refPlace, resolvedActivities[i].cuisine);
          if (!choice) {{
            dayPlanResult.innerHTML = "Aucun restaurant correspondant trouve. Essaie 'Tous les styles'.";
            return;
          }}
          resolvedActivities[i].place = choice.restaurant;
        }}

        // Calculer les trajets en chaine
        const trips = [];
        let currentPoint = routeSource;
        for (const activity of resolvedActivities) {{
          const trip = computeTripBetweenPointAndPlace(currentPoint, activity.place);
          if (!trip) {{
            dayPlanResult.innerHTML = `Trajet introuvable vers ${{activity.place.name}}. Essaie un autre lieu.`;
            return;
          }}
          trips.push(trip);
          currentPoint = {{ label: activity.place.name, latitude: activity.place.latitude, longitude: activity.place.longitude }};
        }}

        const startMinutes = parseTimeToMinutes(planStartTimeInput.value);
        renderGeneralDayPlan(resolvedActivities, trips, startMinutes);
        drawGeneralDayPlanOnMap(resolvedActivities, trips);
        infoBox.innerHTML = `Journee organisee : ${{resolvedActivities.map(a => a.place.name).join(' > ')}}`;

      }} catch (err) {{
        dayPlanResult.innerHTML = `Erreur inattendue : ${{err.message}}. Ouvre la console (F12) pour plus de details.`;
        console.error('generateDayPlan error:', err);
      }}
    }}

    // ─────────────────────────────────────────────────────────────────────────

    function OBSOLETE_renderDayPlan(place, restaurantChoice, tripToPlace, tripToRestaurant) {{
      const startMinutes = parseTimeToMinutes(planStartTimeInput.value);
      const mealDuration = 90;
      const defaultVisit = place.category === 'museum' ? 120 : place.category === 'park' ? 60 : 75;
      const visitDuration = Number(place.visit_minutes || defaultVisit);
      const activityVerb = place.category === 'park' ? 'promenade' : 'visite';

      const leaveAt = startMinutes;
      const arriveMainAt = leaveAt + tripToPlace.totalMinutes;
      const visitEndAt = arriveMainAt + visitDuration;
      const arriveRestaurantAt = visitEndAt + tripToRestaurant.totalMinutes;
      const lunchEndAt = arriveRestaurantAt + mealDuration;

      dayPlanResult.innerHTML = `
        <div class="route-summary">
          <strong>Programme propose</strong><br>
          Depart depuis <strong>${{routeSource.label}}</strong><br>
          Lieu principal : <strong>${{place.name}}</strong><br>
          Restaurant conseille : <strong>${{restaurantChoice.restaurant.name}}</strong>
        </div>
        <div class="route-grid">
          <div class="route-metric">
            <strong>Temps total estime</strong>
            ${{formatMinutes(lunchEndAt - leaveAt)}}
          </div>
          <div class="route-metric">
            <strong>${{visitLabel(place.category)}}</strong>
            ${{formatMinutes(visitDuration)}}
          </div>
          <div class="route-metric">
            <strong>Trajet vers le lieu</strong>
            ${{formatMinutes(tripToPlace.totalMinutes)}}
          </div>
          <div class="route-metric">
            <strong>Trajet vers repas</strong>
            ${{formatMinutes(tripToRestaurant.totalMinutes)}}
          </div>
        </div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(leaveAt)}}</span>Depart depuis ${{routeSource.label}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(arriveMainAt)}}</span>Arrivee a <strong>${{place.name}}</strong> — ${{activityVerb}} pendant ${{formatMinutes(visitDuration)}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(visitEndAt)}}</span>Fin de la ${{activityVerb}}, trajet vers le restaurant</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(arriveRestaurantAt)}}</span>Arrivee a <strong>${{restaurantChoice.restaurant.name}}</strong> pour un repas d'environ ${{formatMinutes(mealDuration)}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(lunchEndAt)}}</span>Fin estimee du programme</div>
        <div class="mini-note">
          Distance entre le lieu principal et le restaurant : ${{formatDistance(restaurantChoice.distance)}}.
        </div>
      `;
    }}

    function renderDayPlanRestaurantFirst(place, restaurantChoice, tripToRestaurant, tripToPlaceFromRestaurant) {{
      const startMinutes = parseTimeToMinutes(planStartTimeInput.value);
      const mealDuration = 90;
      const defaultVisit = place.category === 'museum' ? 120 : place.category === 'park' ? 60 : 75;
      const visitDuration = Number(place.visit_minutes || defaultVisit);
      const activityVerb = place.category === 'park' ? 'promenade' : 'visite';

      const leaveAt = startMinutes;
      const arriveRestaurantAt = leaveAt + tripToRestaurant.totalMinutes;
      const lunchEndAt = arriveRestaurantAt + mealDuration;
      const arriveVisitAt = lunchEndAt + tripToPlaceFromRestaurant.totalMinutes;
      const visitEndAt = arriveVisitAt + visitDuration;

      dayPlanResult.innerHTML = `
        <div class="route-summary">
          <strong>Programme propose</strong><br>
          Depart depuis <strong>${{routeSource.label}}</strong><br>
          Restaurant en premier : <strong>${{restaurantChoice.restaurant.name}}</strong><br>
          Puis visite de <strong>${{place.name}}</strong>
        </div>
        <div class="route-grid">
          <div class="route-metric">
            <strong>Temps total estime</strong>
            ${{formatMinutes(visitEndAt - leaveAt)}}
          </div>
          <div class="route-metric">
            <strong>Pause repas</strong>
            ${{formatMinutes(mealDuration)}}
          </div>
          <div class="route-metric">
            <strong>Trajet vers repas</strong>
            ${{formatMinutes(tripToRestaurant.totalMinutes)}}
          </div>
          <div class="route-metric">
            <strong>Trajet vers visite</strong>
            ${{formatMinutes(tripToPlaceFromRestaurant.totalMinutes)}}
          </div>
        </div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(leaveAt)}}</span>Depart depuis ${{routeSource.label}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(arriveRestaurantAt)}}</span>Arrivee a <strong>${{restaurantChoice.restaurant.name}}</strong> pour le repas</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(lunchEndAt)}}</span>Fin du repas, puis trajet vers <strong>${{place.name}}</strong></div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(arriveVisitAt)}}</span>Arrivee a <strong>${{place.name}}</strong> — ${{activityVerb}} pendant ${{formatMinutes(visitDuration)}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(visitEndAt)}}</span>Fin estimee du programme</div>
        <div class="mini-note">
          Distance entre le restaurant et le lieu principal : ${{formatDistance(restaurantChoice.distance)}}.
        </div>
      `;
    }}

    function renderDayPlanWithoutRestaurant(place, tripToPlace) {{
      const startMinutes = parseTimeToMinutes(planStartTimeInput.value);
      const defaultVisit = place.category === 'museum' ? 120 : place.category === 'park' ? 60 : 75;
      const visitDuration = Number(place.visit_minutes || defaultVisit);
      const activityVerb = place.category === 'park' ? 'promenade' : 'visite';
      const leaveAt = startMinutes;
      const arriveMainAt = leaveAt + tripToPlace.totalMinutes;
      const visitEndAt = arriveMainAt + visitDuration;

      dayPlanResult.innerHTML = `
        <div class="route-summary">
          <strong>Programme propose</strong><br>
          Depart depuis <strong>${{routeSource.label}}</strong><br>
          Lieu principal : <strong>${{place.name}}</strong><br>
          Pause restaurant non demandee pour cette journee
        </div>
        <div class="route-grid">
          <div class="route-metric">
            <strong>Temps total estime</strong>
            ${{formatMinutes(visitEndAt - leaveAt)}}
          </div>
          <div class="route-metric">
            <strong>${{visitLabel(place.category)}}</strong>
            ${{formatMinutes(visitDuration)}}
          </div>
          <div class="route-metric">
            <strong>Trajet vers le lieu</strong>
            ${{formatMinutes(tripToPlace.totalMinutes)}}
          </div>
          <div class="route-metric">
            <strong>Activite</strong>
            ${{categoryLabel(place.category)}}
          </div>
        </div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(leaveAt)}}</span>Depart depuis ${{routeSource.label}}</div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(arriveMainAt)}}</span>Arrivee a <strong>${{place.name}}</strong></div>
        <div class="schedule-item"><span class="schedule-time">${{formatClock(visitEndAt)}}</span>Fin de la ${{activityVerb}}</div>
      `;
    }}

    function drawDayPlanOnMap(place, restaurantChoice, tripToPlace, tripToRestaurant) {{
      routeLayer.clearLayers();

      const routeBoundsParts = [];
      routeBoundsParts.push(...addTripToRouteLayer(
        tripToPlace,
        [routeSource.latitude, routeSource.longitude],
        [place.latitude, place.longitude]
      ));
      routeBoundsParts.push(...addTripToRouteLayer(
        tripToRestaurant,
        [place.latitude, place.longitude],
        [restaurantChoice.restaurant.latitude, restaurantChoice.restaurant.longitude]
      ));

      const mainPlaceMarker = L.circleMarker([place.latitude, place.longitude], {{
        radius: 8,
        color: '#1d4ed8',
        fillColor: '#60a5fa',
        fillOpacity: 0.95,
        weight: 2
      }}).bindPopup(`<strong>Lieu principal</strong><br>${{place.name}}`);
      routeLayer.addLayer(mainPlaceMarker);

      const restaurantMarker = L.circleMarker([restaurantChoice.restaurant.latitude, restaurantChoice.restaurant.longitude], {{
        radius: 8,
        color: '#166534',
        fillColor: '#4ade80',
        fillOpacity: 0.95,
        weight: 2
      }}).bindPopup(`<strong>Restaurant conseille</strong><br>${{restaurantChoice.restaurant.name}}`);
      routeLayer.addLayer(restaurantMarker);

      routeBoundsParts.push(mainPlaceMarker, restaurantMarker);
      const bounds = L.featureGroup(routeBoundsParts).getBounds();
      if (bounds.isValid()) {{
        map.fitBounds(bounds.pad(0.12));
      }}
    }}

    function drawDayPlanRestaurantFirstOnMap(place, restaurantChoice, tripToRestaurant, tripToPlaceFromRestaurant) {{
      routeLayer.clearLayers();

      const routeBoundsParts = [];
      routeBoundsParts.push(...addTripToRouteLayer(
        tripToRestaurant,
        [routeSource.latitude, routeSource.longitude],
        [restaurantChoice.restaurant.latitude, restaurantChoice.restaurant.longitude]
      ));
      routeBoundsParts.push(...addTripToRouteLayer(
        tripToPlaceFromRestaurant,
        [restaurantChoice.restaurant.latitude, restaurantChoice.restaurant.longitude],
        [place.latitude, place.longitude]
      ));

      const restaurantMarker = L.circleMarker([restaurantChoice.restaurant.latitude, restaurantChoice.restaurant.longitude], {{
        radius: 8,
        color: '#166534',
        fillColor: '#4ade80',
        fillOpacity: 0.95,
        weight: 2
      }}).bindPopup(`<strong>Restaurant en premier</strong><br>${{restaurantChoice.restaurant.name}}`);
      routeLayer.addLayer(restaurantMarker);

      const mainPlaceMarker = L.circleMarker([place.latitude, place.longitude], {{
        radius: 8,
        color: '#1d4ed8',
        fillColor: '#60a5fa',
        fillOpacity: 0.95,
        weight: 2
      }}).bindPopup(`<strong>Visite ensuite</strong><br>${{place.name}}`);
      routeLayer.addLayer(mainPlaceMarker);

      routeBoundsParts.push(mainPlaceMarker, restaurantMarker);
      const bounds = L.featureGroup(routeBoundsParts).getBounds();
      if (bounds.isValid()) {{
        map.fitBounds(bounds.pad(0.12));
      }}
    }}

    function OBSOLETE_generateDayPlan() {{
      if (!routeSource) {{
        dayPlanResult.innerHTML = "Choisis d'abord un point de depart avec la geolocalisation ou une adresse.";
        return;
      }}

      const place = allPlacesById[planMainPlaceSelect.value];
      if (!place) {{
        dayPlanResult.innerHTML = "Choisis un lieu principal pour organiser la journee.";
        return;
      }}

      const tripToPlace = computeTripBetweenPointAndPlace(routeSource, place);
      if (!tripToPlace) {{
        dayPlanResult.innerHTML = "Le graphe de transport n'a pas permis de construire ce programme.";
        return;
      }}

      highlightedPlaceId = place.id;
      if (!activityRestaurant.checked) {{
        routeLayer.clearLayers();
        drawRoute(tripToPlace, place);
        renderDayPlanWithoutRestaurant(place, tripToPlace);
        infoBox.innerHTML = `Journee organisee autour de <strong>${{place.name}}</strong> sans pause restaurant.`;
        return;
      }}

      const selectedCuisine = planRestaurantCuisineSelect.value;
      const restaurantChoice = chooseRestaurantNearPlace(place, selectedCuisine);
      if (!restaurantChoice) {{
        dayPlanResult.innerHTML = "Aucun restaurant correspondant n'a ete trouve pour ce lieu.";
        return;
      }}

      const planOrder = planOrderSelect.value;

      if (planOrder === 'restaurant_then_visit') {{
        const tripToRestaurantFirst = computeTripBetweenPointAndPlace(routeSource, restaurantChoice.restaurant);
        const tripToPlaceFromRestaurant = computeTripBetweenPointAndPlace(
          {{
            label: restaurantChoice.restaurant.name,
            latitude: restaurantChoice.restaurant.latitude,
            longitude: restaurantChoice.restaurant.longitude
          }},
          place
        );

        if (!tripToRestaurantFirst || !tripToPlaceFromRestaurant) {{
          dayPlanResult.innerHTML = "Le graphe de transport n'a pas permis de construire l'ordre restaurant puis visite.";
          return;
        }}

        drawDayPlanRestaurantFirstOnMap(place, restaurantChoice, tripToRestaurantFirst, tripToPlaceFromRestaurant);
        renderDayPlanRestaurantFirst(place, restaurantChoice, tripToRestaurantFirst, tripToPlaceFromRestaurant);
        infoBox.innerHTML = `Journee organisee avec <strong>restaurant puis visite</strong> autour de <strong>${{place.name}}</strong>.`;
        return;
      }}

      const tripToRestaurant = computeTripBetweenPointAndPlace(
        {{
          label: place.name,
          latitude: place.latitude,
          longitude: place.longitude
        }},
        restaurantChoice.restaurant
      );

      if (!tripToRestaurant) {{
        dayPlanResult.innerHTML = "Le graphe de transport n'a pas permis de trouver le trajet vers le restaurant.";
        return;
      }}

      drawDayPlanOnMap(place, restaurantChoice, tripToPlace, tripToRestaurant);
      renderDayPlan(place, restaurantChoice, tripToPlace, tripToRestaurant);
      infoBox.innerHTML = `Journee organisee avec <strong>visite puis restaurant</strong> autour de <strong>${{place.name}}</strong>.`;
    }}

    function renderPlaces() {{
      markerGroup.clearLayers();

      const visiblePlaces = currentDataset().filter(matchesFilters).map(withDistance);
      const markers = [];

      for (const place of visiblePlaces) {{
        const marker = L.marker([place.latitude, place.longitude], {{
          title: place.name
        }});
        marker.bindPopup(placePopupHtml(place));
        marker.on('click', () => computeRouteToPlace(place.id));
        markers.push(marker);
      }}

      markerGroup.addLayers(markers);
      visibleCount.textContent = String(visiblePlaces.length);
      updateNearestBox(visiblePlaces);

      const catNames = {{ museum: 'Musees', tourist_site: 'Sites', park: 'Parcs', restaurant: 'Restos' }};
      const selectedLabels = [...mapActiveCategories].map(c => catNames[c] || c);
      if (mapActiveCategories.size === 0) {{
        activeSummary.textContent = 'Selectionnez une categorie ci-dessus';
      }} else {{
        const labelText = selectedLabels.join(', ');
        activeSummary.textContent = openNowFilter.checked
          ? `${{labelText}} · ouverts maintenant`
          : labelText;
      }}

      if (shouldPreserveView) {{
        return;
      }}

      if (markers.length > 0 && highlightedPlaceId === null) {{
        const bounds = L.featureGroup(markers).getBounds();
        if (bounds.isValid()) {{
          const parisBounds = L.latLngBounds([[48.815, 2.224], [48.902, 2.469]]);
          if (parisBounds.contains(bounds.getSouthWest()) && parisBounds.contains(bounds.getNorthEast())) {{
            map.fitBounds(bounds.pad(0.08));
          }} else {{
            map.setView([48.8566, 2.3522], 12);
          }}
        }}
      }} else if (markers.length === 0 && highlightedPlaceId === null) {{
        map.setView([48.8566, 2.3522], 12);
      }}
    }}

    function renderView() {{
      renderTransportLayer();
      renderPlaces();
    }}

    function updateControls() {{
      // Plus de filtres par type — rien a désactiver
    }}

    function updateOriginVisual(latitude, longitude, label, accuracyMeters) {{
      if (originMarker) map.removeLayer(originMarker);
      if (originAccuracyCircle) map.removeLayer(originAccuracyCircle);

      originMarker = L.marker([latitude, longitude], {{
        title: label
      }}).addTo(map).bindPopup(label).openPopup();

      if (accuracyMeters) {{
        originAccuracyCircle = L.circle([latitude, longitude], {{
          radius: accuracyMeters,
          color: '#b45309',
          fillColor: '#f59e0b',
          fillOpacity: 0.15
        }}).addTo(map);
      }} else {{
        originAccuracyCircle = null;
      }}
    }}

    function setRouteSource(label, latitude, longitude, accuracyMeters, source, address) {{
      routeSource = {{
        label,
        latitude,
        longitude,
        source,
        address: address || ''
      }};
      shouldPreserveView = true;
      updateOriginVisual(latitude, longitude, label, accuracyMeters);
      updateOriginCard();
      map.flyTo([latitude, longitude], 15, {{
        animate: true,
        duration: 1.3
      }});
      revealResult(routeBox);
      revealResult(nearestBox);
      revealResult(infoBox);
      routeBox.innerHTML = `<h2>Itineraire metro</h2>Point de depart actif : <strong>${{label}}</strong><br>Clique maintenant sur un lieu pour calculer le plus court chemin.`;
      renderView();
      updatePlacePickers();
    }}

    async function reverseGeocode(latitude, longitude) {{
      try {{
        const url = `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${{encodeURIComponent(latitude)}}&lon=${{encodeURIComponent(longitude)}}`;
        const response = await fetch(url, {{
          headers: {{
            "Accept": "application/json"
          }}
        }});
        if (!response.ok) return "";
        const data = await response.json();
        return data.display_name || "";
      }} catch (error) {{
        return "";
      }}
    }}

    async function handleLocationSuccess(position) {{
      const latitude = position.coords.latitude;
      const longitude = position.coords.longitude;
      const accuracy = position.coords.accuracy || 0;
      const address = await reverseGeocode(latitude, longitude);
      setRouteSource("Position actuelle", latitude, longitude, accuracy, 'geolocation', address);
      infoBox.innerHTML = "Position detectee. Clique maintenant sur un lieu pour calculer l'itineraire metro.";
    }}

    function handleLocationError(error) {{
      const message = error && error.message ? error.message : "La position n'a pas pu etre recuperee.";
      infoBox.innerHTML = `Geolocalisation impossible : <strong>${{message}}</strong>`;
    }}

    function locateUser() {{
      if (!navigator.geolocation) {{
        infoBox.innerHTML = "La geolocalisation n'est pas prise en charge par ce navigateur.";
        return;
      }}

      infoBox.innerHTML = "Demande de geolocalisation en cours...";
      navigator.geolocation.getCurrentPosition(
        handleLocationSuccess,
        handleLocationError,
        {{
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 60000
        }}
      );
    }}

    async function geocodeAddress() {{
      const query = addressInput.value.trim();
      if (!query) {{
        infoBox.innerHTML = "Saisis une adresse avant de lancer la recherche.";
        return;
      }}

      infoBox.innerHTML = "Recherche de l'adresse en cours...";

      try {{
        const url = `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&countrycodes=fr&q=${{encodeURIComponent(query)}}`;
        const response = await fetch(url, {{
          headers: {{
            "Accept": "application/json"
          }}
        }});

        if (!response.ok) {{
          throw new Error("Erreur de geocodage");
        }}

        const results = await response.json();
        if (!Array.isArray(results) || !results.length) {{
          infoBox.innerHTML = "Aucune adresse n'a ete trouvee.";
          return;
        }}

        const match = results[0];
        const latitude = Number(match.lat);
        const longitude = Number(match.lon);
        const label = match.display_name || query;

        setRouteSource(label, latitude, longitude, 0, 'address', label);
        infoBox.innerHTML = "Adresse trouvee. Clique maintenant sur un lieu pour calculer l'itineraire metro.";
      }} catch (error) {{
        infoBox.innerHTML = "Le geocodage de l'adresse a echoue. Verifie l'adresse ou reessaie plus tard.";
      }}
    }}

    updatePlacePickers();
    refreshActivityUI();
    updateControls();
    shouldPreserveView = true;
    map.setView([48.8566, 2.3522], 12);
    updateOriginCard();
    renderView();

    let toiletLayerVisible = false;
    const toggleToiletsBtn = document.getElementById('toggleToilets');
    const toiletCountDiv = document.getElementById('toiletCount');
    toggleToiletsBtn.addEventListener('click', () => {{
      toiletLayerVisible = !toiletLayerVisible;
      if (toiletLayerVisible) {{
        renderToiletLayer();
        map.addLayer(toiletLayer);
        toggleToiletsBtn.textContent = 'Masquer les toilettes';
        toggleToiletsBtn.classList.add('active');
        toiletCountDiv.textContent = `${{toilets.length}} toilettes publiques chargees`;
      }} else {{
        map.removeLayer(toiletLayer);
        toggleToiletsBtn.textContent = 'Afficher les toilettes publiques';
        toggleToiletsBtn.classList.remove('active');
        toiletCountDiv.textContent = '';
      }}
    }});

    // Boutons catégories — toggle on/off
    document.querySelectorAll('.cat-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        const cat = btn.dataset.cat;
        if (mapActiveCategories.has(cat)) {{
          mapActiveCategories.delete(cat);
          btn.classList.remove('active');
        }} else {{
          mapActiveCategories.add(cat);
          btn.classList.add('active');
        }}
        shouldPreserveView = true;
        clearRouteVisuals();
        renderPlaces();
      }});
    }});
    locateMeButton.addEventListener('click', locateUser);
    useAddressButton.addEventListener('click', geocodeAddress);
    planDayButton.addEventListener('click', generateDayPlan);
    planDayButton.onclick = generateDayPlan;

    // Checkboxes des activites
    activityMuseum.addEventListener('change', () => toggleActivity('museum'));
    activityTouristSite.addEventListener('change', () => toggleActivity('tourist_site'));
    activityGarden.addEventListener('change', () => toggleActivity('park'));
    activityRestaurant.addEventListener('change', () => toggleActivity('restaurant'));

    // Boutons de reordonnancement
    document.querySelectorAll('.order-btn').forEach(btn => {{
      btn.addEventListener('click', (e) => {{
        e.stopPropagation();
        const type = btn.dataset.type;
        const dir = Number(btn.dataset.dir);
        moveActivity(type, dir);
      }});
    }});

    // Rend toute la zone d'en-tete cliquable pour cocher/decocher
    document.querySelectorAll('.activity-card-header').forEach(header => {{
      header.addEventListener('click', (e) => {{
        if (e.target.type === 'checkbox') return;
        if (e.target.classList.contains('order-btn')) return;
        const cb = header.querySelector('input[type="checkbox"]');
        if (cb) cb.click();
      }});
    }});
    openNowFilter.addEventListener('change', () => {{
      clearRouteVisuals();
      shouldPreserveView = true;
      renderView();
    }});
  </script>
</body>
</html>
"""


def main() -> None:
    required_files = [
        RESTAURANTS_FILE,
        MUSEUMS_FILE,
        TOURIST_SITES_FILE,
        TRANSPORT_STATIONS_FILE,
        TRANSPORT_EDGES_FILE,
    ]
    for path in required_files:
        if not path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {path}")

    if not PARKS_FILE.exists():
        print(f"Avertissement : {PARKS_FILE} introuvable — parcs absents de la carte.")
        print("Lance : python src/fetch_osm_parks.py && python src/prepare_osm_parks.py")
        park_rows: list = []
    else:
        park_rows = load_rows(PARKS_FILE)

    if not TOILETS_FILE.exists():
        print(f"Avertissement : {TOILETS_FILE} introuvable — toilettes absentes.")
        print("Lance : python src/fetch_osm_toilets.py && python src/prepare_osm_toilets.py")
        toilet_rows: list = []
    else:
        toilet_rows = load_rows(TOILETS_FILE)

    restaurant_rows = load_rows(RESTAURANTS_FILE)
    museum_rows = load_rows(MUSEUMS_FILE)
    tourist_site_rows = load_rows(TOURIST_SITES_FILE)
    station_rows = load_rows(TRANSPORT_STATIONS_FILE)
    transport_edge_rows = load_rows(TRANSPORT_EDGES_FILE)

    restaurants = [normalize_restaurant(row) for row in restaurant_rows if row.get("latitude") and row.get("longitude")]
    museums = [normalize_museum(row) for row in museum_rows if row.get("latitude") and row.get("longitude")]
    tourist_sites = [normalize_tourist_site(row) for row in tourist_site_rows if row.get("latitude") and row.get("longitude")]
    parks = [normalize_park(row) for row in park_rows if row.get("latitude") and row.get("longitude")]
    toilets = [normalize_toilet(row) for row in toilet_rows if row.get("latitude") and row.get("longitude")]
    stations = [normalize_station(row) for row in station_rows if row.get("latitude") and row.get("longitude")]
    stations_by_id = {station["station_id"]: station for station in stations}
    transport_edges = normalize_transport_edges(transport_edge_rows, stations_by_id)

    cuisines = sorted(
        {
            cuisine
            for restaurant in restaurants
            for cuisine in restaurant["cuisines"]
            if cuisine
        }
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        build_html(restaurants, museums, tourist_sites, parks, toilets, stations, transport_edges, cuisines),
        encoding="utf-8",
    )

    print(f"Carte interactive generee : {OUTPUT_FILE}")
    print(f"Nombre de restaurants charges : {len(restaurants)}")
    print(f"Nombre de musees charges : {len(museums)}")
    print(f"Nombre de sites touristiques charges : {len(tourist_sites)}")
    print(f"Nombre de parcs/jardins charges : {len(parks)}")
    print(f"Nombre de toilettes chargees : {len(toilets)}")
    print(f"Nombre de stations chargees : {len(stations)}")
    print(f"Nombre d'aretes transport chargees : {len(transport_edges)}")
    print(f"Nombre de cuisines disponibles : {len(cuisines)}")


if __name__ == "__main__":
    main()
