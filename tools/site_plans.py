"""Plan osnove kao SVG tankim svetlim linijama (za sajt / dizajn). EN nazivi.
Sever je gore (ulica), dolina dole. Legenda, razmera, sever."""
import sys
sys.path.insert(0, "/home/claude/kuce")
from plans import KUCA1, KUCA2
from shapely.geometry import box, LineString
from shapely.ops import unary_union

EN = {"Glavna spavaća": "Primary bedroom", "Spavaća 2": "Bedroom 2", "Spavaća 3": "Bedroom 3", "Garderober": "Closet",
      "Kupatilo glavno": "Primary bath", "Zajedničko kupatilo": "Family bath", "Vešeraj": "Laundry", "Ormar i prolaz": "",
      "Prolaz": "", "Staklena galerija": "Glass gallery", "Kuhinja i trpezarija": "Kitchen and dining",
      "Dnevni boravak": "Living room", "Ulazni hol": "Entrance hall", "WC": "WC", "Garaža i tehnička\n(vrata ka ulici)": "Garage",
      "Privatno dvorište": "Private courtyard", "Drvena terasa": "Timber deck", "Prilaz i ulaz": "Entry court",
      "Terasa (staklena ograda)": "Valley terrace", "Radna soba": "Study", "Ostava": "Pantry", "Stepenice": "Stairs",
      "Natkrivena terasa (ispod sprata)": "Covered terrace", "Terasa": "Pool terrace", "Bazen": "Pool", "Hodnik": "Hall",
      "Kupatilo": "Bath", "Kupatilo 3": "Bath", "Garaža": "Garage"}
INTERIOR = {"soba", "mokri", "kom", "stepenice", "garaza"}
LINE = "#EDE9E1"; GLASS = "#8FAFC2"; MUTED = "#B9B4AA"; GHOST = "#7E8894"
SCALE = 20; PAD = 36

def fit(name, wpx, fs):
    """Vrati (linije, font) tako da tekst stane u širinu sobe."""
    cw = lambda s, f: len(s) * f * 0.56
    for f in (fs, fs - 1, fs - 2):
        if cw(name, f) <= wpx - 8:
            return [name], f
        words = name.split(" ")
        if len(words) > 1:
            best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
            lines = [" ".join(words[:best]), " ".join(words[best:])]
            if max(cw(l, f) for l in lines) <= wpx - 8:
                return lines, f
    return [name], fs - 3

LABELS = []
def svg_floor(rooms, bounds, ghost=None, title=""):
    LABELS.clear()
    xs0, xs1, ys0, ys1 = bounds
    W = (xs1 - xs0) * SCALE + PAD * 2; H = (ys1 - ys0) * SCALE + PAD * 2 + 40
    X = lambda x: PAD + (x - xs0) * SCALE
    Y = lambda y: PAD + 40 + (ys1 - y) * SCALE
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="Manrope, Arial, sans-serif">']
    if title:
        o.append(f'<title>{title}</title>')
    if ghost is not None:
        for g in getattr(ghost.boundary, "geoms", [ghost.boundary]):
            pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in g.coords)
            o.append(f'<polyline points="{pts}" fill="none" stroke="{GHOST}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="0.1 5"/>')
    for r in rooms:
        if r["kind"] in ("terasa", "krovna", "bazen"):
            dash = "" if r["kind"] == "bazen" else ' stroke-dasharray="4 5"'
            fill = "rgba(143,175,194,0.18)" if r["kind"] == "bazen" else "none"
            o.append(f'<rect x="{X(r["x"]):.1f}" y="{Y(r["y"] + r["h"]):.1f}" width="{r["w"] * SCALE:.1f}" height="{r["h"] * SCALE:.1f}" fill="{fill}" stroke="{MUTED if r["kind"] != "bazen" else GLASS}" stroke-width="1"{dash}/>')
        if r["kind"] == "podest":
            o.append(f'<rect x="{X(r["x"]):.1f}" y="{Y(r["y"] + r["h"]):.1f}" width="{r["w"] * SCALE:.1f}" height="{r["h"] * SCALE:.1f}" fill="rgba(234,228,218,0.10)" stroke="{LINE}" stroke-opacity="0.55" stroke-width="1"/>')
            # staklena ograda oko otvora: uz hodnik (y=4) i uz podest (x=11.5)
            o.append(f'<line x1="{X(11.5):.1f}" y1="{Y(4.0):.1f}" x2="{X(12.95):.1f}" y2="{Y(4.0):.1f}" stroke="{GLASS}" stroke-width="2"/>')
            o.append(f'<line x1="{X(11.5):.1f}" y1="{Y(4.0):.1f}" x2="{X(11.5):.1f}" y2="{Y(5.2):.1f}" stroke="{GLASS}" stroke-width="2"/>')
        if r["kind"] == "spirala":
            import math
            cx, cy, rad = r["x"] + r["w"] / 2, r["y"] + r["h"] / 2, r["w"] / 2
            o.append(f'<circle cx="{X(cx):.1f}" cy="{Y(cy):.1f}" r="{rad * SCALE:.1f}" fill="none" stroke="{LINE}" stroke-opacity="0.8" stroke-width="1.2"/>')
            for i in range(19):
                a = math.radians(180 + i * 360 / 19)
                o.append(f'<line x1="{X(cx + 0.11 * math.cos(a)):.1f}" y1="{Y(cy + 0.11 * math.sin(a)):.1f}" x2="{X(cx + rad * math.cos(a)):.1f}" y2="{Y(cy + rad * math.sin(a)):.1f}" stroke="{LINE}" stroke-opacity="0.4" stroke-width="0.8"/>')
            o.append(f'<circle cx="{X(cx):.1f}" cy="{Y(cy):.1f}" r="{0.11 * SCALE:.1f}" fill="{LINE}"/>')
        if r["kind"] == "zid":
            o.append(f'<rect x="{X(r["x"]):.1f}" y="{Y(r["y"] + r["h"]):.1f}" width="{max(r["w"] * SCALE, 3):.1f}" height="{max(r["h"] * SCALE, 3):.1f}" fill="{LINE}"/>')
    inter = [r for r in rooms if r["kind"] in INTERIOR]
    for r in inter:
        if not r["name"]: continue
        open_plan = r["name"] in ("Dnevni boravak", "Kuhinja i trpezarija") and any(q["kind"] == "spirala" for q in rooms)
        dash = ' stroke-dasharray="4 5"' if open_plan else ""
        o.append(f'<rect x="{X(r["x"]):.1f}" y="{Y(r["y"] + r["h"]):.1f}" width="{r["w"] * SCALE:.1f}" height="{r["h"] * SCALE:.1f}" fill="none" stroke="{LINE}" stroke-opacity="0.55" stroke-width="1"{dash}/>')
        if r["kind"] == "stepenice":
            n = int(r["h"] / 0.3)
            for i in range(1, n):
                yy = Y(r["y"] + i * r["h"] / n)
                o.append(f'<line x1="{X(r["x"]):.1f}" y1="{yy:.1f}" x2="{X(r["x"] + r["w"]):.1f}" y2="{yy:.1f}" stroke="{LINE}" stroke-opacity="0.35" stroke-width="0.8"/>')
    foot = unary_union([box(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]) for r in inter])
    for g in getattr(foot.boundary, "geoms", [foot.boundary]):
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in g.coords)
        o.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="3"/>')
    glass_svg = []
    for r in inter:
        if r["kind"] in ("mokri", "garaza", "stepenice"): continue
        x0, y0, x1, y1 = r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]
        S = {"S": [(x0, y0), (x1, y0)], "N": [(x0, y1), (x1, y1)], "W": [(x0, y0), (x0, y1)], "E": [(x1, y0), (x1, y1)]}
        sides = r.get("glass") if r.get("glass") is not None else (["S", "N", "W", "E"] if "stakl" in r["name"].lower() else ["S"])
        for k in sides:
            seg = foot.boundary.intersection(LineString(S[k]))
            for s in getattr(seg, "geoms", [seg]):
                if s.geom_type == "LineString" and s.length > 0.1:
                    (a, b), (c, d) = s.coords[0], s.coords[-1]
                    gl = f'<line x1="{X(a):.1f}" y1="{Y(b):.1f}" x2="{X(c):.1f}" y2="{Y(d):.1f}" stroke="{GLASS}" stroke-width="4"/>'
                    o.append(gl); glass_svg.append(gl)
    for r in rooms:
        name = EN.get(r["name"], r["name"])
        if not name: continue
        cx = X(r["x"] + r["w"] / 2); cy = Y(r["y"] + r["h"] / 2)
        if r["name"] == "Privatno dvorište": cx, cy = X(5.0), Y(15.0)
        if r["name"] == "Terasa": cy = Y(r["y"] + r["h"] - 0.9)
        if r["kind"] == "spirala": cx, cy = X(r["x"] + r["w"] / 2), Y(r["y"] - 0.35)
        if r["name"] == "Kuhinja i trpezarija" and any(q["kind"] == "spirala" for q in rooms): cx, cy = X(r["x"] + r["w"] / 2 + 0.7), Y(r["y"] + r["h"] / 2 - 1.4)
        if r["kind"] == "podest": continue
        if ghost is not None and r["kind"] in INTERIOR and r["y"] < 0 < r["y"] + r["h"] and r["h"] >= 5:
            cy = Y(r["y"] + 1.7)  # natpis ispod linije prizemlja, da ne stoji na njoj
        area = r.get("area", r["w"] * r["h"])
        show_area = r["kind"] in INTERIOR and area >= 9 and r["name"] not in ("Staklena galerija", "Hodnik", "Stepenice")
        fs = 14 if r["w"] >= 4 else 13
        small = (max(len(wd) for wd in name.split()) * 13 * 0.58 > r["w"] * SCALE - 10) or (r["kind"] == "spirala" and ghost is not None)
        if r["kind"] == "spirala" and ghost is None:
            small = False
        LABELS.append({"x": round(cx, 1), "y": round(cy, 1), "name": name, "area": round(area) if show_area else None,
                       "fs": fs, "small": small, "pool": r["kind"] == "bazen", "outdoor": r["kind"] in ("terasa", "dvoriste", "bazen"),
                       "rw": round(r["w"] * SCALE, 1)})
    # spoljni zidovi još jednom preko natpisa, da ih podloga natpisa nikad ne prekine
    for g in getattr(foot.boundary, "geoms", [foot.boundary]):
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in g.coords)
        o.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="3"/>')
    o.extend(glass_svg)
    o.append("</svg>")
    return "\n".join(o)

def bnds(rs):
    return (min(r["x"] for r in rs) - 0.5, max(r["x"] + r["w"] for r in rs) + 0.5, min(r["y"] for r in rs), max(r["y"] + r["h"] for r in rs))

import json
OUT = "/home/claude/horizon-site/src/assets/plans"
import os; os.makedirs(OUT, exist_ok=True)
def save(name, svg):
    import re
    svg = re.sub(r"<title>.*?</title>", "", svg)
    m = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', svg)
    W, H = float(m.group(1)), float(m.group(2))
    open(f"{OUT}/{name}.svg", "w").write(svg)
    json.dump({"w": W, "h": H, "scale_px_per_m": SCALE, "labels": list(LABELS)}, open(f"{OUT}/{name}.json", "w"), indent=1, ensure_ascii=False)
t = KUCA1["floors"]["Prizemlje"]
save("terra", svg_floor(t, bnds(t)))
g = KUCA2["floors"]["Prizemlje"]; u = KUCA2["floors"]["Sprat"]
b = bnds(g + u)
gfoot = unary_union([box(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]) for r in g if r["kind"] in INTERIOR])
save("luna-ground", svg_floor(g, b))
save("luna-upper", svg_floor(u, b, ghost=gfoot))
print("ok")
