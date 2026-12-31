"""Re-fetch the source hourly CSV if needed. Run this before training."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL="https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
if __name__=="__main__":
    root=Path(__file__).resolve().parent.parent
    with urlopen(URL,timeout=60) as r: data=r.read()
    with ZipFile(BytesIO(data)) as z: raw=z.read("hour.csv")
    target=root/"data"/"hour.csv"
    target.parent.mkdir(exist_ok=True)
    temporary=target.with_suffix(".tmp")
    temporary.write_bytes(raw)
    temporary.replace(target)
    print("Downloaded source data. Re-train and rerun tests.")
