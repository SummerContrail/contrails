"""Pack airport coordinates, airline countries, city populations, world outlines and country-code map into one JS data file."""
import csv, json, sys
import pycountry

scratch = sys.argv[1]
src_airports = f"{scratch}/data/airports.csv"
src_topo110 = f"{scratch}/dl/package/countries-110m.json"
src_topo50 = f"{scratch}/dl/package/countries-50m.json"
src_airlines = f"{scratch}/data/airlines.dat"
src_places = f"{scratch}/data/populated_places.geojson"

rows = []
with open(src_airports, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        iata = (r["iata_code"] or "").strip().upper()
        icao = (r["icao_code"] or r["gps_code"] or "").strip().upper()
        t = r["type"]
        sched = r["scheduled_service"] == "yes"
        if t in ("closed", "heliport", "balloonport", "seaplane_base"):
            continue
        if not (len(iata) == 3 or (len(icao) == 4 and (sched or t in ("large_airport", "medium_airport")))):
            continue
        if not (sched or t in ("large_airport", "medium_airport")):
            continue
        name = r["name"].replace("|", " ")
        city = (r["municipality"] or "").replace("|", " ")
        lat = round(float(r["latitude_deg"]), 4)
        lon = round(float(r["longitude_deg"]), 4)
        rank = {"large_airport": 3, "medium_airport": 2}.get(t, 1) + (1 if sched else 0)
        rows.append((iata, icao, lat, lon, r["iso_country"], name, city, rank))

# Prefer the higher-ranked airport when codes collide
rows.sort(key=lambda x: -x[7])
seen_i, seen_c, out = set(), set(), []
for iata, icao, lat, lon, cc, name, city, _ in rows:
    if (iata and iata in seen_i) or (icao and icao in seen_c):
        continue
    if iata: seen_i.add(iata)
    if icao: seen_c.add(icao)
    out.append(f"{iata}|{icao}|{lat}|{lon}|{cc}|{name}|{city}")

num = {c.alpha_2: c.numeric for c in pycountry.countries}

# Cities of 500,000 people or more (Natural Earth populated places), for the lights on the night side:
# "lon|lat|population in thousands", biggest first
places = json.load(open(src_places, encoding="utf-8"))["features"]
cities = sorted(
    ((p["properties"]["longitude"], p["properties"]["latitude"], p["properties"]["pop_max"] or 0) for p in places),
    key=lambda c: -c[2])
cities = [f"{lon:.2f}|{lat:.2f}|{round(pop / 1000)}" for lon, lat, pop in cities if pop >= 500_000]

# Airline -> country (ISO alpha-2), keyed by ICAO (3 letters) and IATA (2 letters) code.
# OpenFlights writes some country names pycountry does not know, or would match wrongly.
COUNTRY_FIX = {
    "Russia": "RU", "Turkey": "TR", "Burma": "MM", "Republic of Korea": "KR", "South Korea": "KR",
    "Congo (Kinshasa)": "CD", "Congo (Brazzaville)": "CG", "Hong Kong SAR of China": "HK",
    "Macao SAR of China": "MO", "Netherlands Antilles": "CW", "Ivory Coast": "CI", "Macedonia": "MK",
    "Canadian Territories": "CA", "Reunion": "RE", "ALASKA": "US", "Lao Peoples Democratic Republic": "LA",
    "Brunei": "BN", "Cape Verde": "CV", "Taiwan": "TW", "Vietnam": "VN", "Iran": "IR", "Syria": "SY",
}
def country_code(name):
    name = (name or "").strip()
    if name in COUNTRY_FIX:
        return COUNTRY_FIX[name]
    try:
        return pycountry.countries.lookup(name).alpha_2
    except LookupError:
        return None

airline_cc = {}
for active in ("N", "Y"):  # active airlines are written last, so they win when codes collide
    with open(src_airlines, newline="", encoding="utf-8") as f:
        for r in csv.reader(f):
            if len(r) < 8 or r[7] != active:
                continue
            cc = country_code(r[6])
            if not cc:
                continue
            iata, icao = r[3].strip().upper(), r[4].strip().upper()
            if len(icao) == 3 and icao.isalpha():
                airline_cc[icao] = cc
            if active == "Y" and len(iata) == 2 and iata.isalnum():
                airline_cc[iata] = cc
topo110 = json.load(open(src_topo110))
topo50 = json.load(open(src_topo50))

js = (
    "window.AIRPORTS_RAW=" + json.dumps("\n".join(out), ensure_ascii=False) + ";\n"
    "window.CC_NUM=" + json.dumps(num) + ";\n"
    "window.AIRLINE_CC=" + json.dumps(airline_cc, separators=(",", ":")) + ";\n"
    "window.CITIES_RAW=" + json.dumps("\n".join(cities)) + ";\n"
    "window.WORLD_TOPO_110=" + json.dumps(topo110, separators=(",", ":")) + ";\n"
    "window.WORLD_TOPO_50=" + json.dumps(topo50, separators=(",", ":")) + ";\n"
)
open(f"{scratch}/data.js", "w", encoding="utf-8").write(js)
print(len(out), "airports;", len(airline_cc), "airline codes;", len(cities), "cities;", round(len(js) / 1024), "KB")
