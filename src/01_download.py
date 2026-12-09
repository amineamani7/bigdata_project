"""
Étape 1 — Téléchargement des données brutes (Open-Meteo Historical Weather API).

- 10 grandes villes françaises, données journalières 2000-01-01 -> 2025-12-31
- Un fichier JSON par ville, enregistré TEL QUEL (aucune modification du brut)
- Écrit un MANIFEST.csv (URL, taille, sha256, date de téléchargement)
- Vérifie que la taille totale du brut est comprise entre 1 Mo et 5 Mo

Usage :  python src/01_download.py            (bibliothèque standard uniquement)
"""
import csv
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

OUT_DIR = os.path.join("data", "raw", "open_meteo")
MANIFEST = os.path.join("data", "raw", "MANIFEST.csv")

API = "https://archive-api.open-meteo.com/v1/archive"
START, END = "2000-01-01", "2025-12-31"
DAILY_VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_max",
]

# 10 communes les plus peuplées de France (coordonnées du centre-ville)
CITIES = {
    "paris": (48.8566, 2.3522),
    "marseille": (43.2965, 5.3698),
    "lyon": (45.7640, 4.8357),
    "toulouse": (43.6047, 1.4442),
    "nice": (43.7102, 7.2620),
    "nantes": (47.2184, -1.5536),
    "montpellier": (43.6108, 3.8767),
    "strasbourg": (48.5734, 7.7521),
    "bordeaux": (44.8378, -0.5792),
    "lille": (50.6292, 3.0573),
}

MIN_BYTES, MAX_BYTES = 1_000_000, 5_000_000


def fetch(url: str, retries: int = 4) -> bytes:
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            wait = 10 * attempt
            print(f"  ! tentative {attempt}/{retries} échouée ({e}); nouvel essai dans {wait}s")
            time.sleep(wait)
    sys.exit(f"Échec du téléchargement : {url}")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    rows, total = [], 0
    for city, (lat, lon) in CITIES.items():
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": START,
            "end_date": END,
            "daily": ",".join(DAILY_VARS),
            "timezone": "Europe/Paris",
        }
        url = f"{API}?{urllib.parse.urlencode(params)}"
        print(f"[{datetime.now():%H:%M:%S}] {city:12s} <- {url}")
        body = fetch(url)
        json.loads(body)  # contrôle : réponse JSON valide (on n'écrit que le brut)
        path = os.path.join(OUT_DIR, f"{city}.json")
        with open(path, "wb") as f:
            f.write(body)
        total += len(body)
        rows.append({
            "city": city,
            "file": path,
            "url": url,
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
        time.sleep(2)  # politesse envers l'API gratuite

    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"\nTaille totale du brut : {total:,} octets ({total / 1e6:.2f} Mo)")
    if not MIN_BYTES <= total <= MAX_BYTES:
        sys.exit("ERREUR : la taille totale doit être comprise entre 1 et 5 Mo "
                 "(ajuster la liste CITIES ou DAILY_VARS).")
    print("OK : taille conforme (1-5 Mo). Manifest :", MANIFEST)


if __name__ == "__main__":
    main()
