"""Download every Mont-Blanc avalanche bulletin (BRA) from Météo-France's open archive.

Archive: https://files.data.gouv.fr/meteofrance/data/BULLETIN/BRA/YYYY/MM/DD/xml/
(starts March 2016, winter months only). Licence Ouverte 2.0.

For each day folder: take the LAST Mont-Blanc file (= the amended version, if any).
Outputs:
- data/mont_blanc_bra.csv           one row per valid date (the answer key for Model A)
- data/bra_xml/mont_blanc_xml.tar.xz  all raw XML files, compressed (for later features)
- data/bra/mont_blanc/*.xml         raw files, unpacked (git-ignored)

Also prints Haute-Tarentaise danger levels for days where data/raw/<date>/FR.json
exists, to cross-check that EAWS region FR-06 = Haute-Tarentaise.

Runs in GitHub Actions (.github/workflows/bra_history.yml): the archive redirects file
downloads to a storage host that Claude's chat shell can't reach.
"""

import csv
import datetime
import io
import os
import re
import tarfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

BASE = "https://files.data.gouv.fr/meteofrance/data/BULLETIN/BRA"
MASSIF = "Mont-Blanc"
CHECK_MASSIF = "Haute-Tarentaise"
RAW_DIR = "data/bra/mont_blanc"
CSV_OUT = "data/mont_blanc_bra.csv"
TAR_OUT = "data/bra_xml/mont_blanc_xml.tar.xz"


def fetch(url, tries=4):
    """GET a URL -> bytes, or None on 404. Retries other errors."""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            print(f"  HTTP {e.code} {url} (attempt {attempt + 1})")
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  {e} {url} (attempt {attempt + 1})")
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"gave up on {url}")


def subfolders(url):
    """Names of the numbered subfolders in an archive listing, e.g. ['2016', '2017']."""
    html = fetch(url).decode("utf-8", errors="replace")
    return sorted(set(re.findall(r'href="[^"]*/(\d+)/"', html)))


def last_file(day_path, massif):
    """Filename of the last <massif>_*.xml in a day folder, or None."""
    html = fetch(f"{BASE}/{day_path}/xml/")
    if html is None:
        return None
    # Names are "Mont-Blanc_..." since late 2023 and "MONT-BLANC_..." before -> ignore case
    files = set(re.findall(rf">({re.escape(massif)}_\d+\.xml)<", html.decode("utf-8", "replace"), re.IGNORECASE))
    files = sorted(files, key=lambda f: f.split("_")[-1])   # sort by issue timestamp
    return files[-1] if files else None


def get_bulletin(day_path, massif, save_dir=None):
    """Download + parse the last bulletin of a day. Returns (filename, root) or None."""
    name = last_file(day_path, massif)
    if name is None:
        return None
    path = os.path.join(save_dir, name) if save_dir else None
    if path and os.path.exists(path):
        with open(path, "rb") as f:
            data = f.read()
    else:
        data = fetch(f"{BASE}/{day_path}/xml/{name}")
        if path:
            with open(path, "wb") as f:
                f.write(data)
    return name, ET.fromstring(data)


def slim(root):
    """Drop embedded images (long base64 text) so the raw archive stays small."""
    for el in root.iter():
        if el.text and len(el.text) > 2000 and " " not in el.text.strip()[:2000]:
            el.text = ""
    return ET.tostring(root, encoding="utf-8")


def head_element(root):
    """The element that carries DATEVALIDITE (the root in new files, maybe nested in old)."""
    if root.get("DATEVALIDITE") is not None:
        return root
    found = root.find(".//*[@DATEVALIDITE]")
    return found if found is not None else root


def to_row(name, root):
    """Flatten one bulletin into a dict. Keeps every attribute of the danger block."""
    risque = root.find(".//CARTOUCHERISQUE/RISQUE")
    head = head_element(root)
    row = {
        # DATEVALIDITE = day the bulletin is valid for; 2016 files only have DATEECHEANCE (same day)
        "valid_date": (head.get("DATEVALIDITE") or root.get("DATEECHEANCE") or "")[:10],
        "issued": head.get("DATEBULLETIN"),
        "amendment": head.get("AMENDEMENT"),
        "risk_low": risque.get("RISQUE1") if risque is not None else None,
        "risk_high": risque.get("RISQUE2") if risque is not None else None,
        "altitude": risque.get("ALTITUDE") if risque is not None else None,
        "risk_max": risque.get("RISQUEMAXI") if risque is not None else None,
        "risk_max_j2": risque.get("RISQUEMAXIJ2") if risque is not None else None,
        "file": name,
    }
    if risque is not None:   # any other attributes (evolution, aspects...) as extra columns
        for k, v in risque.attrib.items():
            key = f"risque_{k.lower()}"
            if k not in ("RISQUE1", "RISQUE2", "ALTITUDE", "RISQUEMAXI", "RISQUEMAXIJ2"):
                row[key] = v
    # Danger levels must be 1-5. "Reduced information" bulletins (early/late season 2016-2021)
    # have RISQUE1="-1" and RISQUEMAXI="/" -> leave empty (no label that day).
    for key in ("risk_low", "risk_high", "risk_max", "risk_max_j2"):
        if row[key] not in ("1", "2", "3", "4", "5"):
            row[key] = ""
    pente = root.find(".//CARTOUCHERISQUE/PENTE")
    if pente is not None:    # steep-slope aspects flagged as most dangerous
        for k, v in pente.attrib.items():
            row[f"aspect_{k.lower()}"] = v
    return row


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(TAR_OUT), exist_ok=True)

    days = []
    for year in subfolders(f"{BASE}/"):
        for month in subfolders(f"{BASE}/{year}/"):
            for day in subfolders(f"{BASE}/{year}/{month}/"):
                days.append(f"{year}/{month}/{day}")
    print(f"{len(days)} day folders, {days[0]} -> {days[-1]}")

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda d: get_bulletin(d, MASSIF, RAW_DIR), days))

    rows = [to_row(*r) for r in results if r is not None]
    print("rows without valid_date:", sum(1 for r in rows if not r["valid_date"]))
    # Same valid date from two folders -> keep the one issued last
    by_date = {}
    for row in rows:
        old = by_date.get(row["valid_date"])
        if old is None or (row["issued"] or "") > (old["issued"] or ""):
            by_date[row["valid_date"]] = row
    rows = [by_date[k] for k in sorted(by_date)]

    columns = []
    for row in rows:
        for k in row:
            if k not in columns:
                columns.append(k)
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} bulletins to {CSV_OUT} ({len(results) - results.count(None)} files)")

    with tarfile.open(TAR_OUT, "w:xz") as tar:
        for name in sorted(os.listdir(RAW_DIR)):
            with open(os.path.join(RAW_DIR, name), "rb") as f:
                data = slim(ET.fromstring(f.read()))
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    print(f"Saved {TAR_OUT} ({os.path.getsize(TAR_OUT) / 1e6:.1f} MB)")

    # Cross-check FR-06: Haute-Tarentaise for days we saved FR.json
    if os.path.isdir("data/raw"):
        print("CHECK Haute-Tarentaise (valid_date risk_low risk_high altitude risk_max):")
        for d in sorted(os.listdir("data/raw")):
            if not os.path.exists(f"data/raw/{d}/FR.json"):
                continue
            # The bulletin valid on day d is issued the day before
            prev = (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).strftime("%Y/%m/%d")
            r = get_bulletin(prev, CHECK_MASSIF)
            if r:
                x = to_row(*r)
                print(f"CHECK {x['valid_date']} {x['risk_low']} {x['risk_high']} {x['altitude']} {x['risk_max']}")


if __name__ == "__main__":
    main()
