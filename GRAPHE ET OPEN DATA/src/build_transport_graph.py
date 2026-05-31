from __future__ import annotations

import csv
import io
import math
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


GTFS_ZIP = Path("data/raw/idfm_gtfs.zip")
OUTPUT_DIR = Path("data/processed/transport")

PLACES_SOURCES = [
    Path("data/processed/museums_clean.csv"),
    Path("data/processed/tourist_sites_clean.csv"),
    Path("data/processed/restaurants_clean.csv"),
]

METRO_BOUNDS = {
    "lat_min": 48.72,
    "lat_max": 48.95,
    "lon_min": 2.15,
    "lon_max": 2.55,
}


@dataclass(frozen=True)
class Station:
    station_id: str
    name: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class Place:
    place_id: str
    name: str
    category: str
    latitude: float
    longitude: float


def parse_time_to_seconds(value: str) -> int | None:
    if not value:
        return None

    parts = value.split(":")
    if len(parts) != 3:
        return None

    hours, minutes, seconds = (int(part) for part in parts)
    return hours * 3600 + minutes * 60 + seconds


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(delta_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c


def is_in_metro_area(latitude: float, longitude: float) -> bool:
    return (
        METRO_BOUNDS["lat_min"] <= latitude <= METRO_BOUNDS["lat_max"]
        and METRO_BOUNDS["lon_min"] <= longitude <= METRO_BOUNDS["lon_max"]
    )


def read_csv_from_zip(zip_file: zipfile.ZipFile, member_name: str) -> List[Dict[str, str]]:
    with zip_file.open(member_name) as raw_file:
        text_stream = io.TextIOWrapper(raw_file, encoding="utf-8-sig", newline="")
        return list(csv.DictReader(text_stream))


def infer_member_name(zip_file: zipfile.ZipFile, suffix: str) -> str:
    candidates = [name for name in zip_file.namelist() if name.lower().endswith(suffix.lower())]
    if not candidates:
        raise FileNotFoundError(f"Fichier {suffix} introuvable dans l'archive GTFS.")
    return candidates[0]


def load_gtfs_tables(zip_path: Path) -> Dict[str, List[Dict[str, str]]]:
    if not zip_path.exists():
        raise FileNotFoundError(
            f"Archive GTFS introuvable : {zip_path}\n"
            "Telecharge le GTFS IDFM et place-le sous ce nom dans data/raw/."
        )

    with zipfile.ZipFile(zip_path) as zip_file:
        return {
            "stops": read_csv_from_zip(zip_file, infer_member_name(zip_file, "stops.txt")),
            "routes": read_csv_from_zip(zip_file, infer_member_name(zip_file, "routes.txt")),
            "trips": read_csv_from_zip(zip_file, infer_member_name(zip_file, "trips.txt")),
            "stop_times": read_csv_from_zip(zip_file, infer_member_name(zip_file, "stop_times.txt")),
            "transfers": read_csv_from_zip(zip_file, infer_member_name(zip_file, "transfers.txt"))
            if any(name.lower().endswith("transfers.txt") for name in zip_file.namelist())
            else [],
        }


def select_metro_routes(routes: Iterable[Dict[str, str]]) -> Dict[str, Dict[str, str]]:
    metro_routes = {}
    for route in routes:
        route_type = (route.get("route_type") or "").strip()
        route_short_name = (route.get("route_short_name") or "").strip()
        if route_type == "1" or route_short_name.startswith("M"):
            metro_routes[route["route_id"]] = route
    return metro_routes


def build_station_index(stops: Iterable[Dict[str, str]]) -> Tuple[Dict[str, Station], Dict[str, str]]:
    stations: Dict[str, Station] = {}
    stop_to_station: Dict[str, str] = {}

    stop_rows = list(stops)
    row_by_id = {row["stop_id"]: row for row in stop_rows}

    for row in stop_rows:
        stop_id = row["stop_id"]
        parent_station = (row.get("parent_station") or "").strip()
        location_type = (row.get("location_type") or "").strip()

        if parent_station:
            stop_to_station[stop_id] = parent_station
            continue

        station_id = stop_id
        stop_to_station[stop_id] = station_id

        if station_id not in stations:
            stations[station_id] = Station(
                station_id=station_id,
                name=row.get("stop_name", station_id),
                latitude=float(row["stop_lat"]),
                longitude=float(row["stop_lon"]),
            )

        if location_type == "1":
            continue

    for row in stop_rows:
        stop_id = row["stop_id"]
        parent_station = (row.get("parent_station") or "").strip()
        if not parent_station:
            continue

        parent_row = row_by_id.get(parent_station)
        if parent_row and parent_station not in stations:
            stations[parent_station] = Station(
                station_id=parent_station,
                name=parent_row.get("stop_name", parent_station),
                latitude=float(parent_row["stop_lat"]),
                longitude=float(parent_row["stop_lon"]),
            )
        elif parent_station not in stations:
            stations[parent_station] = Station(
                station_id=parent_station,
                name=row.get("stop_name", parent_station),
                latitude=float(row["stop_lat"]),
                longitude=float(row["stop_lon"]),
            )

    return stations, stop_to_station


def used_stations_for_metro_trips(
    trips: Iterable[Dict[str, str]],
    stop_times: Iterable[Dict[str, str]],
    metro_routes: Dict[str, Dict[str, str]],
    stop_to_station: Dict[str, str],
) -> set[str]:
    valid_trip_ids = {
        trip["trip_id"]
        for trip in trips
        if trip.get("route_id") in metro_routes
    }

    stations = set()
    for stop_time in stop_times:
        trip_id = stop_time.get("trip_id")
        if trip_id not in valid_trip_ids:
            continue

        station_id = stop_to_station.get(stop_time.get("stop_id", ""))
        if station_id:
            stations.add(station_id)

    return stations


def build_edges(
    trips: Iterable[Dict[str, str]],
    stop_times: Iterable[Dict[str, str]],
    metro_routes: Dict[str, Dict[str, str]],
    stop_to_station: Dict[str, str],
) -> List[Dict[str, object]]:
    valid_trip_ids = {
        trip["trip_id"]: trip["route_id"]
        for trip in trips
        if trip.get("route_id") in metro_routes
    }

    stop_times_by_trip: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for stop_time in stop_times:
        trip_id = stop_time.get("trip_id")
        if trip_id in valid_trip_ids:
            stop_times_by_trip[trip_id].append(stop_time)

    edge_map: Dict[Tuple[str, str, str], Dict[str, object]] = {}

    for trip_id, items in stop_times_by_trip.items():
        ordered_items = sorted(items, key=lambda item: int(item.get("stop_sequence") or 0))
        route_id = valid_trip_ids[trip_id]
        route_name = (
            metro_routes[route_id].get("route_short_name")
            or metro_routes[route_id].get("route_long_name")
            or route_id
        )
        route_color = metro_routes[route_id].get("route_color") or "666666"

        for first, second in zip(ordered_items, ordered_items[1:]):
            station_a = stop_to_station.get(first.get("stop_id", ""))
            station_b = stop_to_station.get(second.get("stop_id", ""))
            if not station_a or not station_b or station_a == station_b:
                continue

            departure = parse_time_to_seconds(first.get("departure_time", ""))
            arrival = parse_time_to_seconds(second.get("arrival_time", ""))
            travel_minutes = None

            if departure is not None and arrival is not None and arrival >= departure:
                travel_minutes = max(1, round((arrival - departure) / 60))
            else:
                travel_minutes = 2

            key = (station_a, station_b, route_name)
            existing = edge_map.get(key)
            if existing is None or travel_minutes < existing["travel_minutes"]:
                edge_map[key] = {
                    "from_station_id": station_a,
                    "to_station_id": station_b,
                    "route_name": route_name,
                    "route_color": route_color,
                    "travel_minutes": travel_minutes,
                }

    return list(edge_map.values())


def add_transfer_edges(
    transfers: Iterable[Dict[str, str]],
    stop_to_station: Dict[str, str],
    edges: List[Dict[str, object]],
) -> None:
    existing_keys = {
        (edge["from_station_id"], edge["to_station_id"], edge["route_name"])
        for edge in edges
    }

    for transfer in transfers:
        from_stop = transfer.get("from_stop_id", "")
        to_stop = transfer.get("to_stop_id", "")
        from_station = stop_to_station.get(from_stop)
        to_station = stop_to_station.get(to_stop)

        if not from_station or not to_station or from_station == to_station:
            continue

        min_transfer_time = transfer.get("min_transfer_time", "").strip()
        travel_minutes = max(1, round(int(min_transfer_time) / 60)) if min_transfer_time.isdigit() else 4
        key = (from_station, to_station, "transfer")

        if key not in existing_keys:
            edges.append(
                {
                    "from_station_id": from_station,
                    "to_station_id": to_station,
                    "route_name": "transfer",
                    "travel_minutes": travel_minutes,
                }
            )
            existing_keys.add(key)


def load_places(paths: Iterable[Path]) -> List[Place]:
    places: List[Place] = []
    seen_ids = set()

    for path in paths:
        if not path.exists():
            continue

        for row in load_rows_from_path(path):
            place_id = row.get("id", "")
            if not place_id or place_id in seen_ids:
                continue

            seen_ids.add(place_id)
            places.append(
                Place(
                    place_id=place_id,
                    name=row.get("name", ""),
                    category=row.get("category", ""),
                    latitude=float(row["latitude"]),
                    longitude=float(row["longitude"]),
                )
            )

    return places


def load_rows_from_path(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def link_places_to_stations(places: Iterable[Place], stations: Dict[str, Station]) -> List[Dict[str, object]]:
    links: List[Dict[str, object]] = []

    station_values = list(stations.values())
    for place in places:
        best_station = min(
            station_values,
            key=lambda station: haversine_km(
                place.latitude,
                place.longitude,
                station.latitude,
                station.longitude,
            ),
        )
        walking_distance_km = haversine_km(
            place.latitude,
            place.longitude,
            best_station.latitude,
            best_station.longitude,
        )
        walking_minutes = max(1, round((walking_distance_km / 4.5) * 60))

        links.append(
            {
                "place_id": place.place_id,
                "place_name": place.name,
                "place_category": place.category,
                "station_id": best_station.station_id,
                "station_name": best_station.name,
                "walking_distance_km": round(walking_distance_km, 3),
                "walking_minutes": walking_minutes,
            }
        )

    return links


def write_csv(path: Path, rows: List[Dict[str, object]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build_station_line_metadata(
    stations: Dict[str, Station],
    edges: List[Dict[str, object]],
) -> List[Dict[str, object]]:
    line_map: Dict[str, Dict[str, str]] = defaultdict(dict)

    for edge in edges:
        route_name = str(edge["route_name"])
        route_color = str(edge.get("route_color") or "666666")
        line_map[str(edge["from_station_id"])][route_name] = route_color
        line_map[str(edge["to_station_id"])][route_name] = route_color

    station_rows = []
    for station in stations.values():
        lines = sorted(line_map.get(station.station_id, {}).items(), key=lambda item: item[0])
        station_rows.append(
            {
                "station_id": station.station_id,
                "station_name": station.name,
                "latitude": station.latitude,
                "longitude": station.longitude,
                "line_names": ";".join(name for name, _ in lines),
                "line_colors": ";".join(color for _, color in lines),
            }
        )

    return station_rows


def main() -> None:
    tables = load_gtfs_tables(GTFS_ZIP)
    metro_routes = select_metro_routes(tables["routes"])
    stations, stop_to_station = build_station_index(tables["stops"])
    metro_station_ids = used_stations_for_metro_trips(
        trips=tables["trips"],
        stop_times=tables["stop_times"],
        metro_routes=metro_routes,
        stop_to_station=stop_to_station,
    )
    stations = {
        station_id: station
        for station_id, station in stations.items()
        if station_id in metro_station_ids and is_in_metro_area(station.latitude, station.longitude)
    }
    edges = build_edges(
        trips=tables["trips"],
        stop_times=tables["stop_times"],
        metro_routes=metro_routes,
        stop_to_station=stop_to_station,
    )
    edges = [
        edge
        for edge in edges
        if edge["from_station_id"] in stations and edge["to_station_id"] in stations
    ]
    add_transfer_edges(tables["transfers"], stop_to_station, edges)
    edges = [
        edge
        for edge in edges
        if edge["from_station_id"] in stations and edge["to_station_id"] in stations
    ]

    places = load_places(PLACES_SOURCES)
    place_links = link_places_to_stations(places, stations)

    stations_rows = build_station_line_metadata(stations, edges)

    stations_rows.sort(key=lambda row: row["station_name"])
    edges.sort(key=lambda row: (row["route_name"], row["from_station_id"], row["to_station_id"]))
    place_links.sort(key=lambda row: (row["place_category"], row["place_name"]))

    write_csv(
        OUTPUT_DIR / "stations.csv",
        stations_rows,
        ["station_id", "station_name", "latitude", "longitude", "line_names", "line_colors"],
    )
    write_csv(
        OUTPUT_DIR / "edges.csv",
        edges,
        ["from_station_id", "to_station_id", "route_name", "route_color", "travel_minutes"],
    )
    write_csv(
        OUTPUT_DIR / "place_station_links.csv",
        place_links,
        [
            "place_id",
            "place_name",
            "place_category",
            "station_id",
            "station_name",
            "walking_distance_km",
            "walking_minutes",
        ],
    )

    print("=== Graphe de transport genere ===")
    print(f"Routes metro retenues : {len(metro_routes)}")
    print(f"Stations retenues : {len(stations_rows)}")
    print(f"Aretes generees : {len(edges)}")
    print(f"Lieux relies a une station : {len(place_links)}")
    print(f"Sorties : {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
