#!/usr/bin/env python3
"""Refresh the per-day weather pills in an itinerary page from the National Weather Service.

Each pill is a <span class="wx" data-date="YYYY-MM-DD" data-lat=".." data-lon=".."> element.
For every pill whose date is inside the NWS 7-day forecast window, the text is replaced with
the daytime high / overnight low and the short forecast. Pills outside the window are left alone.

Usage: python3 scripts/update_forecast.py mighty5.html
Prints one line per updated day; exits 0 even when nothing changed.
"""
import html
import json
import re
import sys
import urllib.request
from datetime import date

UA = "or4nga-itineraries forecast updater (github.com/or4nga/itineraries)"
SPAN = re.compile(
    r'<span class="wx" data-date="(?P<date>[\d-]+)" data-lat="(?P<lat>[-\d.]+)" data-lon="(?P<lon>[-\d.]+)">'
    r'(?P<body>.*?)<em>\((?P<loc>[^)]*)\)</em></span>',
    re.S,
)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/geo+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


_cache = {}


def periods(lat, lon):
    key = (lat, lon)
    if key not in _cache:
        url = get(f"https://api.weather.gov/points/{lat},{lon}")["properties"]["forecast"]
        _cache[key] = get(url)["properties"]["periods"]
    return _cache[key]


def forecast_for(day, lat, lon):
    day_p = night_p = None
    for p in periods(lat, lon):
        if p["startTime"][:10] != day:
            continue
        if p["isDaytime"] and day_p is None:
            day_p = p
        elif not p["isDaytime"] and night_p is None:
            night_p = p
    if not (day_p and night_p):
        return None
    text = day_p["shortForecast"]
    if night_p["shortForecast"] != day_p["shortForecast"]:
        text += f"; night {night_p['shortForecast'].lower()}"
    return day_p["temperature"], night_p["temperature"], text


def main(path):
    src = open(path, encoding="utf-8").read()
    stamp = date.today().strftime("%b %-d")
    changes = []

    def repl(m):
        try:
            fc = forecast_for(m["date"], m["lat"], m["lon"])
        except Exception as e:  # keep the page as-is if NWS is unreachable for this spot
            print(f"{m['date']}: NWS lookup failed ({e})", file=sys.stderr)
            return m.group(0)
        if not fc:
            return m.group(0)
        hi, lo, text = fc
        body = (f"🌡️ <strong>{hi}° / {lo}°</strong> · {html.escape(text)} "
                f"<small>(NWS, updated {stamp})</small> ")
        new = m.group(0).replace(m["body"], body, 1)
        if new != m.group(0):
            changes.append(f"{m['date']}: {hi}° / {lo}° · {text}")
        return new

    out = SPAN.sub(repl, src)
    if out != src:
        open(path, "w", encoding="utf-8").write(out)
    print("\n".join(changes) if changes else "No forecast changes.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "mighty5.html")
