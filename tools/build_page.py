"""Insert data.js into the page template and write a standalone index.html."""
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
data_js = Path(sys.argv[1]).read_text(encoding="utf-8")
template = (root / "src" / "template.html").read_text(encoding="utf-8")

page = (
    '<!doctype html>\n<html lang="ja">\n<head>\n'
    '<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Contrails">\n'
    # Home Screen app: draw under the status bar; the page puts a dark band behind its white text
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<link rel="manifest" href="assets/manifest.webmanifest">\n'
    '<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">\n'
    '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">\n'
    '<meta name="theme-color" content="#eef1ea" media="(prefers-color-scheme: light)">\n'
    '<meta name="theme-color" content="#0d161c" media="(prefers-color-scheme: dark)">\n'
    "</head>\n<body>\n"
    + template.replace("/*DATA*/", data_js)
    + "\n</body>\n</html>\n"
)
(root / "index.html").write_text(page, encoding="utf-8")
# city list for the footprints screen, loaded on demand next to index.html (built by build_places.py)
places = Path(sys.argv[1]).parent / "places.js"
if places.exists():
    (root / "places.js").write_bytes(places.read_bytes())
print("wrote", root / "index.html")
