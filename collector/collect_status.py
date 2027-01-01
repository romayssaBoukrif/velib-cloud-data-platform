"""Télécharge et archive un seul relevé des stations Vélib’."""

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_DIR = ROOT / "data" / "raw" / "station_status"


def get_base_url() -> str:
    """Lire uniquement GBFS_BASE_URL, en priorité dans l'environnement."""
    url = os.getenv("GBFS_BASE_URL", "").strip()
    if url:
        return url.rstrip("/")

    for path in (ROOT / ".env", ROOT / ".env.example"):
        if path.is_file():
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                key, _, value = line.partition("=")
                if key.strip() == "GBFS_BASE_URL":
                    url = value.strip().strip("'\"")
                    if url:
                        return url.rstrip("/")
    raise ValueError("GBFS_BASE_URL est absente de la configuration.")


def count_stations(content: bytes) -> int:
    try:
        payload = json.loads(content)
    except (ValueError, RecursionError) as error:
        raise ValueError("Réponse JSON invalide.") from error

    try:
        stations = payload["data"]["stations"]
    except (KeyError, TypeError) as error:
        raise ValueError("Le chemin data.stations est absent.") from error
    if not isinstance(stations, list):
        raise ValueError("data.stations doit être une liste.")
    return len(stations)


def save_archive(content: bytes, collected_at: datetime) -> Path:
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    filename = collected_at.strftime("station_status_%Y%m%dT%H%M%S%fZ.json")
    destination = ARCHIVE_DIR / filename

    with NamedTemporaryFile(dir=ARCHIVE_DIR, delete_on_close=False) as temporary:
        temporary.write(content)
        temporary.close()
        # Le lien publie le fichier complet et échoue si le nom existe déjà.
        destination.hardlink_to(temporary.name)
    return destination


def main() -> int:
    try:
        url = f"{get_base_url()}/station_status.json"
        response = requests.get(url, timeout=20, allow_redirects=False)
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError(f"Réponse HTTP {response.status_code}, statut 200 attendu.")

        collected_at = datetime.now(UTC)
        content = response.content
        station_count = count_stations(content)
        path = save_archive(content, collected_at)
    except FileExistsError as error:
        print(f"Archive déjà existante : {error.filename2}", file=sys.stderr)
        return 1
    except (requests.RequestException, ValueError, OSError) as error:
        print(f"Échec de la collecte de station_status.json : {error}", file=sys.stderr)
        return 1

    print(f"Archive : {path}")
    print(f"Collecte UTC : {collected_at.isoformat(timespec='microseconds')}")
    print(f"Nombre de stations : {station_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
