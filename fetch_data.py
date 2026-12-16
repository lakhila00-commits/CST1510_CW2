"""Download the official DfT final 2025 collision CSV with safe request handling."""
from pathlib import Path
import requests

COLLISIONS_2025_URL = "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2025.csv"
RAW_PATH = Path("DATA") / "collisions_2025_raw.csv"


def download_collision_data(url=COLLISIONS_2025_URL, destination=RAW_PATH, timeout=60):
    """Download once to a temporary file, then rename after a successful response."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    try:
        with requests.get(url, stream=True, timeout=timeout) as response:
            response.raise_for_status()
            with temporary.open("wb") as output:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        output.write(chunk)
        if temporary.stat().st_size == 0:
            raise ValueError("Download was empty.")
        temporary.replace(destination)
        return destination
    except (requests.RequestException, OSError, ValueError) as error:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"Could not download DfT collision data: {error}") from error


if __name__ == "__main__":
    print(f"Downloaded: {download_collision_data()}")
