"""Télécharge les parcs et jardins de Paris depuis l'API Overpass et sauvegarde le JSON brut."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path


OUTPUT_FILE = Path("data/raw/parks_overpass.json")
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Bounding box Paris intra-muros + légère marge
OVERPASS_QUERY = """
[out:json][timeout:60];
(
  node["leisure"~"^(park|garden)$"]["name"](48.815,2.224,48.902,2.469);
  way["leisure"~"^(park|garden)$"]["name"](48.815,2.224,48.902,2.469);
  relation["leisure"~"^(park|garden)$"]["name"](48.815,2.224,48.902,2.469);
);
out center tags;
""".strip()


def fetch_overpass(query: str) -> dict:
    payload = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_URL,
        data=payload,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "ParisTourismGraph/1.0 (student project)",
        },
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    print("Requête Overpass en cours (parcs et jardins de Paris)...")
    result = fetch_overpass(OVERPASS_QUERY)
    OUTPUT_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    count = len(result.get("elements", []))
    print(f"Données brutes sauvegardées : {OUTPUT_FILE}")
    print(f"Nombre d'éléments récupérés : {count}")


if __name__ == "__main__":
    main()
