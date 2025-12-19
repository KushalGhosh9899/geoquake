import requests
from datetime import datetime
from .models import Earthquake

DATA_URLS = [
    "https://data.bmkg.go.id/DataMKG/TEWS/gempadirasakan.json",
    "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json",
]


def fetch_and_store_earthquakes_data():
    """
    Fetches earthquake data from BMKG endpoints and stores new records in the database.

    This function performs the following steps:
    1. Iterates over predefined BMKG earthquake data URLs.
    2. Parses valid JSON data and extracts relevant earthquake information:
       - DateTime of occurrence
       - Latitude and Longitude
       - Magnitude
       - Depth in km
       - Region description
       - Optional notes (Dirasakan or Potensi)
    3. Stores earthquake records in the database. Duplicate entries (same datetime, coordinates, and magnitude) are ignored.
    4. Counts and returns the number of newly saved records.

    Returns:
        int: The number of earthquake records successfully saved to the database.

    Notes:
        - Designed to be idempotent; repeated calls will not duplicate existing records.
    """
    saved=0
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "application/json",
        "Referer": "https://data.bmkg.go.id/",
        "Connection": "keep-alive"
    }

    for url in DATA_URLS:
        response = requests.get(url, headers=HEADERS, timeout=10)

        if response.status_code != 200:
            print("Skipping: non-200", flush=True)
            continue

        if not response.text or not response.text.strip():
            print("Skipping: empty body", flush=True)
            continue

        try:
            data = response.json()
        except ValueError as e:
            print("Skipping: invalid JSON", e, flush=True)
            continue
        
        for item in data["Infogempa"]["gempa"]:
            # datetime
            occurred_at = datetime.fromisoformat(item["DateTime"])

            # latitude & longitude
            lat_str, lon_str = item["Coordinates"].split(",")
            latitude = float(lat_str)
            longitude = float(lon_str)

            # magnitude
            magnitude = float(item["Magnitude"])

            # depth (remove ' km')
            depth = float(item["Kedalaman"].replace(" km", ""))

            # region
            region = item["Wilayah"]

            # notes (can be missing and two different keys in both endpoints)
            notes = item.get("Dirasakan") or item.get("Potensi")

            try:
                Earthquake.objects.create(
                    datetime=occurred_at,
                    latitude=latitude,
                    longitude=longitude,
                    magnitude=magnitude,
                    depth=depth,
                    region=region,
                    notes=notes,
                )
                saved += 1
            except Exception:
                # duplicate, ignore it
                pass

    return saved
