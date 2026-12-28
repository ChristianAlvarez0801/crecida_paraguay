#!/usr/bin/env python3
"""Publica la capa de inundación del día (KML + GeoJSON) a partir de data/nivel_actual.json.
Uso diario:  python3 tools/update_nivel.py --nivel 9.23 --fuente "DMH"   y luego   python3 tools/publicar.py
Salida: data/publicar/inundacion_actual.kml y .geojson (el visor las lee desde una dirección web)."""
import json, sys, os
from xml.sax.saxutils import escape
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = json.load(open(f"{R}/data/nivel_actual.json"))
if n.get("nivel_m") is None: sys.exit("ERROR: data/nivel_actual.json no tiene nivel. Corre antes update_nivel.py.")
cfg = json.load(open(f"{R}/config.json")); lo, hi = cfg["nivel"]["min"], cfg["nivel"]["max"]
nivel = float(n["nivel_m"]); snap = min(max(round(nivel * 4) / 4, lo), hi)
if snap != round(nivel * 4) / 4: print(f"AVISO: el nivel {nivel} está fuera del rango modelado ({lo}-{hi} m); se muestra {snap} m.")
g = json.load(open(f"{R}/data/inundacion/{int(round(snap*100)):04d}.geojson"))
os.makedirs(f"{R}/data/publicar", exist_ok=True)
props = {"nivel_m": nivel, "capa_m": snap, "fecha": n.get("fecha"), "fuente": n.get("fuente"), "aviso": cfg["aviso"]}
for f in g["features"]: f["properties"] = dict(f.get("properties") or {}, **props)
json.dump(g, open(f"{R}/data/publicar/inundacion_actual.geojson", "w"), ensure_ascii=False)
def ring(r): return " ".join(f"{x:.6f},{y:.6f},0" for x, y in r)
def poly(p):
    s = f"<Polygon><outerBoundaryIs><LinearRing><coordinates>{ring(p[0])}</coordinates></LinearRing></outerBoundaryIs>"
    for h in p[1:]: s += f"<innerBoundaryIs><LinearRing><coordinates>{ring(h)}</coordinates></LinearRing></innerBoundaryIs>"
    return s + "</Polygon>"
pm = []
for f in g["features"]:
    t = f["geometry"]; ps = [t["coordinates"]] if t["type"] == "Polygon" else t["coordinates"]
    pm.append("<MultiGeometry>" + "".join(poly(p) for p in ps) + "</MultiGeometry>")
nombre = f"Inundación simulada: río a {nivel:.2f} m ({n.get('fecha')})"
desc = escape(f"Nivel Puerto de Asunción: {nivel:.2f} m. Fuente: {n.get('fuente')}. {cfg['aviso']}")
kml = ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
       f'<name>{escape(nombre)}</name><Style id="a"><LineStyle><color>ffd08a2e</color><width>1</width></LineStyle>'
       '<PolyStyle><color>88d08a2e</color></PolyStyle></Style>'
       f'<Placemark><name>{escape(nombre)}</name><description>{desc}</description><styleUrl>#a</styleUrl>{"".join(pm)}</Placemark></Document></kml>')
open(f"{R}/data/publicar/inundacion_actual.kml", "w", encoding="utf-8").write(kml)
print(f"Publicado: nivel {nivel:.2f} m -> capa {snap:.2f} m | {len(kml)/1e6:.2f} MB (límite del visor: 10 MB)")
