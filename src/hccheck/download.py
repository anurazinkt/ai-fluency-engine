"""Download High Court metadata from the public AWS Open Data bucket.

No AWS account or AWS tool is needed: the bucket is public and is read over plain HTTPS.
Data: Indian High Court Judgments, https://registry.opendata.aws/indian-high-court-judgments/
Licence: CC-BY-4.0.
"""
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BUCKET_URL = "https://indian-high-court-judgments.s3.amazonaws.com"
_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}


def list_keys(prefix: str) -> list[str]:
    """Return every file name in the bucket that starts with prefix."""
    keys, token = [], None
    while True:
        params = {"list-type": "2", "prefix": prefix}
        if token:
            params["continuation-token"] = token
        url = f"{BUCKET_URL}/?{urllib.parse.urlencode(params)}"
        with urllib.request.urlopen(url, timeout=60) as response:
            root = ET.fromstring(response.read())
        keys += [el.text for el in root.findall("s3:Contents/s3:Key", _NS)]
        if root.findtext("s3:IsTruncated", namespaces=_NS) != "true":
            return keys
        token = root.findtext("s3:NextContinuationToken", namespaces=_NS)


def download_metadata(court: str, years: list[int], dest: Path, log=print) -> list[Path]:
    """Download the metadata Parquet files for one court and some decision years.

    court is the dataset's court code with an underscore, e.g. "27_1" for Bombay.
    Files already downloaded are skipped.
    """
    saved = []
    for year in years:
        prefix = f"metadata/parquet/year={year}/court={court}/"
        keys = [k for k in list_keys(prefix) if k.endswith(".parquet")]
        if not keys:
            log(f"  {year}: no data")
        for key in keys:
            target = dest / key
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                url = f"{BUCKET_URL}/{urllib.parse.quote(key)}"
                tmp = target.with_suffix(".part")
                urllib.request.urlretrieve(url, tmp)
                tmp.replace(target)
            saved.append(target)
        if keys:
            log(f"  {year}: {len(keys)} files")
    return saved
