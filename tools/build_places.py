"""Pack GeoNames cities (15,000+ people) with their state/province names into places.js.

The page loads it only when the footprints screen needs it (searching a city, naming an airport's city),
so it stays out of index.html. One line per city, biggest first:
    name|ascii name|Japanese name|country (ISO alpha-2)|state/province|lat|lon|population in thousands
"""
import json, re, sys
from pathlib import Path

scratch = sys.argv[1]
src_cities = f"{scratch}/data/cities15000.txt"
src_admin1 = f"{scratch}/data/admin1CodesASCII.txt"
out_path = Path(scratch) / "places.js"

admin1 = {}
for line in open(src_admin1, encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) >= 2:
        admin1[f[0]] = f[1]

KANA_LETTER = re.compile(r"[\u3041-\u3096\u30a1-\u30fa]")
KANJI = re.compile(r"^[\u4e00-\u9fff\u3005]+$")
def ja_name(alts, cc):
    # GeoNames alternate names carry no language tag: kana means Japanese; for Japanese cities a kanji-only name will do
    names = [a for a in alts.split(",") if a]
    if cc == "JP":
        # 京都 rather than its reading きょうとし; a name with 市/区/町/村/都 is Japanese (东京 is the Chinese spelling of 東京都)
        for a in names:
            if KANJI.match(a) and len(a) <= 8 and a[-1] in "市区町村都":
                return a[:-1] if len(a) > 2 else a
        for a in names:
            if KANJI.match(a) and len(a) <= 8:
                return a
    for a in names:   # kana letters, and no Latin letters ("den・hagu" is a romanisation, not Japanese)
        if KANA_LETTER.search(a) and not re.search(r"[A-Za-z]", a) and len(a) <= 20:
            return a
    return ""

clean = lambda s: s.replace("|", " ").strip()
rows = []
for line in open(src_cities, encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    name, ascii_, alts, lat, lon, cc, a1, pop = f[1], f[2], f[3], f[4], f[5], f[8], f[10], f[14]
    region = admin1.get(f"{cc}.{a1}", "")
    rows.append((int(pop or 0), "|".join([clean(name), clean(ascii_) if ascii_ != name else "", clean(ja_name(alts, cc)),
                                          cc, clean(region), f"{float(lat):.4f}", f"{float(lon):.4f}", str(round(int(pop or 0) / 1000))])))
rows.sort(key=lambda r: -r[0])
out_path.write_text("window.PLACES_RAW = " + json.dumps("\n".join(r[1] for r in rows), ensure_ascii=False) + ";\n", encoding="utf-8")
print("wrote", out_path, len(rows), "cities,", out_path.stat().st_size // 1024, "KB")
