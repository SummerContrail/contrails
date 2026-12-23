"""Pack airport coordinates, world outlines and country-code map into one JS data file."""
import csv, json, sys
import pycountry

scratch = sys.argv[1]
src_airports = f"{scratch}/data/airports.csv"
src_topo110 = f"{scratch}/dl/package/countries-110m.json"
src_topo50 = f"{scratch}/dl/package/countries-50m.json"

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
topo110 = json.load(open(src_topo110))
topo50 = json.load(open(src_topo50))

js = (
    "window.AIRPORTS_RAW=" + json.dumps("\n".join(out), ensure_ascii=False) + ";\n"
    "window.CC_NUM=" + json.dumps(num) + ";\n"
    "window.WORLD_TOPO_110=" + json.dumps(topo110, separators=(",", ":")) + ";\n"
    "window.WORLD_TOPO_50=" + json.dumps(topo50, separators=(",", ":")) + ";\n"
)
open(f"{scratch}/data.js", "w", encoding="utf-8").write(js)
print(len(out), "airports;", round(len(js) / 1024), "KB")
