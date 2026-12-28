#!/usr/bin/env python3
"""
Registra el nivel diario del río (lectura oficial de la ANNP/DMH) y actualiza
data/nivel_actual.json, que es lo que lee el visor.

Uso:
  python3 tools/update_nivel.py --nivel 9.02                      # hoy
  python3 tools/update_nivel.py --nivel 9.01 --fecha 2026-12-25 --fuente ANNP
  python3 tools/update_nivel.py --importar lecturas.csv           # columnas: fecha,nivel_m,fuente
"""
import argparse
import csv
import json
import os
from datetime import date, datetime, timedelta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(RAIZ, "data", "historial.csv")
ACTUAL = os.path.join(RAIZ, "data", "nivel_actual.json")


def leer_historial():
    if not os.path.exists(HIST):
        return {}
    with open(HIST, encoding="utf-8", newline="") as f:
        return {r["fecha"]: (float(r["nivel_m"]), r.get("fuente", "")) for r in csv.DictReader(f)}


def guardar_historial(h):
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "nivel_m", "fuente"])
        for k in sorted(h):
            w.writerow([k, f"{h[k][0]:.2f}", h[k][1]])


def escribir_actual(h):
    if not h:
        return
    ultima = max(h)
    nivel, fuente = h[ultima]
    previo = (datetime.strptime(ultima, "%Y-%m-%d").date() - timedelta(days=1)).isoformat()
    var = round((nivel - h[previo][0]) * 100) if previo in h else None
    datos = {
        "fecha": ultima,
        "nivel_m": nivel,
        "variacion_cm": var,
        "fuente": fuente,
        "maximo_registrado_m": max(v[0] for v in h.values()),
        "actualizado": datetime.now().isoformat(timespec="seconds"),
    }
    with open(ACTUAL, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print("nivel_actual.json:", datos)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nivel", type=float, help="nivel en metros (escala del Puerto de Asunción)")
    ap.add_argument("--fecha", default=date.today().isoformat(), help="AAAA-MM-DD (por defecto, hoy)")
    ap.add_argument("--fuente", default="ANNP")
    ap.add_argument("--importar", help="CSV con columnas fecha,nivel_m,fuente")
    a = ap.parse_args()

    h = leer_historial()
    if a.importar:
        with open(a.importar, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                h[r["fecha"]] = (float(r["nivel_m"]), r.get("fuente", "") or "")
    elif a.nivel is not None:
        datetime.strptime(a.fecha, "%Y-%m-%d")
        if not (-2 <= a.nivel <= 20):
            raise SystemExit("Nivel fuera de rango razonable (-2 a 20 m). Revisar el dato.")
        h[a.fecha] = (a.nivel, a.fuente)
    else:
        ap.error("indicar --nivel o --importar")
    guardar_historial(h)
    escribir_actual(h)


if __name__ == "__main__":
    main()
