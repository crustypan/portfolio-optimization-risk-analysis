"""Fetch immutable inputs and construct a checked US exchange-session return panel."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

import exchange_calendars as xc
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
CFG = json.loads((BASE / "config/study.json").read_text())
ASSETS = CFG["assets"]
SERIES = "https://etfiq.com/data/series/{}.json"
BOARD = "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip"
ISSUER = "https://www.blackrock.com/us/financial-professionals/literature/tax-information/2025-ishares-distribution-summary-stamped.pdf"
URLS = {**{f"{s}.json": SERIES.format(s.lower()) for s in ASSETS},
        "h15.zip": BOARD, "distributions.pdf": ISSUER, "etfiq-license.html": "https://etfiq.com/license/"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(raw):
    raw.mkdir(parents=True, exist_ok=True)
    manifest = raw / "manifest.json"
    if manifest.exists():
        verify(raw)
        return
    for name, url in URLS.items():
        path = raw / name
        req = urllib.request.Request(url, headers={"User-Agent": "Portfolio-Research/1.0 (noncommercial academic study)"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=90) as response:
                    content = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
        temporary = path.with_suffix(".partial")
        temporary.write_bytes(content)
        temporary.replace(path)
    record = {"retrieved_utc": datetime.now(timezone.utc).isoformat(),
              "files": {n: {"url": u, "sha256": digest(raw/n)} for n,u in URLS.items()}}
    temp_manifest = raw / "manifest.partial"
    temp_manifest.write_text(json.dumps(record, indent=2))
    temp_manifest.replace(manifest)
    verify(raw)


def verify(raw):
    m = json.loads((raw / "manifest.json").read_text())
    if set(m["files"]) != set(URLS):
        raise ValueError("Input inventory changed")
    for name, v in m["files"].items():
        if digest(raw/name) != v["sha256"]:
            raise ValueError(f"Snapshot mismatch for {name}")


def yields(raw):
    with zipfile.ZipFile(raw/"h15.zip") as archive, archive.open("H15_data.xml") as xml:
        for _, tag in ElementTree.iterparse(xml, events=["end"]):
            if not tag.tag.endswith("}Series"):
                continue
            if tag.get("SERIES_NAME") == "RIFLGFCM03_N.B":
                if tag.get("MATURITY") != "M3" or tag.get("INSTRUMENT") != "TCMNOM":
                    raise ValueError("Unexpected Treasury series")
                series = pd.Series({pd.Timestamp(e.get("TIME_PERIOD")): float(e.get("OBS_VALUE"))
                                    for e in tag if e.get("OBS_STATUS") == "A"}).sort_index()
                break
            tag.clear()
        else:
            raise ValueError("Treasury series missing")
    for date, expected in {"2015-01-02": .02, "2020-03-23": .02, "2025-12-31": 3.67}.items():
        if series.loc[date] != expected:
            raise ValueError(f"Check vintage against DGS3MO for {date}")
    return series


def load(raw):
    verify(raw)
    calendar = xc.get_calendar("XNYS", start=CFG["anchor"], end=CFG["sample"][1])
    dates = pd.DatetimeIndex(calendar.sessions).tz_localize(None)
    levels, coverage, citations = {}, [], []
    for symbol in ASSETS:
        doc = json.loads((raw/f"{symbol}.json").read_text())
        if doc["ticker"] != symbol or "tri" not in doc["cite"]["etfiq_fields"]:
            raise ValueError(f"Invalid source or reuse fields: {symbol}")
        data = pd.DataFrame({"tri": doc["tri"], "close": doc["close"]}, index=pd.to_datetime(doc["dates"]))
        data = data.loc[CFG["anchor"]:CFG["sample"][1]]
        missing, extra = dates.difference(data.index), data.index.difference(dates)
        if len(missing) or len(extra) or not data.index.equals(dates) or not np.isfinite(data).all().all() or (data<=0).any().any():
            raise ValueError(f"{symbol}: calendar/price problem. Missing {missing.tolist()}, extra {extra.tolist()}")
        levels[symbol] = data.tri
        coverage.append({"asset":symbol, "first_close":dates[0].date(), "last_close":dates[-1].date(),
                         "expected_closes":len(dates), "present_closes":len(data), "missing":len(missing),
                         "duplicate_dates":int(data.index.duplicated().sum()), "max_abs_daily_return":data.tri.pct_change().abs().max()})
        citations.append({"asset":symbol,"as_of":doc["asOf"],"source":SERIES.format(symbol.lower())})
        if symbol == "AGG":
            pair = data.loc[:"2025-12-01"].tail(2)
            issuer_text = subprocess.check_output(["pdftotext","-layout",str(raw/"distributions.pdf"),"-"],text=True)
            row = re.search(r"^AGG\s+iShares Core U.S. Aggregate Bond ETF\s+12/01/2025\s+12/01/2025\s+12/04/2025\s+([\d.]+)",issuer_text,re.M)
            if not row:
                raise ValueError("Issuer distribution row missing")
            dist = float(row[1])
            naked = pair.close.iloc[1] / pair.close.iloc[0] - 1
            reconstructed = (pair.close.iloc[1]+dist) / pair.close.iloc[0]-1
            observed = pair.tri.iloc[1]/pair.tri.iloc[0]-1
            difference_bp = 10000*(observed-reconstructed)
            if abs(difference_bp) > .10:
                raise ValueError(f"AGG distribution reconciliation failed: {difference_bp} bp")
            audit = dict(asset=symbol, ex_date="2025-12-01", paid="2025-12-04", distribution_usd=dist,
                         price_return=naked, reconstructed=reconstructed, tri_return=observed, difference_bp=difference_bp)
    level = pd.DataFrame(levels)
    returns = level.pct_change(fill_method=None).iloc[1:]
    rates = yields(raw)
    start = dates[:-1]
    q = rates.index.searchsorted(start, side="left")-1
    quote_dates = rates.index[q]
    gap = (dates[1:]-start).days
    lag = (start-quote_dates).days
    if (q<0).any() or min(lag)<1 or max(lag)>10:
        raise ValueError("Stale or unavailable cash rate")
    rf = pd.DataFrame({"interval_start":start, "quote_date":quote_dates, "quote_age_days":lag,
                       "interval_days":gap, "annual_pct":rates.iloc[q].to_numpy(),
                       "rf":rates.iloc[q].to_numpy()*gap/36500}, index=returns.index)
    return level, returns, rf, pd.DataFrame(coverage), audit, pd.DataFrame(citations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw",type=Path)
    args=parser.parse_args()
    fetch(args.raw)
    _,r,rf,coverage,audit,_=load(args.raw)
    print(coverage.to_string(index=False))
    print(audit, "return intervals:",len(r),"max cash quote age:",rf.quote_age_days.max())

