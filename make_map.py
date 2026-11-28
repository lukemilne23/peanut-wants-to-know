"""Turns the Natural Earth outline of Australia (world-atlas, public domain) into an SVG path
for the Map of Wonder. Output: src/images/australia_path.txt (path data in a 1000 x 860 box)."""
import json, math, pathlib, sys

src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/geo/wa/package/countries-50m.json")
topo = json.loads(src.read_text())
sx, sy = topo["transform"]["scale"]
tx, ty = topo["transform"]["translate"]

def arc_points(i):
    rev = i < 0
    a = topo["arcs"][~i if rev else i]
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sx + tx, y * sy + ty))
    return pts[::-1] if rev else pts

aus = next(g for g in topo["objects"]["countries"]["geometries"] if g.get("properties", {}).get("name") == "Australia")
polys = aus["arcs"] if aus["type"] == "MultiPolygon" else [aus["arcs"]]

LON0, LON1, LAT0, LAT1 = 111.5, 155.5, -44.5, -9.0
W, H = 1000, 860
k = math.cos(math.radians(-26))
def proj(lon, lat):
    x = (lon - LON0) * k
    y = lat
    X = x / ((LON1 - LON0) * k) * W
    Y = (LAT1 - y) / (LAT1 - LAT0) * H
    return X, Y

paths = []
for poly in polys:
    ring = []
    for arc in poly[0]:
        ring += arc_points(arc)
    pts = [proj(lo, la) for lo, la in ring]
    # area filter: drop tiny islands
    area = abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2
    if area < 60:
        continue
    # thin points
    keep = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, keep[-1]) > 1.6:
            keep.append(p)
    paths.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in keep) + "Z")

out = pathlib.Path(__file__).parent / "src" / "images" / "australia_path.txt"
out.write_text(" ".join(paths))
print("polygons:", len(paths), "chars:", len(out.read_text()))
# handy for placing pins
for name, lo, la in [("daintree", 145.4, -16.2), ("centre", 133.5, -24.5), ("murray", 139.6, -34.3)]:
    print(name, [round(v) for v in proj(lo, la)])
