"""Temperature and extreme heat by region and year, from NOAA CPC daily station data.

Source: NOAA Climate Prediction Center (CPC) Global Daily Temperature,
0.5 degree grid, 1979 to present, distributed by NOAA PSL:
  https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html
CPC builds the grid from daily maximum and minimum temperature reported by
weather stations over the WMO Global Telecommunication System, which carries
the synoptic reports of national services, the Ghana Meteorological Agency
(GMet) among them. Values between stations are interpolated, so a cell far
from a reporting station is less reliable than one near it.

The files are read for a box around Ghana (4.25N to 11.75N, 3.75W to 1.75E)
through the PSL OPeNDAP server, one request per variable, year and side of
the Greenwich meridian (the grid's longitudes run 0 to 360).

Why not NASA POWER: an earlier version of this script used NASA POWER daily
temperature (MERRA-2). Its national daily maximum had a correlation of 0.26
with CRU TS station-based maximum temperature (1981 to 2024) and 0.04 between
its hot-day count and ERA5's, and it shows daytime heat falling after 2000
while CRU and ERA5 both show it rising. It was dropped for temperature.

Regional value = mean over the grid cells that overlap the region, each cell
weighted by the area of the region inside it (geoBoundaries ADM1, 16
regions). A cell with no value on a day is left out of that day's mean.

Annual measures for each region:
  tmean_c, tmax_mean_c, tmin_mean_c  annual averages of the daily values
                        (tmean is the average of daily max and min)
  tmax_highest_c        hottest daily maximum of the year
  hot_days_tmax_ge35    days with maximum temperature at or above 35 C
  hot_days_tmax_ge40    days with maximum temperature at or above 40 C
  warm_nights_tmin_ge25 days with minimum temperature at or above 25 C
  edd_above30           extreme degree days above 30 C
  gdd_10_30             growing degree days between 10 and 30 C
  tmax_anom_c           tmax_mean_c minus the region's 1991-2020 average
  days_missing          days with no value for the region
  tmin_quality          ok, caution (minimum reads low) or removed (see below)

Bad minimum temperature, 2022 to 2024. CPC daily minimum temperature for 2023
is wrong over much of Ghana: in the east and north some grid cells sit 10 to
17 C below normal for months (Oti reads a flat 15 C from June to November),
and the national average of the regions is 2.2 C below its 1991-2020 normal
while CRU TS, built from station records, puts 2023 0.4 C above it. The
pattern follows the Togo and Burkina Faso borders, which points to bad
station reports in the CPC input. Every 2023 measure that uses the daily
minimum (mean minimum, mean temperature, warm nights, extreme and growing
degree days) is therefore left missing; nothing is put in its place. In 2022
and 2024 CPC minimum reads about 0.6 to 0.7 C below CRU, against 0.4 C or
less before 2022; the values are kept and marked "caution". A minimum 0.7 C
too low lowers extreme degree days above 30 C by about 4 percent.
Daily maximum temperature is not affected: against CRU and ERA5 its 2023
value and its 1981-2024 trend agree (0.20 C per decade in CPC and CRU,
0.27 in ERA5).

Degree days follow Schlenker and Roberts (2009, PNAS 106(37), 15594-15598):
temperature within each day is assumed to follow a sine curve between the
daily minimum and maximum, and a degree day above 30 C is one degree above
30 C held for one full day. A day with a minimum of 24 C and a maximum of 34 C
gives about 1.1 extreme degree days. 30 C is their threshold for maize; it is
kept for every crop here so that regions are comparable. Changing THRESH_EDD
changes it.

Only complete calendar years are summarised (1981 to the last full year).

Raw: data/raw/cpc_temp/<var>_<year>_<part>.txt (OPeNDAP ASCII, gitignored).
Clean: data/clean/temperature_region_daily.csv.gz (region x day)
       data/clean/temperature_region_annual.csv   (region x year)
"""
import datetime as dt
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
from shapely.geometry import box, shape

from common import CLEAN, RAW, check_not_html, get, save

BASE = "https://psl.noaa.gov/thredds/dodsC/Datasets/cpc_global_temp/{var}.{year}.nc.ascii"
VARS = ["tmax", "tmin"]
# Grid: lat[i] = 89.75 - 0.5 i, lon[j] = 0.25 + 0.5 j (0 to 360).
LAT_IDX = (156, 171)                      # 11.75N to 4.25N
LON_PARTS = {"w": (712, 719), "e": (0, 3)}  # 3.75W to 0.25W, and 0.25E to 1.75E
DEG = 0.5
START = 1981
OUT = RAW / "cpc_temp"
BOUNDS = RAW / "boundaries" / "geoBoundaries-GHA-ADM1.geojson"
THRESH_EDD = 30.0
GDD_LOW = 10.0
NORMAL = (1991, 2020)
TMIN_REMOVED = {2023}          # see "Bad minimum temperature" above
TMIN_CAUTION = {2022, 2024}
TMIN_COLS = ["tmin_c", "tmean_c", "edd_above30", "gdd_10_30"]


def url_path(var, year, part):
    i0, i1 = LAT_IDX
    j0, j1 = LON_PARTS[part]
    ndays = (dt.date(year, 12, 31) - dt.date(year, 1, 1)).days + 1
    url = (BASE.format(var=var, year=year)
           + f"?{var}%5B0:1:{ndays - 1}%5D%5B{i0}:1:{i1}%5D%5B{j0}:1:{j1}%5D")
    return url, OUT / f"{var}_{year}_{part}.txt"


def patient_get(url, tries=8):
    """The PSL server answers 429 (too many requests) under load; wait and try again."""
    wait = 60
    for i in range(tries):
        try:
            return get(url, 2, 600)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(wait)
            wait = min(wait * 2, 900)


def download_all(jobs, workers=2):
    """Fetch missing files in parallel (the server takes 0.5 to 2 minutes per request);
    files are written and logged one at a time in this thread."""
    todo = [(j, *url_path(*j)) for j in jobs if not url_path(*j)[1].exists()]
    print(f"NOAA CPC: {len(jobs) - len(todo)} files cached, {len(todo)} to download")
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(patient_get, url): (j, url, path) for j, url, path in todo}
        for n, fut in enumerate(as_completed(futs), 1):
            (var, year, part), url, path = futs[fut]
            save(fut.result().content, path, url,
                 note=f"NOAA CPC global daily {var} {year}, Ghana box part {part}, gitignored")
            check_not_html(path)
            if n % 10 == 0:
                print(f"  {n}/{len(todo)} downloaded", flush=True)


def read(path, var, year, part):
    i0, _ = LAT_IDX
    j0, _ = LON_PARTS[part]
    rows = []
    start = dt.date(year, 1, 1)
    body = open(path).read().split(f"{var}.{var}", 1)[1]
    for m in re.finditer(r"^\[(\d+)\]\[(\d+)\],\s*(.+)$", body, re.M):
        t, i = int(m.group(1)), int(m.group(2))
        lat = 89.75 - DEG * (i0 + i)
        day = start + dt.timedelta(days=t)
        for j, v in enumerate(m.group(3).split(",")):
            lon = 0.25 + DEG * (j0 + j)
            lon = lon - 360 if lon > 180 else lon
            v = float(v)
            rows.append((lat, lon, day, v if -60 < v < 70 else np.nan))
    return pd.DataFrame(rows, columns=["lat", "lon", "date", var])


def region_weights(cells):
    """Area of each region inside each grid cell, as weights summing to 1 per region."""
    gj = json.load(open(BOUNDS))
    out = []
    for feat in gj["features"]:
        name = feat["properties"]["shapeName"]
        poly = shape(feat["geometry"])
        for lat, lon in cells:
            cell = box(lon - DEG / 2, lat - DEG / 2, lon + DEG / 2, lat + DEG / 2)
            a = poly.intersection(cell).area
            if a > 0:
                out.append(dict(region=name, lat=lat, lon=lon, w=a))
    w = pd.DataFrame(out)
    w["w"] = w.w / w.groupby("region").w.transform("sum")
    return w


def degree_days(tmin, tmax, base):
    """Degree days above `base` for one day, single-sine method (Baskerville and Emin 1969)."""
    tmin = np.asarray(tmin, float)
    tmax = np.asarray(tmax, float)
    out = np.zeros_like(tmax)
    mean = (tmax + tmin) / 2
    amp = (tmax - tmin) / 2
    all_above = tmin >= base
    out[all_above] = mean[all_above] - base
    part = (tmax > base) & ~all_above & (amp > 0)
    theta = np.arcsin(np.clip((base - mean[part]) / amp[part], -1, 1))
    out[part] = ((mean[part] - base) * (np.pi / 2 - theta) + amp[part] * np.cos(theta)) / np.pi
    out[np.isnan(tmin) | np.isnan(tmax)] = np.nan
    return out


def label(name):
    """geoBoundaries names end in ' Region'; drop it to match the other files."""
    return name.replace(" Region", "").strip()


def main():
    last_full = dt.date.today().year - 1
    jobs = [(v, y, p) for y in range(START, last_full + 1) for v in VARS for p in LON_PARTS]
    download_all(jobs)
    frames = {v: [] for v in VARS}
    for var, year, part in jobs:
        frames[var].append(read(url_path(var, year, part)[1], var, year, part))
    grid = None
    for var in VARS:
        f = pd.concat(frames[var], ignore_index=True)
        grid = f if grid is None else grid.merge(f, on=["lat", "lon", "date"], how="outer")
    print(f"NOAA CPC: {grid.date.min()} to {grid.date.max()}, {grid[['lat', 'lon']].drop_duplicates().shape[0]} cells")

    w = region_weights(list(grid[["lat", "lon"]].drop_duplicates().itertuples(index=False, name=None)))
    daily = grid.merge(w, on=["lat", "lon"])
    out = []
    for var in VARS:
        d = daily.dropna(subset=[var])
        s = d.assign(x=d[var] * d.w).groupby(["region", "date"]).agg(x=("x", "sum"), w=("w", "sum"))
        out.append((s.x / s.w).rename(f"{var}_c"))
    daily = pd.concat(out, axis=1).reset_index()
    daily["region"] = daily.region.map(label)
    daily["date"] = pd.to_datetime(daily.date)
    daily["tmean_c"] = (daily.tmax_c + daily.tmin_c) / 2
    daily["edd_above30"] = degree_days(daily.tmin_c, daily.tmax_c, THRESH_EDD)
    daily["gdd_10_30"] = degree_days(daily.tmin_c, daily.tmax_c, GDD_LOW) - daily.edd_above30
    bad = daily.date.dt.year.isin(TMIN_REMOVED)
    daily.loc[bad, TMIN_COLS] = np.nan
    num = [c for c in daily.columns if c not in ("region", "date")]
    daily.round({c: 3 for c in num}).to_csv(CLEAN / "temperature_region_daily.csv.gz", index=False)

    daily["year"] = daily.date.dt.year
    ann = daily.groupby(["region", "year"]).agg(
        days_with_data=("tmax_c", "count"),
        tmean_c=("tmean_c", "mean"),
        tmax_mean_c=("tmax_c", "mean"),
        tmin_mean_c=("tmin_c", "mean"),
        tmax_highest_c=("tmax_c", "max"),
        hot_days_tmax_ge35=("tmax_c", lambda s: int((s >= 35).sum())),
        hot_days_tmax_ge40=("tmax_c", lambda s: int((s >= 40).sum())),
        warm_nights_tmin_ge25=("tmin_c", lambda s: (s >= 25).sum() if s.notna().any() else np.nan),
        edd_above30=("edd_above30", lambda s: s.sum(min_count=1)),
        gdd_10_30=("gdd_10_30", lambda s: s.sum(min_count=1)),
    ).reset_index()
    ndays = ann.year.map(lambda y: (dt.date(y, 12, 31) - dt.date(y, 1, 1)).days + 1)
    ann["days_missing"] = ndays - ann.pop("days_with_data")
    norm = ann[ann.year.between(*NORMAL)].groupby("region").tmax_mean_c.mean()
    ann["tmax_anom_c"] = ann.tmax_mean_c - ann.region.map(norm)
    ann["tmin_quality"] = np.select([ann.year.isin(TMIN_REMOVED), ann.year.isin(TMIN_CAUTION)],
                                    ["removed", "caution"], "ok")
    ann = ann.round(3)
    ann.to_csv(CLEAN / "temperature_region_annual.csv", index=False)
    print(f"Temperature by region: {ann.region.nunique()} regions, {ann.year.min()} to {ann.year.max()}, "
          f"{len(ann)} region-years, region-years with missing days: {(ann.days_missing > 0).sum()}")


if __name__ == "__main__":
    main()
