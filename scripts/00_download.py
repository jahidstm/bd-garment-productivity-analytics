# Download UCI #597 (CC BY 4.0, DOI 10.24432/C51S6D) into data/raw, unchanged.
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/597/productivity+prediction+of+garment+employees.zip"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

with urllib.request.urlopen(URL, timeout=60) as response:
    archive = zipfile.ZipFile(io.BytesIO(response.read()))

for name in archive.namelist():
    # write by file name only, so nothing can land outside data/raw
    target = RAW / Path(name).name
    target.write_bytes(archive.read(name))
    print(target.name, target.stat().st_size, "bytes")
