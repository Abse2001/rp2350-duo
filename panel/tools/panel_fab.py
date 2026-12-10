#!/usr/bin/env python3
"""Write the panel's JLCPCB assembly files from the two boards' verified BOM / CPL.

Each board's fab/cpl.csv already has JLC-verified rotations and positions (tools/jlc_fab.py +
tools/cpl_check.py in the board projects). Here every placement is shifted by its board's centre in the
panel and its designator gets a board prefix, so the two boards' U1, J1, ... stay distinct:
  S3_  rp2354b-s3-module      (board centre x = -29 mm)
  ANT_ rp2350-duo-pcb-antenna (board centre x = +29 mm)
The BOM lines are merged per LCSC part with the prefixed designators.

  python3 tools/panel_fab.py   -> fab/bom.csv, fab/cpl.csv
"""
import csv, os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOARDS = [("S3_", "../pcb-rp2354b-s3", -29.0, 0.0), ("ANT_", "../pcb-antenna", 29.0, 0.0)]
os.makedirs(os.path.join(ROOT, "fab"), exist_ok=True)


def mm(v):
    return float(v.strip().removesuffix("mm"))


cpl_rows, bom = [], OrderedDict()
for prefix, src, dx, dy in BOARDS:
    with open(os.path.join(ROOT, src, "fab/cpl.csv")) as f:
        for r in csv.DictReader(f):
            cpl_rows.append({"Designator": prefix + r["Designator"],
                             "Mid X": f"{mm(r['Mid X']) + dx:.3f}mm", "Mid Y": f"{mm(r['Mid Y']) + dy:.3f}mm",
                             "Layer": r["Layer"], "Rotation": r["Rotation"]})
    with open(os.path.join(ROOT, src, "fab/bom.csv")) as f:
        for r in csv.DictReader(f):
            key = r["JLCPCB Part #"]
            des = [prefix + d.strip() for d in r["Designator"].split(",") if d.strip()]
            if key in bom:
                bom[key]["Designator"] += des
            else:
                bom[key] = {"Comment": r["Comment"], "Designator": des, "Footprint": r["Footprint"], "JLCPCB Part #": key}

with open(os.path.join(ROOT, "fab/cpl.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writeheader(); w.writerows(cpl_rows)
with open(os.path.join(ROOT, "fab/bom.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Comment", "Designator", "Footprint", "JLCPCB Part #"])
    w.writeheader()
    for r in bom.values():
        w.writerow({**r, "Designator": ",".join(r["Designator"])})
n_bom = sum(len(r["Designator"]) for r in bom.values())
print(f"fab/cpl.csv: {len(cpl_rows)} placements; fab/bom.csv: {len(bom)} lines, {n_bom} designators")
assert n_bom == len(cpl_rows), "BOM and CPL designator counts differ"
